from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "run_judge_batch.py"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def run_script(*args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
        env=env,
    )


def judge_rows() -> list[dict]:
    return [
        {
            "id": "item_0001",
            "messages": [
                {"role": "system", "content": "Judge the answers."},
                {"role": "user", "content": "Answer 1: A\nAnswer 2: B"},
            ],
        },
        {
            "id": "item_0002",
            "messages": [
                {"role": "system", "content": "Judge the answers."},
                {"role": "user", "content": "Answer 1: C\nAnswer 2: D"},
            ],
        },
    ]


class JudgeHandler(BaseHTTPRequestHandler):
    requests: list[dict] = []

    def do_POST(self) -> None:
        length = int(self.headers.get("content-length", "0"))
        body = self.rfile.read(length)
        payload = json.loads(body.decode("utf-8"))
        self.__class__.requests.append(
            {
                "path": self.path,
                "authorization": self.headers.get("authorization"),
                "payload": payload,
            }
        )
        response = {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "winner": "answer_2",
                                "confidence": 0.75,
                                "reason": "Local HTTP test winner.",
                            }
                        )
                    }
                }
            ]
        }
        encoded = json.dumps(response).encode("utf-8")
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: object) -> None:
        return


class RunJudgeBatchTest(unittest.TestCase):
    def test_mock_backend_writes_predictions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "judge_batch.jsonl"
            output = root / "judge_predictions.jsonl"
            write_jsonl(batch, judge_rows())

            result = run_script(
                "--judge-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "mock",
                "--model",
                "mock-judge",
                "--mock-winner",
                "answer_2",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("judged_items: 2", result.stdout)
            rows = read_jsonl(output)
            self.assertEqual([row["id"] for row in rows], ["item_0001", "item_0002"])
            self.assertEqual({row["winner"] for row in rows}, {"answer_2"})
            self.assertEqual(rows[0]["backend"], "mock")
            self.assertEqual(rows[0]["model"], "mock-judge")

    def test_http_chat_completions_backend_parses_json_winner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "judge_batch.jsonl"
            output = root / "judge_predictions.jsonl"
            write_jsonl(batch, judge_rows()[:1])

            JudgeHandler.requests = []
            server = HTTPServer(("127.0.0.1", 0), JudgeHandler)
            thread = threading.Thread(target=server.serve_forever)
            thread.daemon = True
            thread.start()
            endpoint = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"

            result = run_script(
                "--judge-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "http-chat-completions",
                "--endpoint-url",
                endpoint,
                "--api-key-env",
                "JUDGE_API_KEY",
                "--model",
                "judge-test-model",
                env={"JUDGE_API_KEY": "secret-token"},
            )
            server.shutdown()
            thread.join(timeout=2)
            server.server_close()

            self.assertEqual(result.returncode, 0, result.stderr)
            rows = read_jsonl(output)
            self.assertEqual(rows[0]["winner"], "answer_2")
            self.assertEqual(rows[0]["confidence"], 0.75)
            self.assertEqual(rows[0]["backend"], "http-chat-completions")
            self.assertEqual(JudgeHandler.requests[0]["authorization"], "Bearer secret-token")
            self.assertNotIn("secret-token", output.read_text(encoding="utf-8"))

    def test_http_backend_accepts_fenced_judge_json(self) -> None:
        class FencedJsonHandler(JudgeHandler):
            def do_POST(self) -> None:
                content = '```json\n{"winner":"answer_1","confidence":0.5,"reason":"Fenced."}\n```'
                encoded = json.dumps({"choices": [{"message": {"content": content}}]}).encode("utf-8")
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "judge_batch.jsonl"
            output = root / "judge_predictions.jsonl"
            write_jsonl(batch, judge_rows()[:1])

            server = HTTPServer(("127.0.0.1", 0), FencedJsonHandler)
            thread = threading.Thread(target=server.serve_forever)
            thread.daemon = True
            thread.start()
            endpoint = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"

            result = run_script(
                "--judge-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "http-chat-completions",
                "--endpoint-url",
                endpoint,
                "--model",
                "fenced-json-model",
            )
            server.shutdown()
            thread.join(timeout=2)
            server.server_close()

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(read_jsonl(output)[0]["winner"], "answer_1")

    def test_http_backend_rejects_multiple_judge_json_objects(self) -> None:
        class MultipleJsonHandler(JudgeHandler):
            def do_POST(self) -> None:
                content = '{"winner":"answer_1"}\n{"winner":"answer_2"}'
                encoded = json.dumps({"choices": [{"message": {"content": content}}]}).encode("utf-8")
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "judge_batch.jsonl"
            output = root / "judge_predictions.jsonl"
            write_jsonl(batch, judge_rows()[:1])

            server = HTTPServer(("127.0.0.1", 0), MultipleJsonHandler)
            thread = threading.Thread(target=server.serve_forever)
            thread.daemon = True
            thread.start()
            endpoint = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"

            result = run_script(
                "--judge-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "http-chat-completions",
                "--endpoint-url",
                endpoint,
                "--model",
                "multiple-json-model",
            )
            server.shutdown()
            thread.join(timeout=2)
            server.server_close()

            self.assertEqual(result.returncode, 1)
            self.assertIn("multiple JSON objects", result.stdout)

    def test_rejects_invalid_http_winner(self) -> None:
        class BadWinnerHandler(JudgeHandler):
            def do_POST(self) -> None:
                encoded = json.dumps(
                    {
                        "choices": [
                            {"message": {"content": json.dumps({"winner": "candidate_a"})}}
                        ]
                    }
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("content-type", "application/json")
                self.send_header("content-length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)

        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "judge_batch.jsonl"
            output = root / "judge_predictions.jsonl"
            write_jsonl(batch, judge_rows()[:1])

            server = HTTPServer(("127.0.0.1", 0), BadWinnerHandler)
            thread = threading.Thread(target=server.serve_forever)
            thread.daemon = True
            thread.start()
            endpoint = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"

            result = run_script(
                "--judge-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "http-chat-completions",
                "--endpoint-url",
                endpoint,
                "--model",
                "bad-winner-model",
            )
            server.shutdown()
            thread.join(timeout=2)
            server.server_close()

            self.assertEqual(result.returncode, 1)
            self.assertIn("winner must be answer_1 or answer_2", result.stdout)

    def test_reports_http_timeout_without_traceback(self) -> None:
        class SlowHandler(JudgeHandler):
            def do_POST(self) -> None:
                time.sleep(0.2)

        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "judge_batch.jsonl"
            output = root / "judge_predictions.jsonl"
            write_jsonl(batch, judge_rows()[:1])

            server = HTTPServer(("127.0.0.1", 0), SlowHandler)
            thread = threading.Thread(target=server.serve_forever)
            thread.daemon = True
            thread.start()
            endpoint = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"

            result = run_script(
                "--judge-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "http-chat-completions",
                "--endpoint-url",
                endpoint,
                "--model",
                "slow-judge-model",
                "--timeout-seconds",
                "0.01",
            )
            server.shutdown()
            thread.join(timeout=2)
            server.server_close()

            self.assertEqual(result.returncode, 1)
            self.assertIn("HTTP backend request timed out", result.stdout)
            self.assertNotIn("Traceback", result.stdout + result.stderr)

    def test_refuses_existing_output_without_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "judge_batch.jsonl"
            output = root / "judge_predictions.jsonl"
            write_jsonl(batch, judge_rows())
            output.write_text("{}\n", encoding="utf-8")

            result = run_script(
                "--judge-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "mock",
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("already exists", result.stdout)


if __name__ == "__main__":
    unittest.main()

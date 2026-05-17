from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "run_generation_batch.py"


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


def batch_rows() -> list[dict]:
    return [
        {
            "id": "item_0001",
            "arm": "a0",
            "messages": [
                {"role": "system", "content": "Answer directly."},
                {"role": "user", "content": "Prompt one"},
            ],
        },
        {
            "id": "item_0002",
            "arm": "a0",
            "messages": [
                {"role": "system", "content": "Answer directly."},
                {"role": "user", "content": "Prompt two"},
            ],
        },
    ]


class ChatHandler(BaseHTTPRequestHandler):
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
        user_content = payload["messages"][-1]["content"]
        response = {
            "choices": [
                {
                    "message": {
                        "content": f"HTTP answer for {user_content} using {payload['model']}."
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


class RunGenerationBatchTest(unittest.TestCase):
    def test_mock_backend_writes_generation_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "batch.jsonl"
            output = root / "generations.jsonl"
            write_jsonl(batch, batch_rows())

            result = run_script(
                "--batch-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "mock",
                "--model",
                "mock-model",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("generated_items: 2", result.stdout)
            rows = read_jsonl(output)
            self.assertEqual([row["id"] for row in rows], ["item_0001", "item_0002"])
            self.assertEqual({row["arm"] for row in rows}, {"a0"})
            self.assertTrue(rows[0]["response"].startswith("Mock response for item_0001"))
            self.assertEqual(rows[0]["backend"], "mock")
            self.assertEqual(rows[0]["model"], "mock-model")

    def test_http_chat_completions_backend_uses_endpoint_and_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "batch.jsonl"
            output = root / "generations.jsonl"
            write_jsonl(batch, batch_rows()[:1])

            ChatHandler.requests = []
            server = HTTPServer(("127.0.0.1", 0), ChatHandler)
            thread = threading.Thread(target=server.serve_forever)
            thread.daemon = True
            thread.start()
            endpoint = f"http://127.0.0.1:{server.server_port}/v1/chat/completions"

            env = {"TEST_API_KEY": "secret-token"}
            result = run_script(
                "--batch-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "http-chat-completions",
                "--endpoint-url",
                endpoint,
                "--api-key-env",
                "TEST_API_KEY",
                "--model",
                "local-test-model",
                env=env,
            )
            server.shutdown()
            thread.join(timeout=2)
            server.server_close()

            self.assertEqual(result.returncode, 0, result.stderr)
            rows = read_jsonl(output)
            self.assertEqual(rows[0]["response"], "HTTP answer for Prompt one using local-test-model.")
            self.assertEqual(rows[0]["backend"], "http-chat-completions")
            self.assertEqual(ChatHandler.requests[0]["path"], "/v1/chat/completions")
            self.assertEqual(ChatHandler.requests[0]["authorization"], "Bearer secret-token")
            self.assertEqual(ChatHandler.requests[0]["payload"]["model"], "local-test-model")
            self.assertNotIn("secret-token", output.read_text(encoding="utf-8"))

    def test_refuses_existing_output_without_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "batch.jsonl"
            output = root / "generations.jsonl"
            write_jsonl(batch, batch_rows())
            output.write_text("{}\n", encoding="utf-8")

            result = run_script(
                "--batch-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "mock",
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("already exists", result.stdout)

    def test_rejects_http_backend_without_endpoint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "batch.jsonl"
            output = root / "generations.jsonl"
            write_jsonl(batch, batch_rows())

            result = run_script(
                "--batch-file",
                str(batch),
                "--output-file",
                str(output),
                "--backend",
                "http-chat-completions",
                "--model",
                "missing-endpoint",
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("endpoint-url is required", result.stdout)


if __name__ == "__main__":
    unittest.main()

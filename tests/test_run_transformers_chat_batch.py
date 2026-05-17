from __future__ import annotations

import json
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "run_transformers_chat_batch.py"


def load_module():
    spec = importlib.util.spec_from_file_location("run_transformers_chat_batch_test_module", SCRIPT)
    assert spec is not None
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


class RunTransformersChatBatchTest(unittest.TestCase):
    def test_validate_only_accepts_generation_batch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            batch = Path(tmp_dir) / "batch.jsonl"
            write_jsonl(
                batch,
                [
                    {
                        "id": "item_0001",
                        "arm": "a0",
                        "messages": [{"role": "user", "content": "Decide."}],
                    }
                ],
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--batch-file",
                    str(batch),
                    "--mode",
                    "generation",
                    "--validate-only",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("validation_status: pass", result.stdout)

    def test_validate_only_rejects_generation_batch_without_arm(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            batch = Path(tmp_dir) / "batch.jsonl"
            write_jsonl(
                batch,
                [{"id": "item_0001", "messages": [{"role": "user", "content": "Decide."}]}],
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--batch-file",
                    str(batch),
                    "--mode",
                    "generation",
                    "--validate-only",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("generation row missing string arm", result.stdout)

    def test_resume_existing_skips_completed_rows_and_preserves_output(self) -> None:
        module = load_module()
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            batch = tmp / "batch.jsonl"
            output = tmp / "output.jsonl"
            write_jsonl(
                batch,
                [
                    {
                        "id": "item_0001",
                        "arm": "a0",
                        "messages": [{"role": "user", "content": "Keep me."}],
                    },
                    {
                        "id": "item_0002",
                        "arm": "a0",
                        "messages": [{"role": "user", "content": "Generate two."}],
                    },
                    {
                        "id": "item_0003",
                        "arm": "a0",
                        "messages": [{"role": "user", "content": "Generate three."}],
                    },
                ],
            )
            write_jsonl(
                output,
                [
                    {
                        "id": "item_0001",
                        "arm": "a0",
                        "response": "existing response",
                        "backend": "transformers-cuda",
                        "model": "fake-model",
                    }
                ],
            )
            args = SimpleNamespace(
                batch_file=batch,
                output_file=output,
                mode="generation",
                model="fake-model",
                max_new_tokens=8,
                temperature=0.0,
                torch_dtype="float16",
                load_in_4bit=False,
                trust_remote_code=False,
                batch_size=2,
                limit=None,
                validate_only=False,
                resume_existing=True,
                overwrite=True,
            )

            def fake_generate_responses(**kwargs):
                return [f"generated {index}" for index, _ in enumerate(kwargs["messages_batch"], start=2)]

            with mock.patch.object(module, "load_model", return_value=("torch", "tokenizer", "model")) as load_model:
                with mock.patch.object(module, "generate_responses", side_effect=fake_generate_responses):
                    result = module.run_batch(args)

            self.assertEqual(result, 0)
            load_model.assert_called_once()
            rows = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()]
            self.assertEqual([row["id"] for row in rows], ["item_0001", "item_0002", "item_0003"])
            self.assertEqual(rows[0]["response"], "existing response")
            self.assertEqual(rows[1]["response"], "generated 2")
            self.assertEqual(rows[2]["response"], "generated 3")


if __name__ == "__main__":
    unittest.main()

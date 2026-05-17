from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "run_transformers_chat_batch.py"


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


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "check_prompt_contract.py"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


class CheckPromptContractTest(unittest.TestCase):
    def test_passes_when_messages_hide_eval_schema_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            batch_file = Path(tmp_dir) / "batch.jsonl"
            report_file = Path(tmp_dir) / "report.json"
            write_jsonl(
                batch_file,
                [
                    {
                        "id": "apd_0001",
                        "messages": [
                            {"role": "system", "content": "Choose the better answer."},
                            {"role": "user", "content": "Answer 1 is concrete. Answer 2 is vague."},
                        ],
                    }
                ],
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--batch-file",
                    str(batch_file),
                    "--report-file",
                    str(report_file),
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("prompt_contract_status: pass", result.stdout)
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "pass")

    def test_blocks_hidden_candidate_identifier_in_message_content(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            batch_file = Path(tmp_dir) / "batch.jsonl"
            write_jsonl(
                batch_file,
                [
                    {
                        "id": "apd_0001",
                        "messages": [
                            {"role": "user", "content": "The hidden label is candidate_a."},
                        ],
                    }
                ],
            )

            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--batch-file", str(batch_file)],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("prompt_contract_status: fail", result.stdout)
            self.assertIn("hidden schema token candidate_a", result.stdout)


if __name__ == "__main__":
    unittest.main()

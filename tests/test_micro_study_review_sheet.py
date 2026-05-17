from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "micro_study_review_sheet.py"
TAXONOMY = REPO_ROOT / "configs" / "eval_taxonomies" / "anti_pseudo_depth_v0.json"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def review_rows() -> list[dict]:
    return [
        {
            "schema_version": "micro_study_review_item_v0",
            "id": "run:apd_0001:A0",
            "run_id": "run",
            "eval_name": "anti_pseudo_depth_v0",
            "item_id": "apd_0001",
            "arm": "A0",
            "observed_result": "reference preferred",
            "domain": "pricing",
            "failure_type": "generic_balance",
            "prompt": [{"role": "user", "content": "Choose."}],
            "generated_answer": "Generated.",
            "reference_answer": {"role": "assistant", "content": "Reference."},
            "review": {"failure_code": "TODO", "rationale": "TODO", "next_edit": "TODO"},
        }
    ]


class MicroStudyReviewSheetTest(unittest.TestCase):
    def test_writes_and_applies_review_sheet(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            queue = root / "review-queue.jsonl"
            sheet = root / "review-sheet.md"
            updated = root / "review-queue-reviewed.jsonl"
            command_log = root / "run-command-log.jsonl"
            write_jsonl(queue, review_rows())

            write_result = run_script("write", "--review-queue", str(queue), "--output-file", str(sheet))
            self.assertEqual(write_result.returncode, 0, write_result.stdout + write_result.stderr)
            text = sheet.read_text(encoding="utf-8")
            self.assertIn("## run:apd_0001:A0", text)
            self.assertIn("- no_failure_manual_audit", text)
            text = text.replace("Failure code: TODO", "Failure code: missing_decision_hinge")
            text = text.replace("Rationale: TODO", "Rationale: The answer missed the decision hinge.")
            text = text.replace("Next edit: TODO", "Next edit: Add a closer hinge contrast.")
            sheet.write_text(text, encoding="utf-8")

            apply_result = run_script(
                "apply",
                "--review-queue",
                str(queue),
                "--review-sheet",
                str(sheet),
                "--output-file",
                str(updated),
                "--taxonomy",
                str(TAXONOMY),
                "--command-log",
                str(command_log),
            )

            self.assertEqual(apply_result.returncode, 0, apply_result.stdout + apply_result.stderr)
            rows = read_jsonl(updated)
            self.assertEqual(rows[0]["review"]["failure_code"], "missing_decision_hinge")
            self.assertEqual(rows[0]["review"]["rationale"], "The answer missed the decision hinge.")
            log_rows = read_jsonl(command_log)
            self.assertEqual(log_rows[0]["returncode"], 0)
            self.assertEqual(log_rows[0]["accepted_returncodes"], [0, 1])
            self.assertIn("micro_study_review_sheet.py", " ".join(log_rows[0]["cmd"]))

    def test_apply_rejects_unknown_failure_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            queue = root / "review-queue.jsonl"
            sheet = root / "review-sheet.md"
            updated = root / "review-queue-reviewed.jsonl"
            write_jsonl(queue, review_rows())
            result = run_script("write", "--review-queue", str(queue), "--output-file", str(sheet))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            sheet.write_text(
                sheet.read_text(encoding="utf-8").replace("Failure code: TODO", "Failure code: typo_code"),
                encoding="utf-8",
            )

            apply_result = run_script(
                "apply",
                "--review-queue",
                str(queue),
                "--review-sheet",
                str(sheet),
                "--output-file",
                str(updated),
                "--taxonomy",
                str(TAXONOMY),
            )

            self.assertEqual(apply_result.returncode, 1)
            self.assertIn("unsupported failure code typo_code", apply_result.stdout)

    def test_apply_logs_early_value_error_when_command_log_is_requested(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            queue = root / "review-queue.jsonl"
            sheet = root / "review-sheet.md"
            updated = root / "review-queue-reviewed.jsonl"
            command_log = root / "run-command-log.jsonl"
            write_jsonl(queue, review_rows())
            result = run_script("write", "--review-queue", str(queue), "--output-file", str(sheet))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            updated.write_text("already exists\n", encoding="utf-8")

            apply_result = run_script(
                "apply",
                "--review-queue",
                str(queue),
                "--review-sheet",
                str(sheet),
                "--output-file",
                str(updated),
                "--taxonomy",
                str(TAXONOMY),
                "--command-log",
                str(command_log),
            )

            self.assertEqual(apply_result.returncode, 1)
            self.assertIn("already exists", apply_result.stdout)
            log_rows = read_jsonl(command_log)
            self.assertEqual(log_rows[0]["returncode"], 1)
            self.assertEqual(log_rows[0]["accepted_returncodes"], [0, 1])


if __name__ == "__main__":
    unittest.main()

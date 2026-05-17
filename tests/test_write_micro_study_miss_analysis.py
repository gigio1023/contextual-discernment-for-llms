from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "write_micro_study_miss_analysis.py"
TAXONOMY = REPO_ROOT / "configs" / "eval_taxonomies" / "anti_pseudo_depth_v0.json"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


class WriteMicroStudyMissAnalysisTest(unittest.TestCase):
    def test_writes_summary_from_reviewed_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            review_queue = root / "review-queue.jsonl"
            output_json = root / "miss-analysis.json"
            output_md = root / "miss-analysis.md"
            write_jsonl(
                review_queue,
                [
                    {
                        "schema_version": "micro_study_review_item_v0",
                        "id": "run:item_0001:A0",
                        "run_id": "run",
                        "eval_name": "anti_pseudo_depth_v0",
                        "item_id": "item_0001",
                        "arm": "A0",
                        "domain": "pricing",
                        "failure_type": "generic_balance",
                        "review": {
                            "failure_code": "length_shortcut",
                            "rationale": "The answer rewarded polish over the decisive cost-risk hinge.",
                            "next_edit": "Add a shorter-but-operational contrast item.",
                        },
                    },
                    {
                        "schema_version": "micro_study_review_item_v0",
                        "id": "run:item_0002:A3",
                        "run_id": "run",
                        "eval_name": "anti_pseudo_depth_v0",
                        "item_id": "item_0002",
                        "arm": "A3",
                        "domain": "hiring",
                        "failure_type": "missing_decision_hinge",
                        "review": {
                            "failure_code": "missing_decision_hinge",
                            "rationale": "The judge ignored that the lead role depends on collaboration.",
                            "next_edit": "Add a rubric phrase that prioritizes role-specific failure modes.",
                        },
                    },
                ],
            )

            result = run_script(
                "--review-queue",
                str(review_queue),
                "--taxonomy",
                str(TAXONOMY),
                "--output-json",
                str(output_json),
                "--output-md",
                str(output_md),
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(output_json.read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], "micro_study_miss_analysis_v0")
            self.assertEqual(report["status"], "pass")
            self.assertEqual(report["failure_code_counts"]["length_shortcut"], 1)
            self.assertEqual(report["failure_code_counts_by_arm"]["A3"]["missing_decision_hinge"], 1)
            self.assertIn("| length_shortcut | 1 |", output_md.read_text(encoding="utf-8"))

    def test_todo_review_fields_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            review_queue = root / "review-queue.jsonl"
            output_json = root / "miss-analysis.json"
            write_jsonl(
                review_queue,
                [
                    {
                        "schema_version": "micro_study_review_item_v0",
                        "id": "run:item_0001:A0",
                        "run_id": "run",
                        "eval_name": "anti_pseudo_depth_v0",
                        "item_id": "item_0001",
                        "arm": "A0",
                        "failure_type": "generic_balance",
                        "review": {
                            "failure_code": "TODO",
                            "rationale": "TODO",
                            "next_edit": "TODO",
                        },
                    }
                ],
            )

            result = run_script(
                "--review-queue",
                str(review_queue),
                "--taxonomy",
                str(TAXONOMY),
                "--output-json",
                str(output_json),
            )

            self.assertEqual(result.returncode, 1)
            report = json.loads(output_json.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "fail")
            self.assertIn("review.failure_code is incomplete", result.stdout)


if __name__ == "__main__":
    unittest.main()

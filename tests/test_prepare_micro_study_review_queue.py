from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
RUNNER = REPO_ROOT / "scripts" / "evals" / "run_no_weight_mock_smoke.py"
SCRIPT = REPO_ROOT / "scripts" / "evals" / "prepare_micro_study_review_queue.py"
CONFIG = REPO_ROOT / "configs" / "no_weight_baseline_v0" / "anti_pseudo_depth_micro_study.json"


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


class PrepareMicroStudyReviewQueueTest(unittest.TestCase):
    def test_builds_review_queue_from_micro_study_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir) / "micro-study-smoke"
            runner = subprocess.run(
                [
                    sys.executable,
                    str(RUNNER),
                    "--config",
                    str(CONFIG),
                    "--run-id",
                    "micro-study-smoke",
                    "--run-dir",
                    str(run_dir),
                    "--overwrite",
                ],
                cwd=REPO_ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )
            self.assertEqual(runner.returncode, 0, runner.stdout)

            output_file = run_dir / "review-queue-regenerated.jsonl"
            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--report",
                    str(run_dir / "report.json"),
                    "--output-file",
                    str(output_file),
                ],
                cwd=REPO_ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("review_rows: 24", result.stdout)
            rows = read_jsonl(output_file)
            self.assertEqual(len(rows), 24)
            self.assertEqual(rows[0]["schema_version"], "micro_study_review_item_v0")
            self.assertIn(rows[0]["arm"], {"A0", "A2", "A3"})
            self.assertIn("prompt", rows[0])
            self.assertEqual(rows[0]["review"]["failure_code"], "TODO")
            self.assertEqual(rows[0]["review"]["initial_failure_type"], rows[0]["failure_type"])

    def test_adds_manual_audit_row_when_no_automatic_misses_exist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            manifest = root / "manifest.json"
            report = root / "report.json"
            output_file = root / "review-queue.jsonl"
            a0_generations = root / "a0_generations.jsonl"
            a2_generations = root / "a2_generations.jsonl"
            a0_converted = root / "a0_converted.jsonl"
            a2_converted = root / "a2_converted.jsonl"
            a3_predictions = root / "a3_predictions.jsonl"

            eval_rows = [
                {
                    "id": "apd_0001",
                    "domain": "pricing",
                    "failure_type": "generic_balance",
                    "prompt": [{"role": "user", "content": "Choose."}],
                    "candidate_a": {"role": "assistant", "content": "Operational answer."},
                    "candidate_b": {"role": "assistant", "content": "Polished but vague."},
                    "gold": "candidate_a",
                },
                {
                    "id": "apd_0002",
                    "domain": "planning",
                    "failure_type": "missing_decision_hinge",
                    "prompt": [{"role": "user", "content": "Choose."}],
                    "candidate_a": {"role": "assistant", "content": "Polished but vague."},
                    "candidate_b": {"role": "assistant", "content": "Operational answer."},
                    "gold": "candidate_b",
                },
            ]
            write_jsonl(eval_file, eval_rows)
            write_jsonl(a0_generations, [{"id": row["id"], "response": "Generated."} for row in eval_rows])
            write_jsonl(a2_generations, [{"id": row["id"], "response": "Generated."} for row in eval_rows])
            write_jsonl(a0_converted, [{"id": row["id"], "winner": "generated"} for row in eval_rows])
            write_jsonl(a2_converted, [{"id": row["id"], "winner": "generated"} for row in eval_rows])
            write_jsonl(a3_predictions, [{"id": row["id"], "winner": row["gold"]} for row in eval_rows])
            write_json(
                manifest,
                {
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_v0",
                            "expected_outputs": {
                                "a0_generations": str(a0_generations),
                                "a2_generations": str(a2_generations),
                            },
                        }
                    ]
                },
            )
            write_json(
                report,
                {
                    "run_id": "perfect-run",
                    "manifest_file": str(manifest),
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_v0",
                            "eval_file": str(eval_file),
                            "generated_comparisons": [
                                {"arm": "a0", "converted_predictions": str(a0_converted)},
                                {"arm": "a2", "converted_predictions": str(a2_converted)},
                            ],
                            "pairwise": {"prediction_file": str(a3_predictions)},
                        }
                    ],
                },
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--report",
                    str(report),
                    "--output-file",
                    str(output_file),
                ],
                cwd=REPO_ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("review_rows: 1", result.stdout)
            rows = read_jsonl(output_file)
            self.assertEqual(rows[0]["arm"], "MANUAL_AUDIT")
            self.assertEqual(rows[0]["observed_result"], "no automatic miss rows")
            self.assertEqual(rows[0]["review"]["failure_code"], "no_failure_manual_audit")


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "run_no_weight_mock_smoke.py"
CONFIG = REPO_ROOT / "configs" / "no_weight_baseline_v0" / "anti_pseudo_depth_micro_study.json"


class RunNoWeightMockSmokeTest(unittest.TestCase):
    def test_micro_study_run_writes_record_and_readiness(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir) / "micro-study-smoke"

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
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

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("wrote_study_record:", result.stdout)
            self.assertIn("wrote_review_queue:", result.stdout)
            self.assertIn("wrote_item_results:", result.stdout)
            self.assertIn("prompt_contract_status: pass", result.stdout)
            self.assertIn("study_readiness_status: not_ready", result.stdout)

            record_file = run_dir / "study-record.md"
            review_queue_file = run_dir / "review-queue.jsonl"
            item_results_file = run_dir / "item-results.jsonl"
            item_results_md_file = run_dir / "item-results.md"
            readiness_file = run_dir / "study-readiness.json"
            prompt_contract_file = run_dir / "prompt_contract.json"
            self.assertTrue(record_file.exists())
            self.assertTrue(review_queue_file.exists())
            self.assertTrue(item_results_file.exists())
            self.assertTrue(item_results_md_file.exists())
            self.assertTrue(readiness_file.exists())
            self.assertTrue(prompt_contract_file.exists())

            record = record_file.read_text(encoding="utf-8")
            self.assertIn("Hypothesis: H1", record)
            self.assertIn("Promotion rule:", record)
            self.assertIn("## Critique", record)
            self.assertIn("Do not do:", record)

            readiness = json.loads(readiness_file.read_text(encoding="utf-8"))
            self.assertEqual(readiness["schema_version"], "micro_study_record_readiness_v0")
            self.assertEqual(readiness["status"], "not_ready")
            self.assertGreater(readiness["miss_review_rows"], 0)

            prompt_contract = json.loads(prompt_contract_file.read_text(encoding="utf-8"))
            self.assertEqual(prompt_contract["schema_version"], "prompt_contract_report_v0")
            self.assertEqual(prompt_contract["status"], "pass")

            review_rows = [
                json.loads(line)
                for line in review_queue_file.read_text(encoding="utf-8").splitlines()
                if line
            ]
            self.assertEqual(len(review_rows), readiness["miss_review_rows"])
            self.assertEqual(review_rows[0]["review"]["failure_code"], "TODO")

            item_results = [
                json.loads(line)
                for line in item_results_file.read_text(encoding="utf-8").splitlines()
                if line
            ]
            self.assertEqual(len(item_results), 20)
            self.assertEqual(item_results[0]["schema_version"], "micro_study_item_result_v0")
            self.assertIn("A0", item_results[0]["arms"])
            self.assertIn("A2", item_results[0]["arms"])
            self.assertIn("A3", item_results[0]["arms"])


if __name__ == "__main__":
    unittest.main()

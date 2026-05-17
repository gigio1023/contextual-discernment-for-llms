from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "check_pilot_promotion_readiness.py"
REQUIRED_EVALS = [
    "anti_pseudo_depth_v0",
    "brain_insight_v0",
    "counterframe_anti_sycophancy_v0",
    "capability_retention_v0",
    "personal_drift_v0",
]


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def complete_eval_report(name: str) -> dict:
    return {
        "name": name,
        "eval_file": f"data/evals/{name}/public_synthetic_seed.jsonl",
        "items": 24,
        "domains": {"coding": 12, "planning": 12},
        "failure_types": {"mode_leakage": 12, "pseudo_depth": 12},
        "gold": {"candidate_a": 12, "candidate_b": 12},
        "pairwise": {
            "prediction_file": f"experiments/no_weight_baseline_v0/smoke/{name}/a3.jsonl",
            "status": "complete",
            "scored_items": 24,
            "correct": 18,
            "accuracy": 0.75,
            "error_rate": 0.25,
            "missing_predictions": [],
            "extra_predictions": [],
            "errors_by_failure_type": {},
        },
        "generated_comparisons": [
            {
                "arm": "a0",
                "converted_predictions": f"experiments/no_weight_baseline_v0/smoke/{name}/a0.jsonl",
                "status": "complete",
                "scored_items": 24,
                "wins": {"generated": 10, "reference": 14},
                "arms_seen": {"a0": 24},
                "generated_win_rate": 0.416667,
                "reference_win_rate": 0.583333,
                "missing_predictions": [],
                "extra_predictions": [],
            },
            {
                "arm": "a2",
                "converted_predictions": f"experiments/no_weight_baseline_v0/smoke/{name}/a2.jsonl",
                "status": "complete",
                "scored_items": 24,
                "wins": {"generated": 14, "reference": 10},
                "arms_seen": {"a2": 24},
                "generated_win_rate": 0.583333,
                "reference_win_rate": 0.416667,
                "missing_predictions": [],
                "extra_predictions": [],
            },
        ],
    }


class PilotPromotionReadinessTest(unittest.TestCase):
    def test_reports_ready_only_when_required_no_weight_artifacts_are_complete(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            source_report = root / "report.json"
            readiness_report = root / "readiness.json"
            write_json(
                source_report,
                {
                    "schema_version": "no_weight_baseline_report_v0",
                    "run_id": "complete-no-weight-report",
                    "notes": "Real no-weight inference outputs attached.",
                    "model": {
                        "name": "Qwen/Qwen2.5-Coder-32B-Instruct",
                        "provider": "hf-inference-providers",
                        "weight_update": False,
                    },
                    "data_gates": [
                        {
                            "name": "public_synthetic_lexical_decontamination",
                            "type": "lexical_decontamination",
                            "required": True,
                            "status": "pass",
                            "match_count": 0,
                        }
                    ],
                    "evals": [complete_eval_report(name) for name in REQUIRED_EVALS],
                },
            )

            result = run_script(
                "--report",
                str(source_report),
                "--output-file",
                str(readiness_report),
                "--target",
                "reranker",
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            output = read_json(readiness_report)
            self.assertEqual(output["schema_version"], "pilot_promotion_readiness_report_v0")
            self.assertEqual(output["status"], "ready")
            self.assertEqual(output["blockers"], [])

    def test_blocks_mock_or_materialization_only_reports(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            source_report = root / "report.json"
            readiness_report = root / "readiness.json"
            write_json(
                source_report,
                {
                    "schema_version": "no_weight_baseline_report_v0",
                    "run_id": "complete-mock-smoke",
                    "notes": "Materialized prompt and judge batches only. No model inference has been run.",
                    "model": {"name": "mock-smoke", "weight_update": False},
                    "data_gates": [
                        {
                            "name": "public_synthetic_lexical_decontamination",
                            "type": "lexical_decontamination",
                            "required": True,
                            "status": "pass",
                            "match_count": 0,
                        }
                    ],
                    "evals": [complete_eval_report(name) for name in REQUIRED_EVALS],
                },
            )

            result = run_script(
                "--report",
                str(source_report),
                "--output-file",
                str(readiness_report),
                "--target",
                "reranker",
            )

            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            output = read_json(readiness_report)
            self.assertEqual(output["status"], "not_ready")
            codes = {entry["code"] for entry in output["blockers"]}
            self.assertIn("mock_model_not_promotable", codes)
            self.assertIn("materialization_only_report", codes)


if __name__ == "__main__":
    unittest.main()

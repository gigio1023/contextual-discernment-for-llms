from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "data" / "check_preference_dataset_readiness.py"


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")


def run_checker(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )


def audit_report(row_count: int = 300) -> dict:
    return {
        "schema_version": "preference_label_audit_v0",
        "status": "pass",
        "row_count": row_count,
        "task_family_counts": {
            "anti_pseudo_depth": 80,
            "counterframe_anti_sycophancy": 80,
            "retention_mode_routing": 60,
            "brain_insight": 40,
            "grounding_source_discipline": 40,
        },
        "privacy_level_counts": {"public_synthetic": row_count},
        "length_shortcut_review_count": 10,
    }


def decontamination_report(match_count: int = 0) -> dict:
    return {
        "schema_version": "decontamination_report_v0",
        "match_count": match_count,
        "train_segments": 1,
        "eval_segments": 1,
        "matches": [],
    }


class CheckPreferenceDatasetReadinessTest(unittest.TestCase):
    def test_ready_when_audit_decontamination_and_quotas_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            audit = root / "audit.json"
            decon = root / "decontamination.json"
            output = root / "readiness.json"
            write_json(audit, audit_report())
            write_json(decon, decontamination_report())

            result = run_checker(
                "--audit-report",
                str(audit),
                "--decontamination-report",
                str(decon),
                "--output-file",
                str(output),
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("status: ready", result.stdout)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], "preference_dataset_readiness_report_v0")
            self.assertEqual(report["status"], "ready")
            self.assertEqual(report["blockers"], [])

    def test_blocks_tiny_sample_without_decontamination(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            audit = root / "audit.json"
            output = root / "readiness.json"
            tiny = audit_report(row_count=5)
            tiny["task_family_counts"] = {
                "anti_pseudo_depth": 1,
                "counterframe_anti_sycophancy": 1,
                "retention_mode_routing": 1,
            }
            tiny["length_shortcut_review_count"] = 1
            write_json(audit, tiny)

            result = run_checker(
                "--audit-report",
                str(audit),
                "--output-file",
                str(output),
            )

            self.assertEqual(result.returncode, 2)
            report = json.loads(output.read_text(encoding="utf-8"))
            blocker_codes = {blocker["code"] for blocker in report["blockers"]}
            self.assertIn("too_few_preference_rows", blocker_codes)
            self.assertIn("missing_decontamination_report", blocker_codes)
            self.assertIn("task_family_quota_not_met", blocker_codes)


if __name__ == "__main__":
    unittest.main()

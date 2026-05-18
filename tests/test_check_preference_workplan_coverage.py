from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "data" / "check_preference_workplan_coverage.py"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def run_checker(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )


def work_item(item_id: str = "pref_work_apd_0001") -> dict:
    return {
        "schema_version": "preference_generation_work_item_v0",
        "id": item_id,
        "task_family": "anti_pseudo_depth",
        "privacy_level": "public_synthetic",
        "split": "train",
        "label_source": "public_synthetic_author",
        "domain": "product_prioritization",
        "failure_type": "fluent_non_operational_answer",
        "rubric_tags": ["anti_pseudo_depth", "decision_hinge"],
    }


def preference_row(work_item_id: str = "pref_work_apd_0001") -> dict:
    return {
        "id": "pref_apd_0001",
        "work_item_id": work_item_id,
        "task_family": "anti_pseudo_depth",
        "privacy_level": "public_synthetic",
        "split": "train",
        "label_source": "public_synthetic_author",
        "domain": "product_prioritization",
        "failure_type": "fluent_non_operational_answer",
        "prompt": [{"role": "user", "content": "Should we keep this project?"}],
        "chosen": [{"role": "assistant", "content": "Pause and test retained usage."}],
        "rejected": [{"role": "assistant", "content": "Reflect on strategic implications."}],
        "preference_reason": "Chosen names the operational test.",
        "rubric_tags": ["anti_pseudo_depth", "decision_hinge"],
    }


class CheckPreferenceWorkplanCoverageTest(unittest.TestCase):
    def test_passes_matching_partial_batch_with_warning(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            workplan = root / "workplan.jsonl"
            preference = root / "preference.jsonl"
            output = root / "coverage.json"
            write_jsonl(workplan, [work_item("pref_work_apd_0001"), work_item("pref_work_apd_0002")])
            write_jsonl(preference, [preference_row("pref_work_apd_0001")])

            result = run_checker(
                "--workplan-file",
                str(workplan),
                "--preference-file",
                str(preference),
                "--output-file",
                str(output),
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "pass")
            self.assertEqual(report["covered_work_items"], 1)
            self.assertEqual(report["remaining_work_items"], 1)
            self.assertEqual(report["warnings"][0]["code"], "partial_workplan_coverage")

    def test_blocks_unknown_work_item_and_field_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            workplan = root / "workplan.jsonl"
            preference = root / "preference.jsonl"
            output = root / "coverage.json"
            bad_row = preference_row("missing_work_item")
            bad_row["domain"] = "wrong_domain"
            write_jsonl(workplan, [work_item()])
            write_jsonl(preference, [bad_row])

            result = run_checker(
                "--workplan-file",
                str(workplan),
                "--preference-file",
                str(preference),
                "--output-file",
                str(output),
            )

            self.assertEqual(result.returncode, 2)
            report = json.loads(output.read_text(encoding="utf-8"))
            blocker_codes = {blocker["code"] for blocker in report["blockers"]}
            self.assertIn("unknown_work_item_id", blocker_codes)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "data" / "materialize_preference_workplan.py"
PUBLIC_CONFIG = (
    REPO_ROOT
    / "configs"
    / "preference_dataset_v0"
    / "public_synthetic_reranker_pilot_workplan.json"
)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )


class MaterializePreferenceWorkplanTest(unittest.TestCase):
    def test_materializes_public_reranker_pilot_workplan(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            output = root / "workplan.jsonl"
            report_file = root / "report.json"

            result = run_script(
                "--config",
                str(PUBLIC_CONFIG),
                "--output-file",
                str(output),
                "--report-file",
                str(report_file),
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("work_items: 300", result.stdout)
            rows = read_jsonl(output)
            self.assertEqual(len(rows), 300)
            self.assertEqual(rows[0]["schema_version"], "preference_generation_work_item_v0")
            self.assertEqual(rows[0]["privacy_level"], "public_synthetic")
            self.assertFalse(rows[0]["output_contract"].get("training_data", False))
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], "preference_workplan_report_v0")
            self.assertEqual(report["item_count"], 300)
            self.assertEqual(report["task_family_counts"]["retention_mode_routing"], 60)

    def test_rejects_private_workplan_without_explicit_allow_private(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            config = json.loads(PUBLIC_CONFIG.read_text(encoding="utf-8"))
            config["privacy_level"] = "private_seeded"
            config_path = root / "private_config.json"
            write_json(config_path, config)

            result = run_script(
                "--config",
                str(config_path),
                "--output-file",
                str(root / "workplan.jsonl"),
                "--report-file",
                str(root / "report.json"),
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("private workplans require --allow-private", result.stdout)


if __name__ == "__main__":
    unittest.main()

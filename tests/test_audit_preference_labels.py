from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "data" / "audit_preference_labels.py"
PREFERENCE_SAMPLE = (
    REPO_ROOT
    / "data"
    / "processed"
    / "public_synthetic"
    / "contextual_discernment_preference_sample.jsonl"
)


def run_audit(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def preference_row() -> dict:
    return {
        "id": "pref_missing_label_source",
        "task_family": "anti_pseudo_depth",
        "privacy_level": "public_synthetic",
        "split": "train_sample",
        "prompt": [{"role": "user", "content": "Should we keep the project?"}],
        "chosen": [{"role": "assistant", "content": "Pause and test the real dependency."}],
        "rejected": [{"role": "assistant", "content": "Reflect on the broader strategic meaning."}],
        "preference_reason": "Chosen gives a concrete decision test.",
        "rubric_tags": ["anti_pseudo_depth"],
    }


class AuditPreferenceLabelsTest(unittest.TestCase):
    def test_public_sample_audit_passes_and_reports_label_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            report_file = Path(tmp_dir) / "audit.json"

            result = run_audit(str(PREFERENCE_SAMPLE), "--report-file", str(report_file))

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("status: pass", result.stdout)
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], "preference_label_audit_v0")
            self.assertEqual(report["row_count"], 5)
            self.assertEqual(report["label_source_counts"], {"public_synthetic_author": 5})

    def test_missing_label_source_blocks_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            data_file = root / "preference.jsonl"
            report_file = root / "audit.json"
            write_jsonl(data_file, [preference_row()])

            result = run_audit(str(data_file), "--report-file", str(report_file))

            self.assertEqual(result.returncode, 2)
            self.assertIn("status: blocked", result.stdout)
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["blockers"][0]["code"], "missing_label_source")

    def test_model_label_source_requires_label_model(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            data_file = root / "preference.jsonl"
            report_file = root / "audit.json"
            row = preference_row()
            row["label_source"] = "public_synthetic_model"
            write_jsonl(data_file, [row])

            result = run_audit(str(data_file), "--report-file", str(report_file))

            self.assertEqual(result.returncode, 2)
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["blockers"][0]["code"], "missing_label_model")

    def test_model_label_source_reports_label_model(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            data_file = root / "preference.jsonl"
            report_file = root / "audit.json"
            row = preference_row()
            row["label_source"] = "public_synthetic_model"
            row["label_model"] = "gpt-5.5"
            write_jsonl(data_file, [row])

            result = run_audit(str(data_file), "--report-file", str(report_file))

            self.assertEqual(result.returncode, 0, result.stdout)
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["label_model_counts"], {"gpt-5.5": 1})


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_check_micro_study_evidence_package import write_ready_package
from test_check_micro_study_record_readiness import READY_RECORD


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "finalize_micro_study_package.py"
CONFIG = REPO_ROOT / "configs" / "no_weight_baseline_v0" / "anti_pseudo_depth_micro_study.json"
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


def replace_review_queue_with_valid_rows(run_dir: Path) -> None:
    write_jsonl(
        run_dir / "review-queue.jsonl",
        [
            {
                "schema_version": "micro_study_review_item_v0",
                "id": "ready-run:apd_0001:A0",
                "run_id": "ready-run",
                "eval_name": "anti_pseudo_depth_v0",
                "item_id": "apd_0001",
                "arm": "A0",
                "domain": "pricing",
                "failure_type": "missing_decision_hinge",
                "review": {
                    "failure_code": "missing_decision_hinge",
                    "rationale": "The model missed the decisive pricing constraint.",
                    "next_edit": "Add a near-neighbor item that forces the price-risk hinge.",
                },
            }
        ],
    )
    (run_dir / "review-sheet.md").write_text(
        "\n".join(
            [
                "# Micro-Study Review Sheet",
                "",
                "## ready-run:apd_0001:A0",
                "",
                "Review:",
                "Failure code: missing_decision_hinge",
                "Rationale: The model missed the decisive pricing constraint.",
                "Next edit: Add a near-neighbor item that forces the price-risk hinge.",
                "",
            ]
        ),
        encoding="utf-8",
    )


def ready_record_for_run(run_dir: Path) -> str:
    return (
        READY_RECORD.replace("Run id: real-run", "Run id: ready-run")
        .replace(
            "experiments/no_weight_baseline_v0/real-run/report.json",
            str(run_dir / "report.json"),
        )
        .replace(
            "experiments/no_weight_baseline_v0/real-run/manifest.json",
            str(run_dir / "manifest.json"),
        )
    )


class FinalizeMicroStudyPackageTest(unittest.TestCase):
    def test_finalizes_ready_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            command_log = run_dir / "run-command-log.jsonl"
            for path in ("miss-analysis.json", "miss-analysis.md", "study-readiness.json", "evidence-package.json"):
                target = run_dir / path
                if target.exists():
                    target.unlink()
            replace_review_queue_with_valid_rows(run_dir)
            (run_dir / "study-record.md").write_text(ready_record_for_run(run_dir), encoding="utf-8")

            result = run_script(
                "--run-dir",
                str(run_dir),
                "--config",
                str(CONFIG),
                "--taxonomy",
                str(TAXONOMY),
                "--command-log",
                str(command_log),
                "--require-real-model",
                "--require-command-log",
                "--require-gpu-runtime",
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("evidence_package_status: ready", result.stdout)
            self.assertIn("evidence_package_blockers: 0", result.stdout)
            evidence = json.loads((run_dir / "evidence-package.json").read_text(encoding="utf-8"))
            self.assertEqual(evidence["status"], "ready")
            command_log_rows = [json.loads(line) for line in command_log.read_text(encoding="utf-8").splitlines()]
            self.assertIn("finalize_micro_study_package.py", " ".join(command_log_rows[-1]["cmd"]))
            self.assertEqual(command_log_rows[-1]["returncode"], 0)
            self.assertEqual(command_log_rows[-1]["accepted_returncodes"], [0, 1])
            evidence = json.loads((run_dir / "evidence-package.json").read_text(encoding="utf-8"))
            self.assertEqual(evidence["command_log_summary"]["rows"], len(command_log_rows))
            self.assertEqual(
                evidence["command_log_summary"]["sha256"],
                hashlib.sha256(command_log.read_bytes()).hexdigest(),
            )
            self.assertEqual(
                evidence["artifact_hashes"]["command_log"]["sha256"],
                hashlib.sha256(command_log.read_bytes()).hexdigest(),
            )
            self.assertEqual(
                evidence["artifact_hashes"]["taxonomy"]["sha256"],
                hashlib.sha256(TAXONOMY.read_bytes()).hexdigest(),
            )
            self.assertTrue(evidence["taxonomy_checked"])
            miss_analysis = json.loads((run_dir / "miss-analysis.json").read_text(encoding="utf-8"))
            self.assertEqual(miss_analysis["status"], "pass")

    def test_returns_failure_when_review_queue_still_has_todo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            for path in ("miss-analysis.json", "miss-analysis.md", "study-readiness.json", "evidence-package.json"):
                target = run_dir / path
                if target.exists():
                    target.unlink()
            (run_dir / "study-record.md").write_text(ready_record_for_run(run_dir), encoding="utf-8")
            write_jsonl(
                run_dir / "review-queue.jsonl",
                [
                    {
                        "schema_version": "micro_study_review_item_v0",
                        "id": "ready-run:apd_0001:A0",
                        "run_id": "ready-run",
                        "eval_name": "anti_pseudo_depth_v0",
                        "item_id": "apd_0001",
                        "arm": "A0",
                        "review": {
                            "failure_code": "TODO",
                            "rationale": "TODO",
                            "next_edit": "TODO",
                        },
                    }
                ],
            )

            result = run_script(
                "--run-dir",
                str(run_dir),
                "--config",
                str(CONFIG),
                "--taxonomy",
                str(TAXONOMY),
                "--require-real-model",
                "--require-command-log",
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("miss_analysis_status: fail", result.stdout)
            self.assertIn("evidence_package_status: not_ready", result.stdout)
            self.assertIn("evidence_package_blockers:", result.stdout)
            self.assertIn("blocker: review_queue_incomplete_review:", result.stdout)

    def test_logs_early_value_error_when_command_log_is_requested(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            command_log = run_dir / "run-command-log.jsonl"

            result = run_script(
                "--run-dir",
                str(run_dir),
                "--config",
                str(CONFIG),
                "--taxonomy",
                str(TAXONOMY),
                "--command-log",
                str(command_log),
                "--require-real-model",
                "--require-command-log",
                "--require-gpu-runtime",
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("required file does not exist", result.stdout)
            command_log_rows = [json.loads(line) for line in command_log.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(command_log_rows[0]["returncode"], 1)
            self.assertEqual(command_log_rows[0]["accepted_returncodes"], [0, 1])


if __name__ == "__main__":
    unittest.main()

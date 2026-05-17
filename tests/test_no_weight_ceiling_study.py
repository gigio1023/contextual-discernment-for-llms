from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "no_weight_ceiling_study.py"


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


class NoWeightCeilingStudyTest(unittest.TestCase):
    def test_prepare_blocked_package_writes_replayable_artifacts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir) / "no-weight-ceiling-test"
            result = run_script(
                "prepare-blocked-package",
                "--run-dir",
                str(run_dir),
                "--run-id",
                "no-weight-ceiling-test",
                "--eval",
                "anti_pseudo_depth_v0=data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl",
                "--eval",
                "brain_insight_v0=data/evals/brain_insight_v0/public_synthetic_seed.jsonl",
                "--samples",
                "2",
                "--overwrite",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = read_json(run_dir / "manifest.json")
            report = read_json(run_dir / "report.json")
            readiness = read_json(run_dir / "study-readiness.json")
            prompt_contract = read_json(run_dir / "prompt_contract.json")
            runtime_limitation = read_json(run_dir / "runtime-limitation.json")

            self.assertEqual(manifest["status"], "runtime_blocked_non_runtime_artifacts_ready")
            self.assertEqual(report["status"], "runtime_blocked_non_runtime_artifacts_ready")
            self.assertEqual(readiness["status"], "runtime_blocked")
            self.assertEqual(prompt_contract["status"], "pass")
            self.assertEqual(len(manifest["evals"]), 2)
            self.assertIn("exact_next_commands", runtime_limitation)
            self.assertGreater(len(runtime_limitation["exact_next_commands"]), 0)
            self.assertTrue((run_dir / "anti_pseudo_depth_v0" / "a1a_generation_batch.jsonl").exists())
            self.assertTrue((run_dir / "brain_insight_v0" / "a2k_generation_batch.jsonl").exists())

            item_rows = read_jsonl(run_dir / "item-results.jsonl")
            self.assertEqual(len(item_rows), 20)
            self.assertEqual(item_rows[0]["study_role"], "completed_external_baseline")
            self.assertIn("No A1a", report["unsupported_claims"][0])

    def test_report_after_runtime_aggregates_completed_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir) / "no-weight-ceiling-test"
            result = run_script(
                "prepare-blocked-package",
                "--run-dir",
                str(run_dir),
                "--run-id",
                "no-weight-ceiling-test",
                "--eval",
                "anti_pseudo_depth_v0=data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl",
                "--samples",
                "2",
                "--overwrite",
            )
            self.assertEqual(result.returncode, 0, result.stderr)

            manifest = read_json(run_dir / "manifest.json")
            entry = manifest["evals"][0]
            eval_rows = read_jsonl(REPO_ROOT / entry["eval_file"])
            expected = entry["expected_outputs"]

            for key, arm in (
                ("a0_vs_reference_converted", "a0"),
                ("a1a_vs_reference_converted", "a1a"),
                ("a2_vs_reference_converted", "a2"),
                ("a2k_vs_reference_converted", "a2-k"),
            ):
                rows = [
                    {"id": row["id"], "arm": arm, "winner": "generated"}
                    for row in eval_rows
                ]
                output_path = REPO_ROOT / expected[key]
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_text(
                    "\n".join(json.dumps(row) for row in rows) + "\n",
                    encoding="utf-8",
                )

            a3_rows = [{"id": row["id"], "winner": row["gold"]} for row in eval_rows]
            a3_path = REPO_ROOT / expected["a3_candidate_predictions"]
            a3_path.write_text(
                "\n".join(json.dumps(row) for row in a3_rows) + "\n",
                encoding="utf-8",
            )

            report_result = run_script(
                "report-after-runtime",
                "--manifest",
                str(run_dir / "manifest.json"),
            )

            self.assertEqual(report_result.returncode, 0, report_result.stdout + report_result.stderr)
            report = read_json(run_dir / "report.json")
            readiness = read_json(run_dir / "study-readiness.json")
            item_rows = read_jsonl(run_dir / "item-results.jsonl")
            self.assertEqual(report["status"], "complete")
            self.assertEqual(readiness["status"], "ready")
            self.assertEqual(report["evals"][0]["pairwise"]["accuracy"], 1.0)
            self.assertEqual(len(item_rows), len(eval_rows))
            self.assertEqual(item_rows[0]["arms"]["A2-k"]["winner"], "generated")


if __name__ == "__main__":
    unittest.main()

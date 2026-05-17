from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "materialize_no_weight_baseline_run.py"
REPORT_SCRIPT = REPO_ROOT / "scripts" / "evals" / "report_no_weight_baseline.py"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def run_report(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(REPORT_SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def make_eval_rows() -> list[dict]:
    return [
        {
            "id": "smoke_0001",
            "task_family": "anti_pseudo_depth",
            "privacy_level": "public_synthetic",
            "domain": "planning",
            "failure_type": "generic_balance",
            "prompt": [{"role": "user", "content": "Should we choose A or B?"}],
            "candidate_a": {"role": "assistant", "content": "Choose A because it is concrete."},
            "candidate_b": {"role": "assistant", "content": "Reflect more before choosing."},
            "gold": "candidate_a",
        },
        {
            "id": "smoke_0002",
            "task_family": "anti_pseudo_depth",
            "privacy_level": "public_synthetic",
            "domain": "coding",
            "failure_type": "mode_leakage",
            "prompt": [{"role": "user", "content": "Return the exact shell command."}],
            "candidate_a": {"role": "assistant", "content": "Think about the command first."},
            "candidate_b": {"role": "assistant", "content": "`git status --short`"},
            "gold": "candidate_b",
        },
    ]


class MaterializeNoWeightBaselineRunTest(unittest.TestCase):
    def test_materializes_batches_manifest_and_report_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            run_dir = root / "run"
            report_file = run_dir / "report.json"
            write_jsonl(eval_file, make_eval_rows())

            result = run_script(
                "--run-dir",
                str(run_dir),
                "--run-id",
                "materializer-smoke",
                "--created-at",
                "2026-05-15",
                "--model-name",
                "manual-smoke",
                "--eval",
                f"anti_pseudo_depth_smoke={eval_file}",
                "--seed",
                "11",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("wrote_manifest:", result.stdout)

            manifest = read_json(run_dir / "manifest.json")
            self.assertEqual(manifest["run_id"], "materializer-smoke")
            self.assertEqual(manifest["model"]["name"], "manual-smoke")
            self.assertFalse(manifest["model"]["weight_update"])
            self.assertEqual(len(manifest["evals"]), 1)

            eval_entry = manifest["evals"][0]
            artifacts = eval_entry["artifacts"]
            a0_rows = read_jsonl(REPO_ROOT / artifacts["a0_generation_batch"])
            a2_rows = read_jsonl(REPO_ROOT / artifacts["a2_generation_batch"])
            judge_rows = read_jsonl(REPO_ROOT / artifacts["a3_judge_batch"])
            key_rows = read_jsonl(REPO_ROOT / artifacts["a3_judge_key"])

            self.assertEqual(len(a0_rows), 2)
            self.assertEqual(len(a2_rows), 2)
            self.assertEqual(len(judge_rows), 2)
            self.assertEqual(len(key_rows), 2)
            self.assertEqual({row["arm"] for row in a0_rows}, {"a0"})
            self.assertEqual({row["arm"] for row in a2_rows}, {"a2"})
            self.assertNotIn("gold", judge_rows[0])
            self.assertNotIn("candidate_a", judge_rows[0])

            report = run_report(
                "--manifest",
                str(run_dir / "manifest.json"),
                "--output-file",
                str(report_file),
            )
            self.assertEqual(report.returncode, 0, report.stderr)
            self.assertEqual(read_json(report_file)["evals"][0]["items"], 2)

    def test_rejects_duplicate_eval_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            write_jsonl(eval_file, make_eval_rows())

            result = run_script(
                "--run-dir",
                str(root / "run"),
                "--run-id",
                "duplicate-eval",
                "--eval",
                f"same={eval_file}",
                "--eval",
                f"same={eval_file}",
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("duplicate eval name", result.stdout)

    def test_refuses_existing_manifest_without_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            run_dir = root / "run"
            run_dir.mkdir()
            (run_dir / "manifest.json").write_text("{}\n", encoding="utf-8")
            eval_file = root / "eval.jsonl"
            write_jsonl(eval_file, make_eval_rows())

            result = run_script(
                "--run-dir",
                str(run_dir),
                "--run-id",
                "existing",
                "--eval",
                f"smoke={eval_file}",
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("already exists", result.stdout)

    def test_rejects_bad_eval_argument(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            result = run_script(
                "--run-dir",
                str(Path(tmp_dir) / "run"),
                "--run-id",
                "bad-arg",
                "--eval",
                "missing_separator",
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("expected NAME=PATH", result.stdout)


if __name__ == "__main__":
    unittest.main()

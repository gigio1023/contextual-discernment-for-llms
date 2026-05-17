from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "package_micro_study_evidence_bundle.py"


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class PackageMicroStudyEvidenceBundleTest(unittest.TestCase):
    def test_packages_ready_run_with_manifest_references(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            repo = root / "repo"
            run_dir = repo / "experiments" / "no_weight_baseline_v0" / "real-run"
            config = repo / "configs" / "no_weight_baseline_v0" / "anti_pseudo_depth_micro_study.json"
            eval_file = repo / "data" / "evals" / "anti_pseudo_depth_v0" / "public_synthetic_seed.jsonl"
            output_file = root / "bundle.zip"

            config.parent.mkdir(parents=True, exist_ok=True)
            config.write_text("{}\n", encoding="utf-8")
            eval_file.parent.mkdir(parents=True, exist_ok=True)
            eval_file.write_text('{"id":"apd_0001"}\n', encoding="utf-8")
            (run_dir / "a0_batch.jsonl").parent.mkdir(parents=True, exist_ok=True)
            (run_dir / "a0_batch.jsonl").write_text('{"id":"apd_0001"}\n', encoding="utf-8")
            (run_dir / "a0_generations.jsonl").write_text('{"id":"apd_0001"}\n', encoding="utf-8")
            write_json(
                run_dir / "manifest.json",
                {
                    "schema_version": "no_weight_baseline_manifest_v0",
                    "run_config": {
                        "config_file": "configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json"
                    },
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_v0",
                            "eval_file": "data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl",
                            "artifacts": {"a0_generation_batch": str(run_dir / "a0_batch.jsonl")},
                            "expected_outputs": {"a0_generations": str(run_dir / "a0_generations.jsonl")},
                        }
                    ],
                },
            )
            write_json(run_dir / "evidence-package.json", {"status": "ready"})

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--run-dir",
                    str(run_dir),
                    "--repo-root",
                    str(repo),
                    "--output-file",
                    str(output_file),
                    "--require-ready",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["evidence_package_status"], "ready")
            self.assertTrue(output_file.exists())
            with zipfile.ZipFile(output_file) as bundle:
                names = set(bundle.namelist())
                self.assertIn("bundle-manifest.json", names)
                self.assertIn("experiments/no_weight_baseline_v0/real-run/manifest.json", names)
                self.assertIn("configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json", names)
                self.assertIn("data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl", names)
                bundle_manifest = json.loads(bundle.read("bundle-manifest.json"))
            self.assertEqual(bundle_manifest["evidence_package_status"], "ready")
            self.assertEqual(bundle_manifest["missing_referenced_files"], [])

    def test_require_ready_rejects_not_ready_evidence_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir) / "run"
            run_dir.mkdir()
            write_json(run_dir / "evidence-package.json", {"status": "not_ready"})
            (run_dir / "manifest.json").write_text("{}\n", encoding="utf-8")

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--run-dir",
                    str(run_dir),
                    "--output-file",
                    str(Path(tmp_dir) / "bundle.zip"),
                    "--require-ready",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("expected 'ready'", result.stdout)


if __name__ == "__main__":
    unittest.main()

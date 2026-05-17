from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "training" / "check_colab_runtime_report.py"


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


class CheckColabRuntimeReportTest(unittest.TestCase):
    def test_t4_runtime_is_smoke_capable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_file = root / "runtime.json"
            output_file = root / "check.json"
            write_json(
                input_file,
                {
                    "schema_version": "colab_runtime_report_v0",
                    "runtime": {"is_colab_path": True},
                    "torch": {
                        "torch_installed": True,
                        "cuda_available": True,
                        "gpu_name": "Tesla T4",
                        "gpu_total_memory_gb": 15.0,
                        "bf16_supported": False,
                    },
                    "cuda_smoke": {
                        "schema_version": "colab_t4_cuda_smoke_v0",
                        "status": "pass",
                        "blockers": [],
                    },
                    "packages": {
                        "uv": "uv 0.8.0",
                        "torch": "2.8.0",
                        "transformers": "4.56.0",
                        "datasets": "4.0.0",
                        "trl": "0.22.0",
                        "peft": "0.17.0",
                        "accelerate": "1.10.0",
                        "bitsandbytes": "0.47.0",
                        "xformers": "0.0.32",
                        "unsloth": "installed",
                    },
                },
            )

            result = run_script("--report", str(input_file), "--output-file", str(output_file))

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(output_file.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "smoke_capable")
            self.assertEqual(report["blockers"], [])
            self.assertIn("The CUDA smoke check passed and used the GPU.", report["recommendations"])

    def test_failed_cuda_smoke_blocks_gpu_runtime(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_file = root / "runtime.json"
            output_file = root / "check.json"
            write_json(
                input_file,
                {
                    "schema_version": "colab_runtime_report_v0",
                    "runtime": {"is_colab_path": True},
                    "torch": {
                        "torch_installed": True,
                        "cuda_available": True,
                        "gpu_name": "Tesla T4",
                        "gpu_total_memory_gb": 15.0,
                        "bf16_supported": False,
                    },
                    "cuda_smoke": {
                        "schema_version": "colab_t4_cuda_smoke_v0",
                        "status": "blocked",
                        "blockers": ["CUDA smoke failed"],
                    },
                    "packages": {"uv": "uv 0.8.0", "torch": "2.8.0"},
                },
            )

            result = run_script("--report", str(input_file), "--output-file", str(output_file))

            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            report = json.loads(output_file.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "diagnostics_only")
            self.assertEqual(report["blockers"][0]["code"], "cuda_smoke_failed")

    def test_tpu_runtime_blocks_default_training_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            input_file = root / "runtime.json"
            output_file = root / "check.json"
            write_json(
                input_file,
                {
                    "schema_version": "colab_runtime_report_v0",
                    "runtime": {"is_colab_path": True, "tpu_name": "v5e-1"},
                    "torch": {"torch_installed": True, "cuda_available": False},
                    "packages": {"uv": "uv 0.8.0", "torch": "2.8.0"},
                },
            )

            result = run_script("--report", str(input_file), "--output-file", str(output_file))

            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            report = json.loads(output_file.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "diagnostics_only")
            self.assertEqual(report["blockers"][0]["code"], "tpu_not_default_path")

    def test_missing_report_fails_without_traceback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing = Path(tmp_dir) / "missing.json"

            result = run_script("--report", str(missing))

            self.assertEqual(result.returncode, 1)
            self.assertIn("error:", result.stdout)
            self.assertNotIn("Traceback", result.stdout)


if __name__ == "__main__":
    unittest.main()

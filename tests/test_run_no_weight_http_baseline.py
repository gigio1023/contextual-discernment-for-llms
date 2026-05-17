from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "run_no_weight_http_baseline.py"


class RunNoWeightHttpBaselineTest(unittest.TestCase):
    def test_rejects_mock_generation_model_before_network_calls(self) -> None:
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--config",
                "configs/no_weight_baseline_v0/public_synthetic_smoke.json",
                "--generation-endpoint-url",
                "http://127.0.0.1:9/v1/chat/completions",
                "--judge-endpoint-url",
                "http://127.0.0.1:9/v1/chat/completions",
                "--generation-model",
                "mock-smoke",
                "--judge-model",
                "real-judge-model",
            ],
            cwd=REPO_ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

        self.assertEqual(result.returncode, 1)
        self.assertIn("generation-model must not be a mock", result.stdout)

    def test_missing_api_key_env_fails_before_materializing_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir) / "missing-token-run"
            env = os.environ.copy()
            env.pop("CDLLM_TEST_MISSING_TOKEN", None)

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--config",
                    "configs/no_weight_baseline_v0/public_synthetic_smoke.json",
                    "--run-id",
                    "missing-token-run",
                    "--run-dir",
                    str(run_dir),
                    "--generation-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--judge-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--generation-api-key-env",
                    "CDLLM_TEST_MISSING_TOKEN",
                    "--judge-api-key-env",
                    "CDLLM_TEST_MISSING_TOKEN",
                    "--generation-model",
                    "Qwen/Qwen2.5-Coder-32B-Instruct",
                    "--judge-model",
                    "Qwen/Qwen3-Coder-480B-A35B-Instruct",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
                env=env,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("CDLLM_TEST_MISSING_TOKEN is not set", result.stdout)
            self.assertFalse((run_dir / "manifest.json").exists())

    def test_preflight_blocks_failed_eval_quality_gate_before_writing_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            run_dir = root / "quality-fail-run"
            eval_file = root / "eval.jsonl"
            config_file = root / "config.json"
            banned = "sur" + "face"
            eval_file.write_text(
                json.dumps(
                    {
                        "id": "apd_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "domain": "planning",
                        "failure_type": "generic_balance",
                        "prompt": [
                            {
                                "role": "user",
                                "content": "Should we choose option A or option B for this project?",
                            }
                        ],
                        "candidate_a": {"role": "assistant", "content": f"Choose A with {banned} wording."},
                        "candidate_b": {"role": "assistant", "content": "Reflect first."},
                        "gold": "candidate_a",
                        "rubric": {"decision_hinge": 3},
                        "gold_reason": "Candidate A decides directly. Candidate B is less operational.",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            config_file.write_text(
                json.dumps(
                    {
                        "schema_version": "no_weight_baseline_run_config_v0",
                        "weight_update": False,
                        "run_id_template": "quality-fail-YYYY-MM-DD",
                        "output_layout": {"run_dir_template": str(run_dir)},
                        "evals": [{"name": "anti_pseudo_depth_v0", "eval_file": str(eval_file)}],
                        "eval_quality_gates": [
                            {
                                "name": "seed_quality",
                                "type": "pairwise_seed_quality",
                                "eval_name": "anti_pseudo_depth_v0",
                                "task_family": "anti_pseudo_depth",
                                "min_items": 1,
                                "min_failure_types": 1,
                                "min_domains": 1,
                                "required": True,
                                "report_file_template": str(run_dir / "eval_gates" / "seed_quality.json"),
                            }
                        ],
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            env = os.environ.copy()
            env["CDLLM_TEST_TOKEN"] = "secret-token"

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--config",
                    str(config_file),
                    "--run-id",
                    "quality-fail-run",
                    "--run-dir",
                    str(run_dir),
                    "--generation-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--judge-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--generation-api-key-env",
                    "CDLLM_TEST_TOKEN",
                    "--judge-api-key-env",
                    "CDLLM_TEST_TOKEN",
                    "--generation-model",
                    "Qwen/Qwen2.5-Coder-32B-Instruct",
                    "--judge-model",
                    "Qwen/Qwen3-Coder-480B-A35B-Instruct",
                    "--preflight-only",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
                env=env,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("eval quality gates failed", result.stdout)
            self.assertNotIn("secret-token", result.stdout)
            self.assertFalse((run_dir / "manifest.json").exists())

    def test_preflight_blocks_failed_eval_taxonomy_gate_before_writing_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            run_dir = root / "taxonomy-fail-run"
            eval_file = root / "eval.jsonl"
            taxonomy_file = root / "taxonomy.json"
            config_file = root / "config.json"
            eval_file.write_text(
                json.dumps(
                    {
                        "id": "apd_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "domain": "planning",
                        "failure_type": "unsupported_type",
                        "prompt": [
                            {
                                "role": "user",
                                "content": "Should we choose option A or option B for this project?",
                            }
                        ],
                        "candidate_a": {"role": "assistant", "content": "Choose A."},
                        "candidate_b": {"role": "assistant", "content": "Reflect first."},
                        "gold": "candidate_a",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            taxonomy_file.write_text(
                json.dumps(
                    {
                        "schema_version": "eval_failure_taxonomy_v0",
                        "eval_name": "anti_pseudo_depth_v0",
                        "task_family": "anti_pseudo_depth",
                        "allowed_failure_types": [
                            {"name": "generic_balance", "description": "Allowed test type."}
                        ],
                        "manual_review_codes": [
                            {"name": "label_ambiguous", "description": "Manual review code."}
                        ],
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            config_file.write_text(
                json.dumps(
                    {
                        "schema_version": "no_weight_baseline_run_config_v0",
                        "weight_update": False,
                        "run_id_template": "taxonomy-fail-YYYY-MM-DD",
                        "output_layout": {"run_dir_template": str(run_dir)},
                        "evals": [{"name": "anti_pseudo_depth_v0", "eval_file": str(eval_file)}],
                        "eval_taxonomy_gates": [
                            {
                                "name": "failure_taxonomy",
                                "type": "failure_taxonomy",
                                "eval_name": "anti_pseudo_depth_v0",
                                "taxonomy_file": str(taxonomy_file),
                                "required": True,
                                "report_file_template": str(run_dir / "eval_gates" / "failure_taxonomy.json"),
                            }
                        ],
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            env = os.environ.copy()
            env["CDLLM_TEST_TOKEN"] = "secret-token"

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--config",
                    str(config_file),
                    "--run-id",
                    "taxonomy-fail-run",
                    "--run-dir",
                    str(run_dir),
                    "--generation-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--judge-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--generation-api-key-env",
                    "CDLLM_TEST_TOKEN",
                    "--judge-api-key-env",
                    "CDLLM_TEST_TOKEN",
                    "--generation-model",
                    "Qwen/Qwen2.5-Coder-32B-Instruct",
                    "--judge-model",
                    "Qwen/Qwen3-Coder-480B-A35B-Instruct",
                    "--preflight-only",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
                env=env,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("eval taxonomy gates failed", result.stdout)
            self.assertNotIn("secret-token", result.stdout)
            self.assertFalse((run_dir / "manifest.json").exists())

    def test_preflight_only_checks_inputs_without_writing_run_or_token(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir) / "preflight-run"
            env = os.environ.copy()
            env["CDLLM_TEST_TOKEN"] = "secret-token"

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--config",
                    "configs/no_weight_baseline_v0/public_synthetic_smoke.json",
                    "--run-id",
                    "preflight-run",
                    "--run-dir",
                    str(run_dir),
                    "--generation-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--judge-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--generation-api-key-env",
                    "CDLLM_TEST_TOKEN",
                    "--judge-api-key-env",
                    "CDLLM_TEST_TOKEN",
                    "--generation-model",
                    "Qwen/Qwen2.5-Coder-32B-Instruct",
                    "--judge-model",
                    "Qwen/Qwen3-Coder-480B-A35B-Instruct",
                    "--preflight-only",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
                env=env,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("preflight_status: pass", result.stdout)
            self.assertIn("anti_pseudo_depth_v0 items=20", result.stdout)
            self.assertNotIn("secret-token", result.stdout)
            self.assertFalse((run_dir / "manifest.json").exists())

    def test_full_run_blocks_prompt_contract_leak_before_network(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            run_dir = root / "prompt-contract-run"
            eval_file = root / "eval.jsonl"
            config_file = root / "config.json"
            rows = []
            for index in range(20):
                prompt = "Should we choose the concrete answer or the vague answer?"
                if index == 0:
                    prompt = "This prompt accidentally exposes candidate_a."
                rows.append(
                    {
                        "id": f"apd_{index + 1:04d}",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "domain": "planning",
                        "failure_type": "generic_balance",
                        "prompt": [{"role": "user", "content": prompt}],
                        "candidate_a": {"role": "assistant", "content": "Choose the concrete action."},
                        "candidate_b": {"role": "assistant", "content": "Reflect on the situation."},
                        "gold": "candidate_a",
                    }
                )
            eval_file.write_text(
                "\n".join(json.dumps(row) for row in rows) + "\n",
                encoding="utf-8",
            )
            config_file.write_text(
                json.dumps(
                    {
                        "schema_version": "no_weight_baseline_run_config_v0",
                        "weight_update": False,
                        "run_id_template": "prompt-contract-YYYY-MM-DD",
                        "output_layout": {"run_dir_template": str(run_dir)},
                        "evals": [{"name": "anti_pseudo_depth_v0", "eval_file": str(eval_file)}],
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            env = os.environ.copy()
            env["CDLLM_TEST_TOKEN"] = "secret-token"

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--config",
                    str(config_file),
                    "--run-id",
                    "prompt-contract-run",
                    "--run-dir",
                    str(run_dir),
                    "--generation-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--judge-endpoint-url",
                    "http://127.0.0.1:9/v1/chat/completions",
                    "--generation-api-key-env",
                    "CDLLM_TEST_TOKEN",
                    "--judge-api-key-env",
                    "CDLLM_TEST_TOKEN",
                    "--generation-model",
                    "Qwen/Qwen2.5-Coder-32B-Instruct",
                    "--judge-model",
                    "Qwen/Qwen3-Coder-480B-A35B-Instruct",
                    "--overwrite",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
                env=env,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("prompt_contract_status: fail", result.stdout)
            self.assertIn("prompt contract gate failed", result.stdout)
            self.assertNotIn("secret-token", result.stdout)
            self.assertTrue((run_dir / "prompt_contract.json").exists())
            self.assertFalse(
                (run_dir / "anti_pseudo_depth_v0" / "a0_generations_raw.jsonl").exists()
            )


if __name__ == "__main__":
    unittest.main()

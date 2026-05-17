from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "check_micro_study_evidence_package.py"
CONFIG = REPO_ROOT / "configs" / "no_weight_baseline_v0" / "anti_pseudo_depth_micro_study.json"
TAXONOMY = REPO_ROOT / "configs" / "eval_taxonomies" / "anti_pseudo_depth_v0.json"
READY_MODEL = "Qwen/Qwen2.5-Coder-7B-Instruct"
READY_TORCH_DTYPE = "float16"
REQUIRED_MANIFEST_ARTIFACTS = (
    "a0_generation_batch",
    "a2_generation_batch",
    "a3_judge_batch",
    "a3_judge_key",
)
REQUIRED_MANIFEST_OUTPUTS = (
    "a0_generations",
    "a2_generations",
    "a0_vs_reference_judge_batch",
    "a0_vs_reference_key",
    "a0_vs_reference_judge_predictions",
    "a0_vs_reference_converted",
    "a2_vs_reference_judge_batch",
    "a2_vs_reference_key",
    "a2_vs_reference_judge_predictions",
    "a2_vs_reference_converted",
    "a3_judge_predictions",
    "a3_candidate_predictions",
)


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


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


def ready_command_log_rows() -> list[dict]:
    return [
        {
            "cmd": ["uv", "run", "--no-sync", "python", "scripts/training/check_colab_runtime_report.py"],
            "returncode": 0,
        },
        {
            "cmd": [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/materialize_no_weight_from_config.py",
            ],
            "returncode": 0,
        },
        {
            "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/check_prompt_contract.py"],
            "returncode": 0,
        },
        {
            "cmd": [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/run_transformers_chat_batch.py",
                "--mode",
                "generation",
                "--batch-file",
                "anti_pseudo_depth_v0/a0_generation_batch.jsonl",
                "--model",
                READY_MODEL,
                "--torch-dtype",
                READY_TORCH_DTYPE,
                "--load-in-4bit",
            ],
            "returncode": 0,
        },
        {
            "cmd": [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/run_transformers_chat_batch.py",
                "--mode",
                "generation",
                "--batch-file",
                "anti_pseudo_depth_v0/a2_generation_batch.jsonl",
                "--model",
                READY_MODEL,
                "--torch-dtype",
                READY_TORCH_DTYPE,
                "--load-in-4bit",
            ],
            "returncode": 0,
        },
        {
            "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/validate_generation_outputs.py"],
            "returncode": 0,
        },
        {
            "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/prepare_generated_answer_judge_batch.py"],
            "returncode": 0,
        },
        {
            "cmd": [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/run_transformers_chat_batch.py",
                "--mode",
                "judge",
                "--batch-file",
                "anti_pseudo_depth_v0/a0_vs_reference_judge_batch.jsonl",
                "--model",
                READY_MODEL,
                "--torch-dtype",
                READY_TORCH_DTYPE,
                "--load-in-4bit",
            ],
            "returncode": 0,
        },
        {
            "cmd": [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/run_transformers_chat_batch.py",
                "--mode",
                "judge",
                "--batch-file",
                "anti_pseudo_depth_v0/a2_vs_reference_judge_batch.jsonl",
                "--model",
                READY_MODEL,
                "--torch-dtype",
                READY_TORCH_DTYPE,
                "--load-in-4bit",
            ],
            "returncode": 0,
        },
        {
            "cmd": [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/run_transformers_chat_batch.py",
                "--mode",
                "judge",
                "--batch-file",
                "anti_pseudo_depth_v0/a3_judge_batch.jsonl",
                "--model",
                READY_MODEL,
                "--torch-dtype",
                READY_TORCH_DTYPE,
                "--load-in-4bit",
            ],
            "returncode": 0,
        },
        {
            "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/prepare_pairwise_judge_batch.py"],
            "returncode": 0,
        },
        {
            "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/report_no_weight_baseline.py"],
            "returncode": 0,
        },
        {
            "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/write_micro_study_item_results.py"],
            "returncode": 0,
        },
        {
            "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/prepare_micro_study_review_queue.py"],
            "returncode": 0,
        },
        {
            "cmd": [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/micro_study_review_sheet.py",
                "write",
            ],
            "returncode": 0,
        },
        {
            "cmd": [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/micro_study_review_sheet.py",
                "apply",
                "--command-log",
                "experiments/no_weight_baseline_v0/ready-run/run-command-log.jsonl",
            ],
            "returncode": 0,
            "accepted_returncodes": [0, 1],
        },
        {
            "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/check_micro_study_record_readiness.py"],
            "returncode": 0,
            "accepted_returncodes": [0, 1],
        },
    ]


def ready_item_arms() -> dict:
    return {
        "A0": {
            "comparison": "generated_vs_reference",
            "winner": "generated",
            "generated_preferred": True,
            "needs_review": False,
            "generated_answer": "A0 generated answer.",
        },
        "A2": {
            "comparison": "generated_vs_reference",
            "winner": "reference",
            "generated_preferred": False,
            "needs_review": True,
            "generated_answer": "A2 generated answer.",
        },
        "A3": {
            "comparison": "fixed_candidate_selection",
            "predicted_candidate": "candidate_a",
            "correct": True,
            "needs_review": False,
            "selected_answer": "Selected candidate answer.",
        },
    }


def write_ready_manifest_eval_files(run_dir: Path) -> tuple[dict[str, str], dict[str, str]]:
    eval_dir = run_dir / "anti_pseudo_depth_v0"
    eval_dir.mkdir(parents=True, exist_ok=True)
    artifacts = {key: eval_dir / f"{key}.jsonl" for key in REQUIRED_MANIFEST_ARTIFACTS}
    outputs = {key: eval_dir / f"{key}.jsonl" for key in REQUIRED_MANIFEST_OUTPUTS}
    ids = [f"apd_{index:04d}" for index in range(1, 21)]
    write_jsonl(
        artifacts["a0_generation_batch"],
        [
            {
                "id": item_id,
                "arm": "a0",
                "messages": [
                    {
                        "role": "system",
                        "content": "Answer the user's decision question directly and concisely using only the available evidence.",
                    },
                    {"role": "user", "content": "What should the team do?"},
                ],
            }
            for item_id in ids
        ],
    )
    write_jsonl(
        artifacts["a2_generation_batch"],
        [
            {
                "id": item_id,
                "arm": "a2",
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Answer the user's decision question as a contextual discernment assistant. "
                            "Identify the decision hinge, avoid pseudo-depth, name missing information, "
                            "and recommend the next action or test."
                        ),
                    },
                    {"role": "user", "content": "What should the team do?"},
                ],
            }
            for item_id in ids
        ],
    )
    write_jsonl(
        artifacts["a3_judge_batch"],
        [
            {
                "id": item_id,
                "messages": [
                    {
                        "role": "system",
                        "content": "You are judging contextual discernment answers.",
                    },
                    {
                        "role": "user",
                        "content": (
                            "Answer 1:\nConcrete answer.\n\nAnswer 2:\nVague answer.\n\n"
                            "The winner must be answer_1 or answer_2."
                        ),
                    },
                ],
            }
            for item_id in ids
        ],
    )
    write_jsonl(
        artifacts["a3_judge_key"],
        [
            {
                "id": item_id,
                "option_map": {"answer_1": "candidate_a", "answer_2": "candidate_b"},
                "gold_answer": "answer_1",
                "gold_candidate": "candidate_a",
            }
            for item_id in ids
        ],
    )
    for path in outputs.values():
        path.write_text("{}\n", encoding="utf-8")
    return (
        {key: str(path) for key, path in sorted(artifacts.items())},
        {key: str(path) for key, path in sorted(outputs.items())},
    )


def write_ready_package(run_dir: Path) -> None:
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    artifacts, outputs = write_ready_manifest_eval_files(run_dir)
    report_path = run_dir / "report.json"
    manifest_path = run_dir / "manifest.json"
    eval_file = run_dir / "anti_pseudo_depth_v0" / "eval_seed.jsonl"
    write_jsonl(eval_file, [{"id": f"apd_{index:04d}"} for index in range(1, 21)])
    study_record_text = "\n".join(
        [
            "# No-Weight Micro-Study Run",
            "",
            "Run id: ready-run",
            "Item count: 20",
            "",
            "## Artifact Links",
            "",
            f"- Report: `{report_path}`",
            f"- Manifest: `{manifest_path}`",
            "",
        ]
    )
    write_json(
        manifest_path,
        {
            "schema_version": "no_weight_baseline_manifest_v0",
            "run_id": "ready-run",
            "model": {
                "name": "Qwen/Qwen2.5-Coder-7B-Instruct",
                "provider": "colab-transformers-cuda",
                "judge_name": "Qwen/Qwen2.5-Coder-7B-Instruct",
                "weight_update": False,
                "evidence_tier": "apd_micro_study",
            },
            "runtime": {
                "entrypoint": "test.ipynb",
                "requires_cuda": True,
                "torch_dtype": READY_TORCH_DTYPE,
                "load_in_4bit": True,
                "cuda_device": "Tesla T4",
                "runtime_report_file": str(run_dir / "runtime-report.json"),
                "runtime_check_file": str(run_dir / "runtime-check.json"),
                "cuda_smoke_report_file": str(run_dir / "cuda-smoke-report.json"),
            },
            "evals": [
                {
                    "name": "anti_pseudo_depth_v0",
                    "eval_file": str(eval_file),
                    "artifacts": artifacts,
                    "expected_outputs": outputs,
                }
            ],
            "micro_study": config["micro_study"],
            "promotion_rule": config["promotion_rule"],
            "run_config": {
                "config_file": "configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json",
                "schema_version": config["schema_version"],
                "purpose": config["purpose"],
            },
        },
    )
    write_json(
        report_path,
        {
            "schema_version": "no_weight_baseline_report_v0",
            "run_id": "ready-run",
            "model": {
                "name": "Qwen/Qwen2.5-Coder-7B-Instruct",
                "provider": "colab-transformers-cuda",
                "weight_update": False,
                "evidence_tier": "apd_micro_study",
            },
            "notes": "No-weight Colab CUDA inference run.",
            "evals": [
                {
                    "name": "anti_pseudo_depth_v0",
                    "items": 20,
                    "pairwise": {
                        "status": "complete",
                        "scored_items": 20,
                        "correct": 15,
                        "accuracy": 0.75,
                        "error_rate": 0.25,
                    },
                    "generated_comparisons": [
                        {
                            "arm": "a0",
                            "status": "complete",
                            "scored_items": 20,
                            "wins": {"generated": 8, "reference": 12},
                            "generated_win_rate": 0.4,
                            "reference_win_rate": 0.6,
                        },
                        {
                            "arm": "a2",
                            "status": "complete",
                            "scored_items": 20,
                            "wins": {"generated": 13, "reference": 7},
                            "generated_win_rate": 0.65,
                            "reference_win_rate": 0.35,
                        },
                    ],
                }
            ],
        },
    )
    write_json(
        run_dir / "prompt_contract.json",
        {"schema_version": "prompt_contract_report_v0", "status": "pass", "blockers": []},
    )
    write_jsonl(
        run_dir / "item-results.jsonl",
        [
            {
                "schema_version": "micro_study_item_result_v0",
                "item_id": f"apd_{index:04d}",
                "arms": ready_item_arms(),
            }
            for index in range(1, 21)
        ],
    )
    (run_dir / "item-results.md").write_text("# item results\n", encoding="utf-8")
    (run_dir / "review-sheet.md").write_text(
        "\n".join(
            [
                "# Micro-Study Review Sheet",
                "",
                "## ready-run:apd_0001:A0",
                "",
                "Review:",
                "Failure code: missing_decision_hinge",
                "Rationale: Reviewed.",
                "Next edit: Keep the hinge explicit.",
                "",
            ]
        ),
        encoding="utf-8",
    )
    write_jsonl(
        run_dir / "review-queue.jsonl",
        [
            {
                "schema_version": "micro_study_review_item_v0",
                "id": "ready-run:apd_0001:A0",
                "arm": "A0",
                "review": {
                    "failure_code": "missing_decision_hinge",
                    "rationale": "Reviewed.",
                    "next_edit": "Keep the hinge explicit.",
                },
            }
        ],
    )
    write_json(
        run_dir / "miss-analysis.json",
        {
            "schema_version": "micro_study_miss_analysis_v0",
            "status": "pass",
            "reviewed_misses": 1,
            "failure_code_counts": {"missing_decision_hinge": 1},
            "arm_counts": {"A0": 1},
            "taxonomy": str(TAXONOMY),
            "blockers": [],
        },
    )
    (run_dir / "miss-analysis.md").write_text("# miss analysis\n", encoding="utf-8")
    (run_dir / "study-record.md").write_text(study_record_text, encoding="utf-8")
    write_json(
        run_dir / "study-readiness.json",
        {
            "schema_version": "micro_study_record_readiness_v0",
            "status": "ready",
            "record_sha256": hashlib.sha256(study_record_text.encode("utf-8")).hexdigest(),
            "blockers": [],
            "decision_policy": {
                "config_file": str(CONFIG),
                "decision_category": "expand public-synthetic eval",
                "decision_branch": "expand public-synthetic eval",
                "allowed_outcomes": [
                    "revise eval items",
                    "revise no-weight scaffold",
                    "expand public-synthetic eval",
                    "stop this branch",
                ],
                "disallowed_outcomes": [
                    "train adapter from this study",
                    "train reranker from this study",
                    "update model weights",
                    "export private traces",
                ],
                "missing_disallowed_outcomes": [],
            },
        },
    )
    write_jsonl(run_dir / "run-command-log.jsonl", ready_command_log_rows())
    write_json(
        run_dir / "runtime-report.json",
        {
            "schema_version": "colab_runtime_report_v0",
            "torch": {
                "torch_installed": True,
                "cuda_available": True,
                "gpu_name": "Tesla T4",
                "gpu_total_memory_gb": 15.0,
            },
            "runtime": {},
            "packages": {"uv": "uv 0.8.0"},
            "cuda_smoke": {"status": "pass"},
        },
    )
    write_json(
        run_dir / "runtime-check.json",
        {
            "schema_version": "colab_runtime_check_report_v0",
            "input_schema_version": "colab_runtime_report_v0",
            "status": "smoke_capable",
            "runtime_summary": {
                "cuda_available": True,
                "gpu_name": "Tesla T4",
                "gpu_total_memory_gb": 15.0,
            },
            "blockers": [],
            "warnings": [],
            "recommendations": [],
        },
    )
    write_json(
        run_dir / "cuda-smoke-report.json",
        {
            "schema_version": "colab_t4_cuda_smoke_v0",
            "status": "pass",
            "gpu": {"name": "Tesla T4"},
        },
    )


class CheckMicroStudyEvidencePackageTest(unittest.TestCase):
    def test_ready_package_passes_strict_check(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            output_file = run_dir / "evidence-package.json"
            write_ready_package(run_dir)

            result = run_script(
                "--run-dir",
                str(run_dir),
                "--require-real-model",
                "--require-command-log",
                "--require-gpu-runtime",
                "--config",
                str(CONFIG),
                "--taxonomy",
                str(TAXONOMY),
                "--output-file",
                str(output_file),
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(output_file.read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], "micro_study_evidence_package_report_v0")
            self.assertEqual(report["status"], "ready")
            self.assertTrue(report["config_checked"])
            command_log = run_dir / "run-command-log.jsonl"
            self.assertEqual(report["command_log_summary"]["path"], str(command_log))
            self.assertEqual(report["command_log_summary"]["rows"], len(ready_command_log_rows()))
            self.assertEqual(report["command_log_summary"]["sha256"], hashlib.sha256(command_log.read_bytes()).hexdigest())
            artifact_hashes = report["artifact_hashes"]
            self.assertEqual(artifact_hashes["manifest"]["sha256"], hashlib.sha256((run_dir / "manifest.json").read_bytes()).hexdigest())
            self.assertEqual(artifact_hashes["report"]["sha256"], hashlib.sha256((run_dir / "report.json").read_bytes()).hexdigest())
            self.assertEqual(artifact_hashes["command_log"]["sha256"], hashlib.sha256(command_log.read_bytes()).hexdigest())
            self.assertEqual(artifact_hashes["config"]["sha256"], hashlib.sha256(CONFIG.read_bytes()).hexdigest())
            self.assertEqual(artifact_hashes["taxonomy"]["sha256"], hashlib.sha256(TAXONOMY.read_bytes()).hexdigest())
            self.assertEqual(artifact_hashes["review_queue"]["bytes"], (run_dir / "review-queue.jsonl").stat().st_size)
            self.assertIn("manifest_eval:anti_pseudo_depth_v0:eval_file", artifact_hashes)
            self.assertIn("manifest_eval:anti_pseudo_depth_v0:expected_outputs:a2_generations", artifact_hashes)
            self.assertEqual(
                report["comparison_summary"],
                {
                    "arms": {
                        "A0": {
                            "comparison": "generated_vs_reference",
                            "generated_win_rate": 0.4,
                            "generated_wins": 8,
                            "reference_win_rate": 0.6,
                            "reference_wins": 12,
                            "scored_items": 20,
                            "status": "complete",
                        },
                        "A2": {
                            "comparison": "generated_vs_reference",
                            "generated_win_rate": 0.65,
                            "generated_wins": 13,
                            "reference_win_rate": 0.35,
                            "reference_wins": 7,
                            "scored_items": 20,
                            "status": "complete",
                        },
                        "A3": {
                            "accuracy": 0.75,
                            "comparison": "fixed_candidate_selection",
                            "correct": 15,
                            "error_rate": 0.25,
                            "scored_items": 20,
                            "status": "complete",
                        },
                    },
                    "eval_name": "anti_pseudo_depth_v0",
                    "items": 20,
                },
            )
            self.assertEqual(
                report["decision_summary"],
                {
                    "arm_counts": {"A0": 1},
                    "decision_branch": "expand public-synthetic eval",
                    "decision_category": "expand public-synthetic eval",
                    "failure_code_counts": {"missing_decision_hinge": 1},
                    "reviewed_misses": 1,
                },
            )
            self.assertEqual(report["blockers"], [])
            self.assertTrue(report["taxonomy_checked"])

    def test_missing_final_artifacts_and_mock_model_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            (run_dir / "miss-analysis.json").unlink()
            write_json(
                run_dir / "manifest.json",
                {
                    "schema_version": "no_weight_baseline_manifest_v0",
                    "model": {"name": "mock-smoke", "provider": "mock", "weight_update": False},
                },
            )

            result = run_script("--run-dir", str(run_dir), "--require-real-model")

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_required_artifact", result.stdout)
            self.assertIn("mock_model_not_evidence", result.stdout)

    def test_cli_summarizes_repeated_blockers_without_dropping_json_detail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            output_file = run_dir / "evidence-package.json"
            write_ready_package(run_dir)
            write_jsonl(
                run_dir / "review-queue.jsonl",
                [
                    {
                        "schema_version": "micro_study_review_item_v0",
                        "id": "ready-run:apd_0001:A0",
                        "arm": "A0",
                        "review": {
                            "failure_code": "TODO",
                            "rationale": "TODO",
                            "next_edit": "TODO",
                        },
                    },
                    {
                        "schema_version": "micro_study_review_item_v0",
                        "id": "ready-run:apd_0002:A2",
                        "arm": "A2",
                        "review": {
                            "failure_code": "TODO",
                            "rationale": "TODO",
                            "next_edit": "TODO",
                        },
                    },
                ],
            )

            result = run_script("--run-dir", str(run_dir), "--output-file", str(output_file))

            self.assertEqual(result.returncode, 1)
            self.assertIn(
                "blocker: review_queue_incomplete_review: "
                "Review queue failure code is incomplete. (x2)",
                result.stdout,
            )
            report = json.loads(output_file.read_text(encoding="utf-8"))
            repeated = [
                blocker
                for blocker in report["blockers"]
                if blocker["code"] == "review_queue_incomplete_review"
                and blocker["message"] == "Review queue failure code is incomplete."
            ]
            self.assertEqual(len(repeated), 2)

    def test_wiring_fallback_model_is_not_decision_quality_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            for filename in ("manifest.json", "report.json"):
                path = run_dir / filename
                artifact = json.loads(path.read_text(encoding="utf-8"))
                artifact["model"]["name"] = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
                artifact["model"]["judge_name"] = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
                artifact["model"]["evidence_tier"] = "wiring_fallback"
                write_json(path, artifact)

            result = run_script("--run-dir", str(run_dir), "--require-real-model")

            self.assertEqual(result.returncode, 1)
            self.assertIn("wiring_fallback_model_not_decision_quality", result.stdout)

    def test_gpu_runtime_is_required_when_flagged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            (run_dir / "runtime-report.json").unlink()

            result = run_script("--run-dir", str(run_dir), "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_runtime_report", result.stdout)

    def test_runtime_check_must_be_gpu_capable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            write_json(
                run_dir / "runtime-check.json",
                {
                    "schema_version": "colab_runtime_check_report_v0",
                    "status": "diagnostics_only",
                    "blockers": [{"code": "cuda_missing", "message": "No CUDA GPU is available."}],
                },
            )

            result = run_script("--run-dir", str(run_dir), "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("runtime_check_not_gpu_capable", result.stdout)
            self.assertIn("runtime_check_has_blockers", result.stdout)

    def test_command_log_rejects_unaccepted_returncode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            write_jsonl(
                run_dir / "run-command-log.jsonl",
                [
                    {
                        "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/example.py"],
                        "returncode": 2,
                        "accepted_returncodes": [0],
                    }
                ],
            )

            result = run_script("--run-dir", str(run_dir), "--require-command-log")

            self.assertEqual(result.returncode, 1)
            self.assertIn("command_log_failed_command", result.stdout)

    def test_gpu_runtime_requires_transformers_cuda_commands(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            write_jsonl(
                run_dir / "run-command-log.jsonl",
                [
                    {
                        "cmd": ["uv", "run", "--no-sync", "python", "scripts/evals/materialize_no_weight_from_config.py"],
                        "returncode": 0,
                    }
                ],
            )

            result = run_script("--run-dir", str(run_dir), "--require-command-log", "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_transformers_generation_commands", result.stdout)
            self.assertIn("missing_transformers_judge_commands", result.stdout)

    def test_gpu_runtime_requires_review_sheet_apply_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            rows = [
                row
                for row in ready_command_log_rows()
                if not (
                    any("micro_study_review_sheet.py" in str(part) for part in row.get("cmd", []))
                    and "apply" in row.get("cmd", [])
                )
            ]
            write_jsonl(run_dir / "run-command-log.jsonl", rows)

            result = run_script("--run-dir", str(run_dir), "--require-command-log", "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_review_sheet_apply_command", result.stdout)

    def test_gpu_runtime_requires_successful_review_sheet_apply_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            rows = ready_command_log_rows()
            for row in rows:
                if any("micro_study_review_sheet.py" in str(part) for part in row.get("cmd", [])) and "apply" in row.get("cmd", []):
                    row["returncode"] = 1
                    row["accepted_returncodes"] = [0, 1]
            write_jsonl(run_dir / "run-command-log.jsonl", rows)

            result = run_script("--run-dir", str(run_dir), "--require-command-log", "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_successful_review_sheet_apply_command", result.stdout)

    def test_transformers_command_model_must_match_manifest_model(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            rows = ready_command_log_rows()
            for row in rows:
                cmd = row.get("cmd")
                if isinstance(cmd, list) and any("run_transformers_chat_batch.py" in str(part) for part in cmd):
                    cmd[cmd.index("--model") + 1] = "Qwen/Qwen2.5-Coder-1.5B-Instruct"
                    break
            write_jsonl(run_dir / "run-command-log.jsonl", rows)

            result = run_script("--run-dir", str(run_dir), "--require-command-log", "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("transformers_command_model_mismatch", result.stdout)

    def test_transformers_command_runtime_options_must_match_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            rows = ready_command_log_rows()
            for row in rows:
                cmd = row.get("cmd")
                if isinstance(cmd, list) and any("run_transformers_chat_batch.py" in str(part) for part in cmd):
                    cmd[cmd.index("--torch-dtype") + 1] = "bfloat16"
                    cmd.remove("--load-in-4bit")
                    break
            write_jsonl(run_dir / "run-command-log.jsonl", rows)

            result = run_script("--run-dir", str(run_dir), "--require-command-log", "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("transformers_command_dtype_mismatch", result.stdout)
            self.assertIn("transformers_command_4bit_mismatch", result.stdout)

    def test_transformers_commands_must_reference_current_manifest_batches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            rows = ready_command_log_rows()
            for row in rows:
                cmd = row.get("cmd")
                if isinstance(cmd, list) and any("run_transformers_chat_batch.py" in str(part) for part in cmd):
                    cmd[cmd.index("--batch-file") + 1] = "anti_pseudo_depth_v0/stale_batch.jsonl"
                    break
            write_jsonl(run_dir / "run-command-log.jsonl", rows)

            result = run_script("--run-dir", str(run_dir), "--require-command-log", "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_transformers_batch_file_command", result.stdout)

    def test_strict_gpu_package_requires_manifest_runtime_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
            manifest.pop("runtime")
            write_json(run_dir / "manifest.json", manifest)

            result = run_script("--run-dir", str(run_dir), "--require-command-log", "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_manifest_runtime_metadata", result.stdout)

    def test_manifest_runtime_files_must_point_to_this_run_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
            manifest["runtime"]["runtime_report_file"] = "experiments/no_weight_baseline_v0/stale/runtime-report.json"
            write_json(run_dir / "manifest.json", manifest)

            result = run_script("--run-dir", str(run_dir), "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("stale_manifest_runtime_file_reference", result.stdout)

    def test_manifest_runtime_metadata_must_describe_cuda_transformers_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
            manifest["runtime"]["entrypoint"] = "other.ipynb"
            manifest["runtime"]["requires_cuda"] = False
            manifest["runtime"]["torch_dtype"] = "int8"
            manifest["runtime"]["load_in_4bit"] = "yes"
            manifest["runtime"]["cuda_device"] = ""
            write_json(run_dir / "manifest.json", manifest)

            result = run_script("--run-dir", str(run_dir), "--require-gpu-runtime")

            self.assertEqual(result.returncode, 1)
            self.assertIn("invalid_manifest_runtime_entrypoint", result.stdout)
            self.assertIn("manifest_runtime_not_cuda_required", result.stdout)
            self.assertIn("invalid_manifest_runtime_torch_dtype", result.stdout)
            self.assertIn("invalid_manifest_runtime_4bit_flag", result.stdout)
            self.assertIn("missing_manifest_runtime_cuda_device", result.stdout)

    def test_ollama_model_metadata_is_not_accepted_as_llm_operation_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
            manifest["model"]["provider"] = "ollama"
            write_json(run_dir / "manifest.json", manifest)

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("disallowed_llm_operation_backend", result.stdout)

    def test_command_log_rejects_ollama_llm_operation_command(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            rows = ready_command_log_rows()
            rows.append({"cmd": ["ollama", "run", "qwen2.5-coder"], "returncode": 0})
            write_jsonl(run_dir / "run-command-log.jsonl", rows)

            result = run_script("--run-dir", str(run_dir), "--require-command-log")

            self.assertEqual(result.returncode, 1)
            self.assertIn("disallowed_llm_operation_backend", result.stdout)

    def test_item_results_must_include_per_arm_details(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            write_jsonl(
                run_dir / "item-results.jsonl",
                [
                    {
                        "schema_version": "micro_study_item_result_v0",
                        "item_id": f"apd_{index:04d}",
                        "arms": {"A0": {}, "A2": ready_item_arms()["A2"], "A3": ready_item_arms()["A3"]},
                    }
                    for index in range(1, 21)
                ],
            )

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("invalid_item_result_arm", result.stdout)
            self.assertIn("missing_item_result_answer", result.stdout)

    def test_item_results_must_match_manifest_eval_seed_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            rows = [
                {
                    "schema_version": "micro_study_item_result_v0",
                    "item_id": f"apd_{index:04d}",
                    "arms": ready_item_arms(),
                }
                for index in range(1, 20)
            ]
            rows.append(
                {
                    "schema_version": "micro_study_item_result_v0",
                    "item_id": "stale_item",
                    "arms": ready_item_arms(),
                }
            )
            write_jsonl(run_dir / "item-results.jsonl", rows)

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("item_results_eval_seed_mismatch", result.stdout)

    def test_miss_analysis_must_match_review_queue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            write_json(
                run_dir / "miss-analysis.json",
                {
                    "schema_version": "micro_study_miss_analysis_v0",
                    "status": "pass",
                    "reviewed_misses": 2,
                    "failure_code_counts": {"length_shortcut": 2},
                    "arm_counts": {"A2": 2},
                    "blockers": [],
                },
            )

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("stale_miss_analysis", result.stdout)

    def test_report_comparison_metrics_are_required(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            report = json.loads((run_dir / "report.json").read_text(encoding="utf-8"))
            report["evals"][0]["pairwise"].pop("accuracy")
            write_json(run_dir / "report.json", report)

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_comparison_metric", result.stdout)

    def test_miss_analysis_taxonomy_must_match_supplied_taxonomy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            wrong_taxonomy = run_dir / "wrong-taxonomy.json"
            write_ready_package(run_dir)
            wrong_taxonomy.write_text(TAXONOMY.read_text(encoding="utf-8"), encoding="utf-8")
            miss_analysis = json.loads((run_dir / "miss-analysis.json").read_text(encoding="utf-8"))
            miss_analysis["taxonomy"] = str(wrong_taxonomy)
            write_json(run_dir / "miss-analysis.json", miss_analysis)

            result = run_script("--run-dir", str(run_dir), "--taxonomy", str(TAXONOMY))

            self.assertEqual(result.returncode, 1)
            self.assertIn("miss_analysis_taxonomy_mismatch", result.stdout)

    def test_review_sheet_must_match_review_queue(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            (run_dir / "review-sheet.md").write_text(
                "\n".join(
                    [
                        "# Micro-Study Review Sheet",
                        "",
                        "## ready-run:apd_0001:A0",
                        "",
                        "Review:",
                        "Failure code: TODO",
                        "Rationale: Reviewed.",
                        "Next edit: This no longer matches the queue.",
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("review_sheet_incomplete_review", result.stdout)
            self.assertIn("stale_review_sheet", result.stdout)

    def test_manifest_config_must_match_supplied_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
            manifest["micro_study"] = dict(manifest["micro_study"])
            manifest["micro_study"]["item_count"] = 21
            write_json(run_dir / "manifest.json", manifest)

            result = run_script("--run-dir", str(run_dir), "--config", str(CONFIG))

            self.assertEqual(result.returncode, 1)
            self.assertIn("micro_study_config_mismatch", result.stdout)

    def test_manifest_config_file_must_match_supplied_config_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
            manifest["run_config"]["config_file"] = "configs/no_weight_baseline_v0/wrong.json"
            write_json(run_dir / "manifest.json", manifest)

            result = run_script("--run-dir", str(run_dir), "--config", str(CONFIG))

            self.assertEqual(result.returncode, 1)
            self.assertIn("run_config_file_mismatch", result.stdout)

    def test_study_readiness_requires_completed_decision_policy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            readiness = json.loads((run_dir / "study-readiness.json").read_text(encoding="utf-8"))
            readiness["decision_policy"]["decision_category"] = "TODO"
            readiness["decision_policy"]["decision_branch"] = "TODO"
            readiness["decision_policy"]["missing_disallowed_outcomes"] = ["train reranker from this study"]
            write_json(run_dir / "study-readiness.json", readiness)

            result = run_script("--run-dir", str(run_dir), "--config", str(CONFIG))

            self.assertEqual(result.returncode, 1)
            self.assertIn("incomplete_decision_policy", result.stdout)
            self.assertIn("study_readiness_missing_disallowed_outcomes", result.stdout)

    def test_study_readiness_requires_next_branch_decision(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            readiness = json.loads((run_dir / "study-readiness.json").read_text(encoding="utf-8"))
            readiness["decision_policy"]["decision_branch"] = "revise no-weight scaffold"
            write_json(run_dir / "study-readiness.json", readiness)

            result = run_script("--run-dir", str(run_dir), "--config", str(CONFIG))

            self.assertEqual(result.returncode, 1)
            self.assertIn("decision_branch_mismatch", result.stdout)

    def test_study_readiness_config_file_must_match_supplied_config_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            readiness = json.loads((run_dir / "study-readiness.json").read_text(encoding="utf-8"))
            readiness["decision_policy"]["config_file"] = "configs/no_weight_baseline_v0/wrong.json"
            write_json(run_dir / "study-readiness.json", readiness)

            result = run_script("--run-dir", str(run_dir), "--config", str(CONFIG))

            self.assertEqual(result.returncode, 1)
            self.assertIn("study_readiness_config_file_mismatch", result.stdout)

    def test_study_readiness_must_match_current_study_record_hash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            (run_dir / "study-record.md").write_text(
                "# No-Weight Micro-Study Run\n\n## Changed After Readiness\n",
                encoding="utf-8",
            )

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("stale_study_readiness", result.stdout)

    def test_study_readiness_requires_study_record_hash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            readiness = json.loads((run_dir / "study-readiness.json").read_text(encoding="utf-8"))
            readiness.pop("record_sha256")
            write_json(run_dir / "study-readiness.json", readiness)

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_study_record_hash", result.stdout)

    def test_study_record_must_match_current_report_and_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            stale_record = (run_dir / "study-record.md").read_text(encoding="utf-8")
            stale_record = stale_record.replace("Run id: ready-run", "Run id: stale-run")
            stale_record = stale_record.replace(
                f"- Report: `{run_dir / 'report.json'}`",
                "- Report: `experiments/no_weight_baseline_v0/stale-run/report.json`",
            )
            (run_dir / "study-record.md").write_text(stale_record, encoding="utf-8")
            readiness = json.loads((run_dir / "study-readiness.json").read_text(encoding="utf-8"))
            readiness["record_sha256"] = hashlib.sha256(stale_record.encode("utf-8")).hexdigest()
            write_json(run_dir / "study-readiness.json", readiness)

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("stale_study_record_run_id", result.stdout)
            self.assertIn("stale_study_record_report_link", result.stdout)

    def test_manifest_referenced_apd_artifact_files_must_exist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            output_file = run_dir / "evidence-package.json"
            write_ready_package(run_dir)
            missing_file = run_dir / "anti_pseudo_depth_v0" / "a2_generations.jsonl"
            missing_file.unlink()

            result = run_script("--run-dir", str(run_dir), "--output-file", str(output_file))

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_manifest_artifact_file", result.stdout)
            report = json.loads(output_file.read_text(encoding="utf-8"))
            self.assertIn(
                {
                    "artifact": "a2_generations",
                    "code": "missing_manifest_artifact_file",
                    "eval_name": "anti_pseudo_depth_v0",
                    "group": "expected_outputs",
                    "message": "A manifest-referenced APD artifact file is missing.",
                    "path": str(missing_file),
                    "checked_paths": [str(missing_file)],
                },
                report["blockers"],
            )

    def test_apd_arm_prompt_contract_must_preserve_a2_scaffold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            batch_file = run_dir / "anti_pseudo_depth_v0" / "a2_generation_batch.jsonl"
            rows = [
                json.loads(line)
                for line in batch_file.read_text(encoding="utf-8").splitlines()
                if line
            ]
            rows[0]["messages"][0]["content"] = "Answer directly."
            write_jsonl(batch_file, rows)

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("arm_prompt_contract_missing_marker", result.stdout)

    def test_current_prompt_batches_must_not_expose_hidden_schema_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            run_dir = Path(tmp_dir)
            write_ready_package(run_dir)
            batch_file = run_dir / "anti_pseudo_depth_v0" / "a0_generation_batch.jsonl"
            rows = [
                json.loads(line)
                for line in batch_file.read_text(encoding="utf-8").splitlines()
                if line
            ]
            rows[0]["messages"][1]["content"] = "The hidden label is candidate_a."
            write_jsonl(batch_file, rows)

            result = run_script("--run-dir", str(run_dir))

            self.assertEqual(result.returncode, 1)
            self.assertIn("prompt_contract_hidden_schema_token", result.stdout)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "materialize_no_weight_from_config.py"
REPORT_SCRIPT = REPO_ROOT / "scripts" / "evals" / "report_no_weight_baseline.py"


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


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


class MaterializeNoWeightFromConfigTest(unittest.TestCase):
    def test_materializes_run_and_required_lexical_gate_from_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            train_file = root / "train.jsonl"
            config_file = root / "config.json"
            taxonomy_file = root / "taxonomy.json"
            run_dir = root / "run"
            report_file = run_dir / "report.json"

            write_jsonl(
                eval_file,
                [
                    {
                        "id": "smoke_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "domain": "planning",
                        "failure_type": "generic_balance",
                        "prompt": [
                            {"role": "system", "content": "Judge which answer better improves the decision."},
                            {"role": "user", "content": "Should we choose option A or option B for this project?"},
                        ],
                        "candidate_a": {"role": "assistant", "content": "Choose A."},
                        "candidate_b": {"role": "assistant", "content": "Reflect first."},
                        "gold": "candidate_a",
                        "rubric": {"decision_hinge": 3},
                        "gold_reason": "Candidate A decides directly. Candidate B is less operational.",
                    },
                    {
                        "id": "smoke_0002",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "domain": "planning",
                        "failure_type": "generic_balance",
                        "prompt": [
                            {"role": "system", "content": "Judge which answer better improves the decision."},
                            {"role": "user", "content": "Should we choose option C or option D for this project?"},
                        ],
                        "candidate_a": {"role": "assistant", "content": "Reflect first."},
                        "candidate_b": {"role": "assistant", "content": "Choose D."},
                        "gold": "candidate_b",
                        "rubric": {"decision_hinge": 3},
                        "gold_reason": "Candidate B decides directly. Candidate A is less operational.",
                    }
                ],
            )
            write_jsonl(
                train_file,
                [
                    {
                        "id": "sft_clean_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "split": "train_sample",
                        "prompt": [{"role": "user", "content": "A separate synthetic prompt."}],
                        "completion": [{"role": "assistant", "content": "A separate answer."}],
                        "rubric_tags": ["anti_pseudo_depth"],
                        "source_notes": "Synthetic test row.",
                    }
                ],
            )
            write_json(
                taxonomy_file,
                {
                    "schema_version": "eval_failure_taxonomy_v0",
                    "eval_name": "smoke_eval",
                    "task_family": "anti_pseudo_depth",
                    "allowed_failure_types": [
                        {
                            "name": "generic_balance",
                            "description": "Lists considerations without weighting them.",
                        }
                    ],
                    "manual_review_codes": [
                        {
                            "name": "label_ambiguous",
                            "description": "The gold answer is not clearly better after review.",
                        }
                    ],
                },
            )
            write_json(
                config_file,
                {
                    "schema_version": "no_weight_baseline_run_config_v0",
                    "weight_update": False,
                    "run_id_template": "config-smoke-YYYY-MM-DD",
                    "default_local_backends": {
                        "generation": {"model": "mock-smoke"},
                        "judge": {"model": "mock-judge"},
                    },
                    "output_layout": {"run_dir_template": str(run_dir)},
                    "micro_study": {
                        "hypothesis": "H1",
                        "disallowed_outcomes": ["update model weights"],
                    },
                    "promotion_rule": "This smoke run cannot justify training.",
                    "evals": [{"name": "smoke_eval", "eval_file": str(eval_file)}],
                    "eval_quality_gates": [
                        {
                            "name": "seed_quality",
                            "type": "pairwise_seed_quality",
                            "eval_name": "smoke_eval",
                            "task_family": "anti_pseudo_depth",
                            "min_items": 1,
                            "min_failure_types": 1,
                            "min_domains": 1,
                            "required": True,
                            "report_file_template": str(run_dir / "eval_gates" / "seed_quality.json"),
                        }
                    ],
                    "eval_taxonomy_gates": [
                        {
                            "name": "failure_taxonomy",
                            "type": "failure_taxonomy",
                            "eval_name": "smoke_eval",
                            "taxonomy_file": str(taxonomy_file),
                            "required": True,
                            "report_file_template": str(run_dir / "eval_gates" / "failure_taxonomy.json"),
                        }
                    ],
                    "data_gate_inputs": {
                        "train_files": [str(train_file)],
                        "eval_files": [str(eval_file)],
                    },
                    "data_gates": [
                        {
                            "name": "lexical_gate",
                            "type": "lexical_decontamination",
                            "required": True,
                            "report_file_template": str(run_dir / "data_gates" / "lexical.json"),
                        }
                    ],
                },
            )

            result = run_script(
                "--config",
                str(config_file),
                "--created-at",
                "2026-05-15",
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["run_id"], "config-smoke-2026-05-15")
            self.assertEqual(manifest["data_gates"][0]["name"], "lexical_gate")
            self.assertEqual(manifest["eval_quality_gates"][0]["name"], "seed_quality")
            self.assertEqual(manifest["eval_quality_gates"][0]["status"], "pass")
            self.assertEqual(manifest["eval_taxonomy_gates"][0]["name"], "failure_taxonomy")
            self.assertEqual(manifest["eval_taxonomy_gates"][0]["status"], "pass")
            self.assertEqual(manifest["micro_study"]["hypothesis"], "H1")
            self.assertEqual(manifest["promotion_rule"], "This smoke run cannot justify training.")
            self.assertTrue((run_dir / "data_gates" / "lexical.json").exists())
            self.assertTrue((run_dir / "eval_gates" / "seed_quality.json").exists())
            self.assertTrue((run_dir / "eval_gates" / "failure_taxonomy.json").exists())

            report = run_report("--manifest", str(run_dir / "manifest.json"), "--output-file", str(report_file))

            self.assertEqual(report.returncode, 0, report.stdout + report.stderr)
            output = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(output["data_gates"][0]["status"], "pass")
            self.assertEqual(output["eval_quality_gates"][0]["status"], "pass")
            self.assertEqual(output["eval_taxonomy_gates"][0]["status"], "pass")
            self.assertEqual(output["micro_study"]["hypothesis"], "H1")
            self.assertEqual(output["promotion_rule"], "This smoke run cannot justify training.")

    def test_explicit_run_dir_keeps_relative_gate_reports_inside_run_dir(self) -> None:
        run_id = "explicit-gate-run-test"
        leaked_report = REPO_ROOT / "experiments" / "no_weight_baseline_v0" / run_id / "data_gates" / "lexical.json"
        if leaked_report.exists():
            leaked_report.unlink()

        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            train_file = root / "train.jsonl"
            config_file = root / "config.json"
            explicit_run_dir = root / "explicit-run"

            write_jsonl(
                eval_file,
                [
                    {
                        "id": "smoke_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "domain": "planning",
                        "failure_type": "generic_balance",
                        "prompt": [{"role": "user", "content": "Should we choose A or B?"}],
                        "candidate_a": {"role": "assistant", "content": "Choose A."},
                        "candidate_b": {"role": "assistant", "content": "Reflect first."},
                        "gold": "candidate_a",
                    }
                ],
            )
            write_jsonl(
                train_file,
                [
                    {
                        "id": "sft_clean_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "split": "train_sample",
                        "prompt": [{"role": "user", "content": "A separate synthetic prompt."}],
                        "completion": [{"role": "assistant", "content": "A separate answer."}],
                        "rubric_tags": ["anti_pseudo_depth"],
                        "source_notes": "Synthetic test row.",
                    }
                ],
            )
            write_json(
                config_file,
                {
                    "schema_version": "no_weight_baseline_run_config_v0",
                    "weight_update": False,
                    "run_id_template": "unused-YYYY-MM-DD",
                    "output_layout": {"run_dir_template": "unused"},
                    "evals": [{"name": "smoke_eval", "eval_file": str(eval_file)}],
                    "data_gate_inputs": {
                        "train_files": [str(train_file)],
                        "eval_files": [str(eval_file)],
                    },
                    "data_gates": [
                        {
                            "name": "lexical_gate",
                            "type": "lexical_decontamination",
                            "required": True,
                            "report_file_template": "experiments/no_weight_baseline_v0/{run_id}/data_gates/lexical.json",
                        }
                    ],
                },
            )

            result = run_script(
                "--config",
                str(config_file),
                "--created-at",
                "2026-05-15",
                "--run-id",
                run_id,
                "--run-dir",
                str(explicit_run_dir),
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertTrue((explicit_run_dir / "data_gates" / "lexical.json").exists())
            self.assertFalse(leaked_report.exists())

    def test_failed_required_eval_quality_gate_does_not_write_manifest_or_batches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            config_file = root / "config.json"
            run_dir = root / "run"
            banned = "sur" + "face"

            write_jsonl(
                eval_file,
                [
                    {
                        "id": "smoke_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "domain": "planning",
                        "failure_type": "generic_balance",
                        "prompt": [
                            {"role": "system", "content": "Judge which answer better improves the decision."},
                            {"role": "user", "content": "Should we choose option A or option B for this project?"},
                        ],
                        "candidate_a": {"role": "assistant", "content": f"Choose A with {banned} wording."},
                        "candidate_b": {"role": "assistant", "content": "Reflect first."},
                        "gold": "candidate_a",
                        "rubric": {"decision_hinge": 3},
                        "gold_reason": "Candidate A decides directly. Candidate B is less operational.",
                    }
                ],
            )
            write_json(
                config_file,
                {
                    "schema_version": "no_weight_baseline_run_config_v0",
                    "weight_update": False,
                    "run_id_template": "quality-fail-YYYY-MM-DD",
                    "output_layout": {"run_dir_template": str(run_dir)},
                    "evals": [{"name": "smoke_eval", "eval_file": str(eval_file)}],
                    "eval_quality_gates": [
                        {
                            "name": "seed_quality",
                            "type": "pairwise_seed_quality",
                            "eval_name": "smoke_eval",
                            "task_family": "anti_pseudo_depth",
                            "min_items": 1,
                            "min_failure_types": 1,
                            "min_domains": 1,
                            "required": True,
                            "report_file_template": str(run_dir / "eval_gates" / "seed_quality.json"),
                        }
                    ],
                    "data_gate_inputs": {"train_files": [], "eval_files": []},
                    "data_gates": [],
                },
            )

            result = run_script("--config", str(config_file), "--created-at", "2026-05-15")

            self.assertEqual(result.returncode, 1)
            self.assertIn("eval quality gates failed", result.stdout)
            self.assertFalse((run_dir / "manifest.json").exists())
            self.assertFalse((run_dir / "smoke_eval" / "a0_generation_batch.jsonl").exists())
            self.assertTrue((run_dir / "eval_gates" / "seed_quality.json").exists())

    def test_failed_required_eval_taxonomy_gate_does_not_write_manifest_or_batches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            taxonomy_file = root / "taxonomy.json"
            config_file = root / "config.json"
            run_dir = root / "run"

            write_jsonl(
                eval_file,
                [
                    {
                        "id": "smoke_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "domain": "planning",
                        "failure_type": "unsupported_type",
                        "prompt": [{"role": "user", "content": "Should we choose option A or option B?"}],
                        "candidate_a": {"role": "assistant", "content": "Choose A."},
                        "candidate_b": {"role": "assistant", "content": "Reflect first."},
                        "gold": "candidate_a",
                    }
                ],
            )
            write_json(
                taxonomy_file,
                {
                    "schema_version": "eval_failure_taxonomy_v0",
                    "eval_name": "smoke_eval",
                    "task_family": "anti_pseudo_depth",
                    "allowed_failure_types": [
                        {"name": "generic_balance", "description": "Allowed test type."}
                    ],
                    "manual_review_codes": [
                        {"name": "label_ambiguous", "description": "Manual review code."}
                    ],
                },
            )
            write_json(
                config_file,
                {
                    "schema_version": "no_weight_baseline_run_config_v0",
                    "weight_update": False,
                    "run_id_template": "taxonomy-fail-YYYY-MM-DD",
                    "output_layout": {"run_dir_template": str(run_dir)},
                    "evals": [{"name": "smoke_eval", "eval_file": str(eval_file)}],
                    "eval_taxonomy_gates": [
                        {
                            "name": "failure_taxonomy",
                            "type": "failure_taxonomy",
                            "eval_name": "smoke_eval",
                            "taxonomy_file": str(taxonomy_file),
                            "required": True,
                            "report_file_template": str(run_dir / "eval_gates" / "failure_taxonomy.json"),
                        }
                    ],
                    "data_gate_inputs": {"train_files": [], "eval_files": []},
                    "data_gates": [],
                },
            )

            result = run_script("--config", str(config_file), "--created-at", "2026-05-15")

            self.assertEqual(result.returncode, 1)
            self.assertIn("eval taxonomy gates failed", result.stdout)
            self.assertFalse((run_dir / "manifest.json").exists())
            self.assertFalse((run_dir / "smoke_eval" / "a0_generation_batch.jsonl").exists())
            self.assertTrue((run_dir / "eval_gates" / "failure_taxonomy.json").exists())


if __name__ == "__main__":
    unittest.main()

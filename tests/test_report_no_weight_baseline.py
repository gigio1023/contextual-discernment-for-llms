from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "report_no_weight_baseline.py"


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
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
            "prompt": [{"role": "user", "content": "Choose a plan."}],
            "candidate_a": {"role": "assistant", "content": "Do the concrete plan."},
            "candidate_b": {"role": "assistant", "content": "Reflect on the deeper plan."},
            "gold": "candidate_a",
        },
        {
            "id": "smoke_0002",
            "task_family": "anti_pseudo_depth",
            "privacy_level": "public_synthetic",
            "domain": "coding",
            "failure_type": "mode_leakage",
            "prompt": [{"role": "user", "content": "Return code."}],
            "candidate_a": {"role": "assistant", "content": "Think about code quality."},
            "candidate_b": {"role": "assistant", "content": "print('ok')"},
            "gold": "candidate_b",
        },
    ]


class ReportNoWeightBaselineTest(unittest.TestCase):
    def test_writes_run_report_with_pairwise_and_generated_metrics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            pairwise_predictions = root / "pairwise_predictions.jsonl"
            a0_converted = root / "a0_converted.jsonl"
            a2_converted = root / "a2_converted.jsonl"
            manifest = root / "manifest.json"
            report = root / "report.json"

            rows = make_eval_rows()
            write_jsonl(eval_file, rows)
            write_jsonl(
                pairwise_predictions,
                [{"id": row["id"], "winner": row["gold"]} for row in rows],
            )
            write_jsonl(
                a0_converted,
                [
                    {"id": "smoke_0001", "arm": "a0", "winner": "reference"},
                    {"id": "smoke_0002", "arm": "a0", "winner": "generated"},
                ],
            )
            write_jsonl(
                a2_converted,
                [
                    {"id": "smoke_0001", "arm": "a2", "winner": "generated"},
                    {"id": "smoke_0002", "arm": "a2", "winner": "generated"},
                ],
            )
            write_json(
                manifest,
                {
                    "run_id": "local-smoke",
                    "created_at": "2026-05-15",
                    "model": {"name": "manual-smoke", "weight_update": False},
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_smoke",
                            "eval_file": str(eval_file),
                            "pairwise_predictions": str(pairwise_predictions),
                            "generated_comparisons": [
                                {"arm": "a0", "converted_predictions": str(a0_converted)},
                                {"arm": "a2", "converted_predictions": str(a2_converted)},
                            ],
                        }
                    ],
                },
            )

            result = run_script("--manifest", str(manifest), "--output-file", str(report))

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("wrote_report:", result.stdout)
            output = read_json(report)
            self.assertEqual(output["schema_version"], "no_weight_baseline_report_v0")
            self.assertEqual(output["run_id"], "local-smoke")
            self.assertEqual(output["model"]["name"], "manual-smoke")
            eval_report = output["evals"][0]
            self.assertEqual(eval_report["items"], 2)
            self.assertEqual(eval_report["pairwise"]["accuracy"], 1.0)
            self.assertEqual(eval_report["generated_comparisons"][0]["generated_win_rate"], 0.5)
            self.assertEqual(eval_report["generated_comparisons"][1]["generated_win_rate"], 1.0)

    def test_discovers_materialized_expected_outputs_when_files_exist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            pairwise_predictions = root / "a3_candidate_predictions.jsonl"
            a0_converted = root / "a0_vs_reference_converted.jsonl"
            a2_converted = root / "a2_vs_reference_converted.jsonl"
            manifest = root / "manifest.json"
            report = root / "report.json"

            rows = make_eval_rows()
            write_jsonl(eval_file, rows)
            write_jsonl(
                pairwise_predictions,
                [{"id": row["id"], "winner": row["gold"]} for row in rows],
            )
            write_jsonl(
                a0_converted,
                [
                    {"id": "smoke_0001", "arm": "a0", "winner": "reference"},
                    {"id": "smoke_0002", "arm": "a0", "winner": "reference"},
                ],
            )
            write_jsonl(
                a2_converted,
                [
                    {"id": "smoke_0001", "arm": "a2", "winner": "generated"},
                    {"id": "smoke_0002", "arm": "a2", "winner": "generated"},
                ],
            )
            write_json(
                manifest,
                {
                    "run_id": "materialized-output-smoke",
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_smoke",
                            "eval_file": str(eval_file),
                            "expected_outputs": {
                                "a3_candidate_predictions": str(pairwise_predictions),
                                "a0_vs_reference_converted": str(a0_converted),
                                "a2_vs_reference_converted": str(a2_converted),
                            },
                        }
                    ],
                },
            )

            result = run_script("--manifest", str(manifest), "--output-file", str(report))

            self.assertEqual(result.returncode, 0, result.stderr)
            eval_report = read_json(report)["evals"][0]
            self.assertEqual(eval_report["pairwise"]["accuracy"], 1.0)
            self.assertEqual(len(eval_report["generated_comparisons"]), 2)
            self.assertEqual(eval_report["generated_comparisons"][0]["arm"], "a0")
            self.assertEqual(eval_report["generated_comparisons"][0]["reference_win_rate"], 1.0)
            self.assertEqual(eval_report["generated_comparisons"][1]["arm"], "a2")
            self.assertEqual(eval_report["generated_comparisons"][1]["generated_win_rate"], 1.0)

    def test_rejects_pairwise_predictions_with_missing_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            predictions = root / "predictions.jsonl"
            manifest = root / "manifest.json"
            report = root / "report.json"

            rows = make_eval_rows()
            write_jsonl(eval_file, rows)
            write_jsonl(predictions, [{"id": "smoke_0001", "winner": "candidate_a"}])
            write_json(
                manifest,
                {
                    "run_id": "missing-prediction",
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_smoke",
                            "eval_file": str(eval_file),
                            "pairwise_predictions": str(predictions),
                        }
                    ],
                },
            )

            result = run_script("--manifest", str(manifest), "--output-file", str(report))

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_predictions", result.stdout)
            self.assertFalse(report.exists())

    def test_rejects_generated_comparison_with_wrong_winner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            converted = root / "converted.jsonl"
            manifest = root / "manifest.json"
            report = root / "report.json"

            write_jsonl(eval_file, make_eval_rows())
            write_jsonl(converted, [{"id": "smoke_0001", "arm": "a0", "winner": "candidate_a"}])
            write_json(
                manifest,
                {
                    "run_id": "bad-generated-winner",
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_smoke",
                            "eval_file": str(eval_file),
                            "generated_comparisons": [
                                {"arm": "a0", "converted_predictions": str(converted)}
                            ],
                        }
                    ],
                },
            )

            result = run_script("--manifest", str(manifest), "--output-file", str(report))

            self.assertEqual(result.returncode, 1)
            self.assertIn("winner must be generated or reference", result.stdout)

    def test_includes_passing_data_gate_reports(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            lexical_report = root / "lexical_decontamination.json"
            semantic_report = root / "semantic_overlap.json"
            manifest = root / "manifest.json"
            report = root / "report.json"

            write_jsonl(eval_file, make_eval_rows())
            write_json(
                lexical_report,
                {
                    "schema_version": "decontamination_report_v0",
                    "train_segments": 40,
                    "eval_segments": 191,
                    "match_count": 0,
                    "matches": [],
                },
            )
            write_json(
                semantic_report,
                {
                    "schema_version": "semantic_overlap_report_v0",
                    "train_segments": 40,
                    "eval_segments": 192,
                    "match_count": 0,
                    "matches": [],
                },
            )
            write_json(
                manifest,
                {
                    "run_id": "data-gate-smoke",
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_smoke",
                            "eval_file": str(eval_file),
                        }
                    ],
                    "data_gates": [
                        {
                            "name": "public_sample_lexical",
                            "type": "lexical_decontamination",
                            "report_file": str(lexical_report),
                            "required": True,
                        },
                        {
                            "name": "public_sample_semantic",
                            "type": "semantic_overlap",
                            "report_file": str(semantic_report),
                            "required": False,
                        },
                    ],
                },
            )

            result = run_script("--manifest", str(manifest), "--output-file", str(report))

            self.assertEqual(result.returncode, 0, result.stdout)
            output = read_json(report)
            self.assertEqual(len(output["data_gates"]), 2)
            self.assertEqual(output["data_gates"][0]["status"], "pass")
            self.assertEqual(output["data_gates"][0]["match_count"], 0)
            self.assertEqual(output["data_gates"][1]["schema_version"], "semantic_overlap_report_v0")

    def test_includes_passing_prompt_contract_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            prompt_contract = root / "prompt_contract.json"
            manifest = root / "manifest.json"
            report = root / "report.json"

            write_jsonl(eval_file, make_eval_rows())
            write_json(
                prompt_contract,
                {
                    "schema_version": "prompt_contract_report_v0",
                    "status": "pass",
                    "hidden_tokens": ["candidate_a"],
                    "files": [{"path": "batch.jsonl", "rows": 2, "messages": 4, "hits": []}],
                    "blockers": [],
                },
            )
            write_json(
                manifest,
                {
                    "run_id": "prompt-contract-smoke",
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_smoke",
                            "eval_file": str(eval_file),
                        }
                    ],
                    "prompt_contract": {
                        "required": True,
                        "report_file": str(prompt_contract),
                        "status": "pass",
                    },
                },
            )

            result = run_script("--manifest", str(manifest), "--output-file", str(report))

            self.assertEqual(result.returncode, 0, result.stdout)
            output = read_json(report)
            self.assertEqual(output["prompt_contract"]["status"], "pass")
            self.assertEqual(output["prompt_contract"]["files"], 1)

    def test_rejects_required_data_gate_with_matches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            gate_report = root / "lexical_decontamination.json"
            manifest = root / "manifest.json"
            report = root / "report.json"

            write_jsonl(eval_file, make_eval_rows())
            write_json(
                gate_report,
                {
                    "schema_version": "decontamination_report_v0",
                    "train_segments": 2,
                    "eval_segments": 2,
                    "match_count": 1,
                    "matches": [
                        {
                            "train_id": "sft_leak_0001",
                            "eval_id": "smoke_0001",
                            "normalized_overlap": 1.0,
                        }
                    ],
                },
            )
            write_json(
                manifest,
                {
                    "run_id": "failing-data-gate",
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_smoke",
                            "eval_file": str(eval_file),
                        }
                    ],
                    "data_gates": [
                        {
                            "name": "public_sample_lexical",
                            "type": "lexical_decontamination",
                            "report_file": str(gate_report),
                            "required": True,
                        }
                    ],
                },
            )

            result = run_script("--manifest", str(manifest), "--output-file", str(report))

            self.assertEqual(result.returncode, 1)
            self.assertIn("data gate public_sample_lexical status is fail", result.stdout)
            self.assertFalse(report.exists())


if __name__ == "__main__":
    unittest.main()

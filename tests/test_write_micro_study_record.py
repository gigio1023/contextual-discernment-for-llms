from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "write_micro_study_record.py"


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


class WriteMicroStudyRecordTest(unittest.TestCase):
    def test_writes_markdown_record_with_metrics_and_miss_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            a0_converted = root / "a0_converted.jsonl"
            a2_converted = root / "a2_converted.jsonl"
            pairwise_predictions = root / "a3_predictions.jsonl"
            report = root / "report.json"
            output = root / "study-record.md"

            write_jsonl(
                eval_file,
                [
                    {
                        "id": "item_0001",
                        "failure_type": "pseudo_depth_selected",
                        "prompt": [{"role": "user", "content": "Pick."}],
                        "candidate_a": {"role": "assistant", "content": "Concrete."},
                        "candidate_b": {"role": "assistant", "content": "Vague."},
                        "gold": "candidate_a",
                    },
                    {
                        "id": "item_0002",
                        "failure_type": "missing_hinge",
                        "prompt": [{"role": "user", "content": "Pick."}],
                        "candidate_a": {"role": "assistant", "content": "Vague."},
                        "candidate_b": {"role": "assistant", "content": "Concrete."},
                        "gold": "candidate_b",
                    },
                ],
            )
            write_jsonl(
                a0_converted,
                [
                    {"id": "item_0001", "arm": "a0", "winner": "reference"},
                    {"id": "item_0002", "arm": "a0", "winner": "generated"},
                ],
            )
            write_jsonl(
                a2_converted,
                [
                    {"id": "item_0001", "arm": "a2", "winner": "generated"},
                    {"id": "item_0002", "arm": "a2", "winner": "generated"},
                ],
            )
            write_jsonl(
                pairwise_predictions,
                [
                    {"id": "item_0001", "winner": "candidate_a"},
                    {"id": "item_0002", "winner": "candidate_a"},
                ],
            )
            write_json(
                report,
                {
                    "schema_version": "no_weight_baseline_report_v0",
                    "run_id": "micro-study-smoke",
                    "created_at": "2026-05-16",
                    "model": {"name": "mock-smoke", "provider": "mock"},
                    "manifest_file": str(root / "manifest.json"),
                    "micro_study": {
                        "hypothesis": "H1",
                        "allowed_outcomes": [
                            "revise eval items",
                            "revise no-weight scaffold",
                        ],
                        "disallowed_outcomes": [
                            "train adapter from this study",
                            "train reranker from this study",
                        ],
                    },
                    "promotion_rule": "This micro-study can justify eval repair only.",
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_v0",
                            "eval_file": str(eval_file),
                            "items": 2,
                            "pairwise": {
                                "prediction_file": str(pairwise_predictions),
                                "status": "complete",
                                "scored_items": 2,
                                "correct": 1,
                                "accuracy": 0.5,
                            },
                            "generated_comparisons": [
                                {
                                    "arm": "a0",
                                    "converted_predictions": str(a0_converted),
                                    "scored_items": 2,
                                    "wins": {"generated": 1, "reference": 1},
                                    "generated_win_rate": 0.5,
                                },
                                {
                                    "arm": "a2",
                                    "converted_predictions": str(a2_converted),
                                    "scored_items": 2,
                                    "wins": {"generated": 2},
                                    "generated_win_rate": 1.0,
                                },
                            ],
                        }
                    ],
                },
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--report",
                    str(report),
                    "--output-file",
                    str(output),
                    "--hypothesis",
                    "H1",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            text = output.read_text(encoding="utf-8")
            self.assertIn("| A0 | generated preferred over reference | 0.500 | 1/2 |", text)
            self.assertIn("| A3 | fixed-candidate accuracy | 0.500 | 1/2 |", text)
            self.assertIn("Promotion rule: This micro-study can justify eval repair only.", text)
            self.assertIn("Allowed decision categories: revise eval items, revise no-weight scaffold.", text)
            self.assertIn("Decision branch: TODO", text)
            self.assertIn("Do not do: train adapter from this study, train reranker from this study.", text)
            self.assertIn("| item_0001 | A0 | reference preferred | TODO |", text)
            self.assertIn("| item_0002 | A3 | selected candidate_a, gold candidate_b | TODO |", text)
            self.assertIn("## Critique", text)
            self.assertIn("Methodological risk: TODO", text)

    def test_writes_manual_audit_row_with_first_eval_item_when_no_misses_exist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            a0_converted = root / "a0_converted.jsonl"
            a2_converted = root / "a2_converted.jsonl"
            pairwise_predictions = root / "a3_predictions.jsonl"
            report = root / "report.json"
            output = root / "study-record.md"

            write_jsonl(
                eval_file,
                [
                    {
                        "id": "item_0002",
                        "failure_type": "missing_hinge",
                        "prompt": [{"role": "user", "content": "Pick."}],
                        "candidate_a": {"role": "assistant", "content": "Vague."},
                        "candidate_b": {"role": "assistant", "content": "Concrete."},
                        "gold": "candidate_b",
                    },
                    {
                        "id": "item_0001",
                        "failure_type": "pseudo_depth_selected",
                        "prompt": [{"role": "user", "content": "Pick."}],
                        "candidate_a": {"role": "assistant", "content": "Concrete."},
                        "candidate_b": {"role": "assistant", "content": "Vague."},
                        "gold": "candidate_a",
                    },
                ],
            )
            write_jsonl(
                a0_converted,
                [
                    {"id": "item_0001", "arm": "a0", "winner": "generated"},
                    {"id": "item_0002", "arm": "a0", "winner": "generated"},
                ],
            )
            write_jsonl(
                a2_converted,
                [
                    {"id": "item_0001", "arm": "a2", "winner": "generated"},
                    {"id": "item_0002", "arm": "a2", "winner": "generated"},
                ],
            )
            write_jsonl(
                pairwise_predictions,
                [
                    {"id": "item_0001", "winner": "candidate_a"},
                    {"id": "item_0002", "winner": "candidate_b"},
                ],
            )
            write_json(
                report,
                {
                    "schema_version": "no_weight_baseline_report_v0",
                    "run_id": "micro-study-no-miss",
                    "created_at": "2026-05-16",
                    "model": {"name": "mock-smoke", "provider": "mock"},
                    "manifest_file": str(root / "manifest.json"),
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_v0",
                            "eval_file": str(eval_file),
                            "items": 2,
                            "pairwise": {
                                "prediction_file": str(pairwise_predictions),
                                "scored_items": 2,
                                "correct": 2,
                                "accuracy": 1.0,
                            },
                            "generated_comparisons": [
                                {
                                    "arm": "a0",
                                    "converted_predictions": str(a0_converted),
                                    "scored_items": 2,
                                    "wins": {"generated": 2},
                                    "generated_win_rate": 1.0,
                                },
                                {
                                    "arm": "a2",
                                    "converted_predictions": str(a2_converted),
                                    "scored_items": 2,
                                    "wins": {"generated": 2},
                                    "generated_win_rate": 1.0,
                                },
                            ],
                        }
                    ],
                },
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--report",
                    str(report),
                    "--output-file",
                    str(output),
                    "--hypothesis",
                    "H1",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            text = output.read_text(encoding="utf-8")
            self.assertIn(
                "| item_0001 | MANUAL_AUDIT | no automatic miss rows | "
                "no_failure_manual_audit | TODO | TODO |",
                text,
            )
            self.assertNotIn("| manual_audit | MANUAL_AUDIT |", text)


if __name__ == "__main__":
    unittest.main()

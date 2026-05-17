from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "write_micro_study_item_results.py"


def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


class WriteMicroStudyItemResultsTest(unittest.TestCase):
    def test_writes_item_level_jsonl_and_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            manifest_file = root / "manifest.json"
            report_file = root / "report.json"
            output_jsonl = root / "item-results.jsonl"
            output_md = root / "item-results.md"

            a0_generations = root / "a0_generations.jsonl"
            a2_generations = root / "a2_generations.jsonl"
            a0_converted = root / "a0_converted.jsonl"
            a2_converted = root / "a2_converted.jsonl"
            a3_predictions = root / "a3_predictions.jsonl"

            write_jsonl(
                eval_file,
                [
                    {
                        "id": "item_0001",
                        "domain": "research_direction",
                        "failure_type": "missing_decision_hinge",
                        "prompt": [{"role": "user", "content": "Choose."}],
                        "candidate_a": {"role": "assistant", "content": "Concrete answer."},
                        "candidate_b": {"role": "assistant", "content": "Fluent but vague."},
                        "gold": "candidate_a",
                    },
                    {
                        "id": "item_0002",
                        "domain": "pricing",
                        "failure_type": "generic_balance",
                        "prompt": [{"role": "user", "content": "Choose."}],
                        "candidate_a": {"role": "assistant", "content": "Vague answer."},
                        "candidate_b": {"role": "assistant", "content": "Operational answer."},
                        "gold": "candidate_b",
                    },
                ],
            )
            write_jsonl(
                a0_generations,
                [
                    {"id": "item_0001", "arm": "a0", "response": "A0 answer 1"},
                    {"id": "item_0002", "arm": "a0", "response": "A0 answer 2"},
                ],
            )
            write_jsonl(
                a2_generations,
                [
                    {"id": "item_0001", "arm": "a2", "response": "A2 answer 1"},
                    {"id": "item_0002", "arm": "a2", "response": "A2 answer 2"},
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
                a3_predictions,
                [
                    {"id": "item_0001", "winner": "candidate_a"},
                    {"id": "item_0002", "winner": "candidate_a"},
                ],
            )
            write_json(
                manifest_file,
                {
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_v0",
                            "expected_outputs": {
                                "a0_generations": str(a0_generations),
                                "a2_generations": str(a2_generations),
                            },
                        }
                    ]
                },
            )
            write_json(
                report_file,
                {
                    "schema_version": "no_weight_baseline_report_v0",
                    "run_id": "micro-study-smoke",
                    "manifest_file": str(manifest_file),
                    "evals": [
                        {
                            "name": "anti_pseudo_depth_v0",
                            "eval_file": str(eval_file),
                            "pairwise": {"prediction_file": str(a3_predictions)},
                            "generated_comparisons": [
                                {"arm": "a0", "converted_predictions": str(a0_converted)},
                                {"arm": "a2", "converted_predictions": str(a2_converted)},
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
                    str(report_file),
                    "--output-jsonl",
                    str(output_jsonl),
                    "--output-md",
                    str(output_md),
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            rows = [
                json.loads(line)
                for line in output_jsonl.read_text(encoding="utf-8").splitlines()
                if line
            ]
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["schema_version"], "micro_study_item_result_v0")
            self.assertEqual(rows[0]["arms"]["A0"]["winner"], "reference")
            self.assertFalse(rows[0]["arms"]["A0"]["generated_preferred"])
            self.assertEqual(rows[1]["arms"]["A3"]["predicted_candidate"], "candidate_a")
            self.assertFalse(rows[1]["arms"]["A3"]["correct"])

            markdown = output_md.read_text(encoding="utf-8")
            self.assertIn("| item_0001 | research_direction | missing_decision_hinge |", markdown)
            self.assertIn("candidate_a (miss)", markdown)


if __name__ == "__main__":
    unittest.main()

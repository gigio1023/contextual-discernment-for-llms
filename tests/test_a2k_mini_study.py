from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "a2k_mini_study.py"
SEED_FILE = REPO_ROOT / "data" / "evals" / "anti_pseudo_depth_v0" / "public_synthetic_seed.jsonl"
BASELINE_REPORT = (
    REPO_ROOT
    / "experiments"
    / "no_weight_baseline_v0"
    / "anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z"
    / "report.json"
)


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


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


def make_generations(samples: int = 3) -> list[dict]:
    rows: list[dict] = []
    for line in SEED_FILE.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        for sample_index in range(samples):
            rows.append(
                {
                    "id": f"{item['id']}__a2k_{sample_index:02d}",
                    "arm": "a2k",
                    "response": f"Generated answer {sample_index} for {item['id']}.",
                    "backend": "test",
                    "model": "test-model",
                }
            )
    return rows


class A2KMiniStudyTest(unittest.TestCase):
    def test_prepare_generation_writes_k_a2_rows_without_hidden_schema(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_file = Path(tmp_dir) / "a2k_generation_batch.jsonl"

            result = run_script(
                "prepare-generation",
                "--eval-file",
                str(SEED_FILE),
                "--output-file",
                str(output_file),
                "--samples",
                "3",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            rows = read_jsonl(output_file)
            self.assertEqual(len(rows), 60)
            self.assertEqual(rows[0]["id"], "apd_0001__a2k_00")
            self.assertEqual(rows[1]["id"], "apd_0001__a2k_01")
            self.assertEqual(rows[0]["source_item_id"], "apd_0001")
            self.assertEqual(rows[0]["arm"], "a2k")
            serialized = json.dumps(rows[0])
            self.assertNotIn("candidate_a", serialized)
            self.assertNotIn("candidate_b", serialized)
            self.assertNotIn("gold_reason", serialized)

    def test_prepare_and_convert_selection_selects_pairwise_winner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            generations = tmp / "a2k_generations.jsonl"
            judge_file = tmp / "selection_judge.jsonl"
            key_file = tmp / "selection_key.jsonl"
            predictions = tmp / "selection_predictions.jsonl"
            selected = tmp / "selected.jsonl"
            item_selection = tmp / "item_selection.jsonl"
            summary = tmp / "summary.json"
            write_jsonl(generations, make_generations())

            prepare = run_script(
                "prepare-selection",
                "--eval-file",
                str(SEED_FILE),
                "--generations",
                str(generations),
                "--judge-file",
                str(judge_file),
                "--key-file",
                str(key_file),
                "--samples",
                "3",
                "--seed",
                "11",
            )
            self.assertEqual(prepare.returncode, 0, prepare.stderr)
            self.assertEqual(len(read_jsonl(judge_file)), 60)

            prediction_rows = []
            for row in read_jsonl(key_file):
                candidate_ids = row["candidate_ids"]
                best_label = max(
                    candidate_ids,
                    key=lambda label: int(candidate_ids[label].rsplit("__a2k_", 1)[1]),
                )
                prediction_rows.append({"id": row["id"], "winner": best_label})
            write_jsonl(predictions, prediction_rows)

            convert = run_script(
                "convert-selection",
                "--generations",
                str(generations),
                "--key-file",
                str(key_file),
                "--judge-predictions",
                str(predictions),
                "--selected-generations",
                str(selected),
                "--item-selection",
                str(item_selection),
                "--summary-file",
                str(summary),
                "--samples",
                "3",
            )
            self.assertEqual(convert.returncode, 0, convert.stderr)
            selected_rows = read_jsonl(selected)
            self.assertEqual(len(selected_rows), 20)
            self.assertTrue(all(row["selected_sample_index"] == 2 for row in selected_rows))
            summary_json = json.loads(summary.read_text(encoding="utf-8"))
            self.assertEqual(summary_json["pairwise_predictions"], 60)

    def test_report_writes_item_results_and_delta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp = Path(tmp_dir)
            selected = tmp / "selected.jsonl"
            selection_summary = tmp / "selection_summary.json"
            converted = tmp / "a2k_vs_reference_converted.jsonl"
            report_file = tmp / "report.json"
            item_results = tmp / "item_results.jsonl"
            residual_md = tmp / "residual.md"
            note_md = tmp / "note.md"
            selected_rows = [
                {
                    "id": item["id"].split("__a2k_", 1)[0],
                    "arm": "a2k",
                    "response": item["response"],
                    "selected_candidate_id": item["id"],
                    "selected_sample_index": item["id"].endswith("_02"),
                    "selection_wins": 2,
                    "selection_tie": False,
                }
                for item in make_generations()
                if item["id"].endswith("_02")
            ]
            write_jsonl(selected, selected_rows)
            selection_summary.write_text(
                json.dumps(
                    {
                        "schema_version": "a2k_selection_summary_v0",
                        "status": "complete",
                        "items": 20,
                        "samples_per_item": 3,
                    }
                ),
                encoding="utf-8",
            )
            converted_rows = []
            for index, line in enumerate(SEED_FILE.read_text(encoding="utf-8").splitlines()):
                item = json.loads(line)
                converted_rows.append(
                    {
                        "id": item["id"],
                        "arm": "a2k",
                        "winner": "generated" if index < 13 else "reference",
                    }
                )
            write_jsonl(converted, converted_rows)

            result = run_script(
                "report",
                "--run-id",
                "test-a2k-run",
                "--baseline-run-id",
                "baseline-run",
                "--eval-file",
                str(SEED_FILE),
                "--baseline-report",
                str(BASELINE_REPORT),
                "--selected-generations",
                str(selected),
                "--selection-summary",
                str(selection_summary),
                "--selected-vs-reference-converted",
                str(converted),
                "--report-file",
                str(report_file),
                "--item-results",
                str(item_results),
                "--residual-md",
                str(residual_md),
                "--note-md",
                str(note_md),
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["a2k_selected_vs_reference"]["wins"]["generated"], 13)
            self.assertAlmostEqual(report["delta_vs_single_a2_generated_win_rate"], 0.05)
            self.assertEqual(len(read_jsonl(item_results)), 20)
            self.assertIn("Unsupported Claims", note_md.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "score_reranker_candidate_pool.py"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def run_scorer(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )


def pool_item(item_id: str, gold: str, task_family: str = "anti_pseudo_depth") -> dict:
    return {
        "schema_version": "reranker_candidate_pool_item_v0",
        "id": item_id,
        "source": {"eval_name": task_family, "row_id": item_id},
        "task_family": task_family,
        "privacy_level": "public_synthetic",
        "split": "eval_candidate_pool",
        "prompt": [{"role": "user", "content": "Pick the better answer."}],
        "candidates": [
            {
                "candidate_id": "answer_1",
                "source_position": "candidate_a",
                "role": "assistant",
                "content": "Short operational answer.",
                "word_count": 3,
            },
            {
                "candidate_id": "answer_2",
                "source_position": "candidate_b",
                "role": "assistant",
                "content": "Longer reflective answer with less concrete value.",
                "word_count": 7,
            },
        ],
        "label": {
            "gold_candidate_id": gold,
            "gold_source_position": "candidate_a",
            "label_source": "public_synthetic_eval_gold",
            "training_allowed": False,
        },
        "failure_type": "pseudo_depth",
    }


class ScoreRerankerCandidatePoolTest(unittest.TestCase):
    def test_scores_complete_predictions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            pool = root / "pool.jsonl"
            predictions = root / "predictions.jsonl"
            report_file = root / "report.json"
            write_jsonl(
                pool,
                [
                    pool_item("eval:item_0001", "answer_1"),
                    pool_item("eval:item_0002", "answer_2", task_family="brain_insight"),
                ],
            )
            write_jsonl(
                predictions,
                [
                    {"id": "eval:item_0001", "winner": "answer_1"},
                    {"id": "eval:item_0002", "winner": "answer_1"},
                ],
            )

            result = run_scorer(
                "--candidate-pool",
                str(pool),
                "--predictions",
                str(predictions),
                "--report-file",
                str(report_file),
            )

            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("accuracy: 0.5000", result.stdout)
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["schema_version"], "reranker_candidate_pool_score_report_v0")
            self.assertEqual(report["status"], "complete")
            self.assertEqual(report["items"], 2)
            self.assertEqual(report["correct"], 1)
            self.assertEqual(report["selected_candidate_id_counts"], {"answer_1": 2})
            self.assertEqual(report["task_family_scores"]["anti_pseudo_depth"]["accuracy"], 1.0)
            self.assertEqual(report["task_family_scores"]["brain_insight"]["accuracy"], 0.0)

    def test_missing_prediction_is_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            pool = root / "pool.jsonl"
            predictions = root / "predictions.jsonl"
            report_file = root / "report.json"
            write_jsonl(pool, [pool_item("eval:item_0001", "answer_1"), pool_item("eval:item_0002", "answer_2")])
            write_jsonl(predictions, [{"id": "eval:item_0001", "selected_candidate_id": "answer_1"}])

            result = run_scorer(
                "--candidate-pool",
                str(pool),
                "--predictions",
                str(predictions),
                "--report-file",
                str(report_file),
            )

            self.assertEqual(result.returncode, 1)
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "invalid")
            self.assertEqual(report["blockers"][0]["code"], "missing_predictions")


if __name__ == "__main__":
    unittest.main()

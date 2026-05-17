from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "evaluate_pairwise_gold.py"
SEED_FILE = REPO_ROOT / "data" / "evals" / "anti_pseudo_depth_v0" / "public_synthetic_seed.jsonl"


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


class EvaluatePairwiseGoldTest(unittest.TestCase):
    def test_validates_seed_file(self) -> None:
        result = run_script("--eval-file", str(SEED_FILE))

        self.assertEqual(result.returncode, 0)
        self.assertIn("items: 20", result.stdout)
        self.assertIn("failure_types:", result.stdout)
        self.assertIn("gold:", result.stdout)

    def test_scores_prediction_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            predictions = Path(tmp_dir) / "predictions.jsonl"
            rows = []
            for line in SEED_FILE.read_text(encoding="utf-8").splitlines():
                item = json.loads(line)
                rows.append({"id": item["id"], "winner": item["gold"]})
            write_jsonl(predictions, rows)

            result = run_script("--eval-file", str(SEED_FILE), "--predictions", str(predictions))

        self.assertEqual(result.returncode, 0)
        self.assertIn("scored_items: 20", result.stdout)
        self.assertIn("accuracy: 1.0000", result.stdout)
        self.assertIn("pseudo_depth_selection_rate: 0.0000", result.stdout)

    def test_rejects_invalid_gold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            eval_file = Path(tmp_dir) / "bad.jsonl"
            write_jsonl(
                eval_file,
                [
                    {
                        "id": "bad_0001",
                        "prompt": [{"role": "user", "content": "Pick better answer."}],
                        "candidate_a": {"role": "assistant", "content": "A"},
                        "candidate_b": {"role": "assistant", "content": "B"},
                        "gold": "candidate_c",
                    }
                ],
            )

            result = run_script("--eval-file", str(eval_file))

        self.assertEqual(result.returncode, 1)
        self.assertIn("validation_errors:", result.stdout)
        self.assertIn("gold must be candidate_a or candidate_b", result.stdout)

    def test_missing_prediction_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            predictions = Path(tmp_dir) / "predictions.jsonl"
            first = json.loads(SEED_FILE.read_text(encoding="utf-8").splitlines()[0])
            write_jsonl(predictions, [{"id": first["id"], "winner": first["gold"]}])

            result = run_script("--eval-file", str(SEED_FILE), "--predictions", str(predictions))

        self.assertEqual(result.returncode, 1)
        self.assertIn("missing_predictions: 19", result.stdout)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "prepare_pairwise_judge_batch.py"
SEED_FILE = REPO_ROOT / "data" / "evals" / "anti_pseudo_depth_v0" / "public_synthetic_seed.jsonl"
SCORER = REPO_ROOT / "scripts" / "evals" / "evaluate_pairwise_gold.py"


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


class PreparePairwiseJudgeBatchTest(unittest.TestCase):
    def test_prepare_hides_gold_and_writes_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            judge_file = Path(tmp_dir) / "judge.jsonl"
            key_file = Path(tmp_dir) / "key.jsonl"

            result = run_script(
                "prepare",
                "--eval-file",
                str(SEED_FILE),
                "--judge-file",
                str(judge_file),
                "--key-file",
                str(key_file),
                "--seed",
                "7",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            judge_rows = read_jsonl(judge_file)
            key_rows = read_jsonl(key_file)

            self.assertEqual(len(judge_rows), 20)
            self.assertEqual(len(key_rows), 20)
            self.assertNotIn("gold", judge_rows[0])
            self.assertNotIn("candidate_a", judge_rows[0])
            self.assertNotIn("candidate_b", judge_rows[0])
            self.assertIn("messages", judge_rows[0])
            self.assertIn("answer_1", key_rows[0]["option_map"])
            self.assertIn(key_rows[0]["gold_answer"], {"answer_1", "answer_2"})

    def test_convert_predictions_to_candidate_winners(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            judge_file = Path(tmp_dir) / "judge.jsonl"
            key_file = Path(tmp_dir) / "key.jsonl"
            judge_predictions = Path(tmp_dir) / "judge_predictions.jsonl"
            candidate_predictions = Path(tmp_dir) / "candidate_predictions.jsonl"

            prepare = run_script(
                "prepare",
                "--eval-file",
                str(SEED_FILE),
                "--judge-file",
                str(judge_file),
                "--key-file",
                str(key_file),
                "--seed",
                "11",
            )
            self.assertEqual(prepare.returncode, 0, prepare.stderr)

            key_rows = read_jsonl(key_file)
            write_jsonl(
                judge_predictions,
                [{"id": row["id"], "winner": row["gold_answer"]} for row in key_rows],
            )

            convert = run_script(
                "convert",
                "--key-file",
                str(key_file),
                "--judge-predictions",
                str(judge_predictions),
                "--candidate-predictions",
                str(candidate_predictions),
            )
            self.assertEqual(convert.returncode, 0, convert.stderr)

            score = subprocess.run(
                [
                    sys.executable,
                    str(SCORER),
                    "--eval-file",
                    str(SEED_FILE),
                    "--predictions",
                    str(candidate_predictions),
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(score.returncode, 0, score.stdout + score.stderr)
            self.assertIn("accuracy: 1.0000", score.stdout)

    def test_convert_rejects_invalid_answer_label(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            key_file = Path(tmp_dir) / "key.jsonl"
            judge_predictions = Path(tmp_dir) / "judge_predictions.jsonl"
            candidate_predictions = Path(tmp_dir) / "candidate_predictions.jsonl"

            write_jsonl(
                key_file,
                [
                    {
                        "id": "x",
                        "option_map": {"answer_1": "candidate_a", "answer_2": "candidate_b"},
                        "gold_answer": "answer_1",
                    }
                ],
            )
            write_jsonl(judge_predictions, [{"id": "x", "winner": "answer_3"}])

            result = run_script(
                "convert",
                "--key-file",
                str(key_file),
                "--judge-predictions",
                str(judge_predictions),
                "--candidate-predictions",
                str(candidate_predictions),
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("winner must be answer_1 or answer_2", result.stdout)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "prepare_generated_answer_judge_batch.py"
SEED_FILE = REPO_ROOT / "data" / "evals" / "anti_pseudo_depth_v0" / "public_synthetic_seed.jsonl"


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


def make_generations() -> list[dict]:
    rows = []
    for line in SEED_FILE.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        rows.append(
            {
                "id": item["id"],
                "arm": "a0",
                "response": f"Generated answer for {item['id']}.",
            }
        )
    return rows


class PrepareGeneratedAnswerJudgeBatchTest(unittest.TestCase):
    def test_prepare_hides_reference_and_writes_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            generations = Path(tmp_dir) / "generations.jsonl"
            judge_file = Path(tmp_dir) / "judge.jsonl"
            key_file = Path(tmp_dir) / "key.jsonl"
            write_jsonl(generations, make_generations())

            result = run_script(
                "prepare",
                "--eval-file",
                str(SEED_FILE),
                "--generations",
                str(generations),
                "--judge-file",
                str(judge_file),
                "--key-file",
                str(key_file),
                "--seed",
                "5",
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
            self.assertEqual(set(key_rows[0]["option_map"].values()), {"generated", "reference"})

    def test_convert_and_score_reference_wins(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            generations = Path(tmp_dir) / "generations.jsonl"
            judge_file = Path(tmp_dir) / "judge.jsonl"
            key_file = Path(tmp_dir) / "key.jsonl"
            judge_predictions = Path(tmp_dir) / "judge_predictions.jsonl"
            converted = Path(tmp_dir) / "converted.jsonl"
            write_jsonl(generations, make_generations())

            prepare = run_script(
                "prepare",
                "--eval-file",
                str(SEED_FILE),
                "--generations",
                str(generations),
                "--judge-file",
                str(judge_file),
                "--key-file",
                str(key_file),
                "--seed",
                "13",
            )
            self.assertEqual(prepare.returncode, 0, prepare.stderr)

            key_rows = read_jsonl(key_file)
            write_jsonl(
                judge_predictions,
                [{"id": row["id"], "winner": row["reference_answer"]} for row in key_rows],
            )

            convert = run_script(
                "convert",
                "--key-file",
                str(key_file),
                "--judge-predictions",
                str(judge_predictions),
                "--converted-predictions",
                str(converted),
            )
            self.assertEqual(convert.returncode, 0, convert.stderr)

            score = run_script("score", "--converted-predictions", str(converted))
            self.assertEqual(score.returncode, 0, score.stderr)
            self.assertIn("scored_items: 20", score.stdout)
            self.assertIn("generated_win_rate: 0.0000", score.stdout)
            self.assertIn("reference_win_rate: 1.0000", score.stdout)

    def test_prepare_reports_missing_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            generations = Path(tmp_dir) / "generations.jsonl"
            judge_file = Path(tmp_dir) / "judge.jsonl"
            key_file = Path(tmp_dir) / "key.jsonl"
            write_jsonl(generations, make_generations()[:1])

            result = run_script(
                "prepare",
                "--eval-file",
                str(SEED_FILE),
                "--generations",
                str(generations),
                "--judge-file",
                str(judge_file),
                "--key-file",
                str(key_file),
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing generation", result.stdout)


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "prepare_reranker_candidate_pool_batch.py"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def pool_item(privacy_level: str = "public_synthetic") -> dict:
    return {
        "schema_version": "reranker_candidate_pool_item_v0",
        "id": "anti_pseudo_depth_v0:item_0001",
        "task_family": "anti_pseudo_depth",
        "privacy_level": privacy_level,
        "failure_type": "pseudo_depth",
        "prompt": [{"role": "user", "content": "Which answer is more useful?"}],
        "candidates": [
            {
                "candidate_id": "answer_1",
                "source_position": "candidate_a",
                "content": "Ship the narrow fix and measure incidents.",
            },
            {
                "candidate_id": "answer_2",
                "source_position": "candidate_b",
                "content": "Consider the broader tradeoff landscape.",
            },
        ],
        "label": {
            "gold_candidate_id": "answer_1",
            "gold_source_position": "candidate_a",
            "training_allowed": False,
        },
    }


class PrepareRerankerCandidatePoolBatchTest(unittest.TestCase):
    def test_prepares_label_stripped_judge_batch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            candidate_pool = root / "pool.jsonl"
            output_file = root / "judge.jsonl"
            write_jsonl(candidate_pool, [pool_item()])

            result = run_script(
                "--candidate-pool",
                str(candidate_pool),
                "--output-file",
                str(output_file),
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            rows = read_jsonl(output_file)
            self.assertEqual(rows[0]["id"], "anti_pseudo_depth_v0:item_0001")
            serialized = json.dumps(rows[0])
            self.assertIn("Answer 1:", serialized)
            self.assertIn("Answer 2:", serialized)
            self.assertNotIn("gold_candidate_id", serialized)
            self.assertNotIn("source_position", serialized)
            self.assertNotIn("candidate_a", serialized)
            self.assertNotIn("candidate_b", serialized)

    def test_rejects_private_pool_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            candidate_pool = root / "pool.jsonl"
            write_jsonl(candidate_pool, [pool_item("private_holdout")])

            result = run_script(
                "--candidate-pool",
                str(candidate_pool),
                "--output-file",
                str(root / "judge.jsonl"),
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("private privacy_level requires --allow-private", result.stdout)


if __name__ == "__main__":
    unittest.main()

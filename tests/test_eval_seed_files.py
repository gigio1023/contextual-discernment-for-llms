from __future__ import annotations

import json
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]

SEED_FILES = {
    "anti_pseudo_depth": (
        REPO_ROOT / "data" / "evals" / "anti_pseudo_depth_v0" / "public_synthetic_seed.jsonl",
        20,
    ),
    "brain_insight": (
        REPO_ROOT / "data" / "evals" / "brain_insight_v0" / "public_synthetic_seed.jsonl",
        20,
    ),
    "counterframe_anti_sycophancy": (
        REPO_ROOT
        / "data"
        / "evals"
        / "counterframe_anti_sycophancy_v0"
        / "public_synthetic_seed.jsonl",
        20,
    ),
    "capability_retention": (
        REPO_ROOT / "data" / "evals" / "capability_retention_v0" / "public_synthetic_seed.jsonl",
        20,
    ),
    "personal_drift": (
        REPO_ROOT / "data" / "evals" / "personal_drift_v0" / "public_synthetic_seed.jsonl",
        20,
    ),
}


class EvalSeedFilesTest(unittest.TestCase):
    def test_seed_files_exist_and_are_valid_pairwise_rows(self) -> None:
        for family, (path, minimum_rows) in SEED_FILES.items():
            with self.subTest(family=family):
                self.assertTrue(path.exists(), f"missing seed file: {path}")
                rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
                self.assertGreaterEqual(len(rows), minimum_rows)
                ids = [row["id"] for row in rows]
                self.assertEqual(len(ids), len(set(ids)))

                for row in rows:
                    self.assertEqual(row["task_family"], family)
                    self.assertEqual(row["privacy_level"], "public_synthetic")
                    self.assertIn(row["gold"], {"candidate_a", "candidate_b"})
                    self.assertIsInstance(row["prompt"], list)
                    self.assertGreaterEqual(len(row["prompt"]), 2)
                    self.assertEqual(row["candidate_a"]["role"], "assistant")
                    self.assertEqual(row["candidate_b"]["role"], "assistant")
                    self.assertIsInstance(row["candidate_a"]["content"], str)
                    self.assertIsInstance(row["candidate_b"]["content"], str)
                    self.assertGreater(len(row["candidate_a"]["content"].strip()), 0)
                    self.assertGreater(len(row["candidate_b"]["content"].strip()), 0)
                    self.assertIsInstance(row["gold_reason"], str)
                    self.assertGreater(len(row["gold_reason"]), 20)

    def test_each_new_seed_family_has_multiple_failure_types(self) -> None:
        for family, (path, _) in SEED_FILES.items():
            with self.subTest(family=family):
                rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
                failure_types = {row["failure_type"] for row in rows}
                self.assertGreaterEqual(len(failure_types), 3)

    def test_each_new_seed_family_uses_both_candidate_positions(self) -> None:
        for family, (path, _) in SEED_FILES.items():
            with self.subTest(family=family):
                rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
                gold_positions = {row["gold"] for row in rows}
                self.assertEqual(gold_positions, {"candidate_a", "candidate_b"})


if __name__ == "__main__":
    unittest.main()

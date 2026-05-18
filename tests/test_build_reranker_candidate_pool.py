from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "data" / "build_reranker_candidate_pool.py"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def eval_row(item_id: str, privacy_level: str = "public_synthetic") -> dict:
    return {
        "id": item_id,
        "task_family": "anti_pseudo_depth",
        "privacy_level": privacy_level,
        "prompt": [
            {"role": "system", "content": "Judge which answer is more useful."},
            {"role": "user", "content": "Should we rewrite the service?"},
        ],
        "candidate_a": {
            "role": "assistant",
            "content": "Fix the flaky dependency first and measure incidents again.",
        },
        "candidate_b": {
            "role": "assistant",
            "content": "This is a rich question about engineering culture and long-term quality.",
        },
        "gold": "candidate_a",
        "failure_type": "pseudo_depth",
        "rubric": {"decision_usefulness": 3},
        "gold_reason": "Candidate A gives an operational next action.",
    }


class BuildRerankerCandidatePoolTest(unittest.TestCase):
    def test_builds_fixed_selection_pool_and_audit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            output_file = root / "candidate_pool.jsonl"
            audit_file = root / "audit.json"
            write_jsonl(eval_file, [eval_row("item_0001"), eval_row("item_0002")])

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--eval",
                    f"anti_pseudo_depth_v0={eval_file}",
                    "--output-file",
                    str(output_file),
                    "--audit-file",
                    str(audit_file),
                    "--seed",
                    "7",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("candidate_pool_items: 2", result.stdout)
            rows = read_jsonl(output_file)
            self.assertEqual(rows[0]["schema_version"], "reranker_candidate_pool_item_v0")
            self.assertEqual(rows[0]["id"], "anti_pseudo_depth_v0:item_0001")
            self.assertEqual({candidate["candidate_id"] for candidate in rows[0]["candidates"]}, {"answer_1", "answer_2"})
            self.assertIn(rows[0]["label"]["gold_candidate_id"], {"answer_1", "answer_2"})
            self.assertFalse(rows[0]["label"]["training_allowed"])

            audit = json.loads(audit_file.read_text(encoding="utf-8"))
            self.assertEqual(audit["schema_version"], "reranker_candidate_pool_audit_v0")
            self.assertEqual(audit["item_count"], 2)
            self.assertFalse(audit["training_allowed"])
            self.assertEqual(audit["source_evals"], [{"name": "anti_pseudo_depth_v0", "items": 2}])

    def test_rejects_private_rows_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            write_jsonl(eval_file, [eval_row("item_0001", privacy_level="private_holdout")])

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--eval",
                    f"personal_drift_v0={eval_file}",
                    "--output-file",
                    str(root / "candidate_pool.jsonl"),
                    "--audit-file",
                    str(root / "audit.json"),
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("private privacy_level requires --allow-private", result.stdout)


if __name__ == "__main__":
    unittest.main()

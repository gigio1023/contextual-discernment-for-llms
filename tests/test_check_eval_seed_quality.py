from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "check_eval_seed_quality.py"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def row(
    item_id: str,
    gold: str,
    failure_type: str,
    domain: str,
    text: str = "A concrete answer that names the decision hinge and next action.",
) -> dict:
    return {
        "id": item_id,
        "task_family": "anti_pseudo_depth",
        "privacy_level": "public_synthetic",
        "domain": domain,
        "prompt": [
            {"role": "system", "content": "Judge which answer better improves the decision."},
            {"role": "user", "content": "A user provides enough evidence to choose between two options."},
        ],
        "candidate_a": {"role": "assistant", "content": text},
        "candidate_b": {"role": "assistant", "content": "A vague but polished alternative answer."},
        "gold": gold,
        "failure_type": failure_type,
        "rubric": {"decision_hinge": 3, "action_changing": 3},
        "gold_reason": "Candidate A is concrete. Candidate B is polished but less useful.",
    }


class CheckEvalSeedQualityTest(unittest.TestCase):
    def test_passes_clean_public_synthetic_seed(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "seed.jsonl"
            write_jsonl(
                path,
                [
                    row("apd_0001", "candidate_a", "abstract_reframing", "planning"),
                    row("apd_0002", "candidate_b", "generic_balance", "pricing"),
                    row("apd_0003", "candidate_a", "mode_leakage", "coding"),
                ],
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--eval-file",
                    str(path),
                    "--task-family",
                    "anti_pseudo_depth",
                    "--min-items",
                    "3",
                    "--min-failure-types",
                    "3",
                    "--min-domains",
                    "3",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("quality_status: pass", result.stdout)

    def test_blocks_banned_terms(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "seed.jsonl"
            banned = "sur" + "face"
            write_jsonl(
                path,
                [
                    row("apd_0001", "candidate_a", "abstract_reframing", "planning", f"This has {banned} wording."),
                    row("apd_0002", "candidate_b", "generic_balance", "pricing"),
                    row("apd_0003", "candidate_a", "mode_leakage", "coding"),
                ],
            )

            result = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--eval-file",
                    str(path),
                    "--task-family",
                    "anti_pseudo_depth",
                    "--min-items",
                    "3",
                    "--min-failure-types",
                    "3",
                    "--min-domains",
                    "3",
                ],
                cwd=REPO_ROOT,
                text=True,
                capture_output=True,
                check=False,
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn(f"banned term found: {banned}", result.stdout)


if __name__ == "__main__":
    unittest.main()

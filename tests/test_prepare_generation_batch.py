from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "prepare_generation_batch.py"
SEED_FILE = REPO_ROOT / "data" / "evals" / "anti_pseudo_depth_v0" / "public_synthetic_seed.jsonl"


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


class PrepareGenerationBatchTest(unittest.TestCase):
    def test_prepare_a0_generation_batch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_file = Path(tmp_dir) / "a0.jsonl"
            result = run_script(
                "--eval-file",
                str(SEED_FILE),
                "--output-file",
                str(output_file),
                "--arm",
                "a0",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            rows = read_jsonl(output_file)
            self.assertEqual(len(rows), 20)
            self.assertEqual(rows[0]["arm"], "a0")
            self.assertIn("messages", rows[0])
            self.assertNotIn("candidate_a", rows[0])
            self.assertNotIn("gold", rows[0])
            self.assertIn("Answer the user's decision question", rows[0]["messages"][0]["content"])

    def test_prepare_a2_generation_batch_adds_scaffold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_file = Path(tmp_dir) / "a2.jsonl"
            result = run_script(
                "--eval-file",
                str(SEED_FILE),
                "--output-file",
                str(output_file),
                "--arm",
                "a2",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            rows = read_jsonl(output_file)
            system_message = rows[0]["messages"][0]["content"]
            self.assertEqual(rows[0]["arm"], "a2")
            self.assertIn("decision hinge", system_message)
            self.assertIn("pseudo-depth", system_message)
            self.assertIn("missing information", system_message)

    def test_prepare_a1a_generation_batch_adds_self_context_expansion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_file = Path(tmp_dir) / "a1a.jsonl"
            result = run_script(
                "--eval-file",
                str(SEED_FILE),
                "--output-file",
                str(output_file),
                "--arm",
                "a1a",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            rows = read_jsonl(output_file)
            system_message = rows[0]["messages"][0]["content"]
            self.assertEqual(rows[0]["arm"], "a1a")
            self.assertIn("self-reasoned context expansion", system_message)
            self.assertIn("without external tools", system_message)
            self.assertNotIn("candidate_a", json.dumps(rows[0]))
            self.assertNotIn("gold_reason", json.dumps(rows[0]))

    def test_rejects_unknown_arm(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_file = Path(tmp_dir) / "bad.jsonl"
            result = run_script(
                "--eval-file",
                str(SEED_FILE),
                "--output-file",
                str(output_file),
                "--arm",
                "a9",
            )

            self.assertEqual(result.returncode, 2)
            self.assertIn("invalid choice", result.stderr)


if __name__ == "__main__":
    unittest.main()

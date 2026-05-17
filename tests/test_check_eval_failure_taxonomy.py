from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "check_eval_failure_taxonomy.py"
TAXONOMY = REPO_ROOT / "configs" / "eval_taxonomies" / "anti_pseudo_depth_v0.json"
ANTI_PSEUDO_DEPTH_SEED = (
    REPO_ROOT / "data" / "evals" / "anti_pseudo_depth_v0" / "public_synthetic_seed.jsonl"
)


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


class CheckEvalFailureTaxonomyTest(unittest.TestCase):
    def test_anti_pseudo_depth_seed_matches_taxonomy(self) -> None:
        result = run_script("--taxonomy", str(TAXONOMY), "--eval-file", str(ANTI_PSEUDO_DEPTH_SEED))

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("taxonomy_status: pass", result.stdout)
        self.assertIn("items: 20", result.stdout)

    def test_unknown_failure_type_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            eval_file = Path(tmp_dir) / "bad_eval.jsonl"
            write_jsonl(
                eval_file,
                [
                    {
                        "id": "bad_0001",
                        "task_family": "anti_pseudo_depth",
                        "failure_type": "unknown_failure",
                    }
                ],
            )

            result = run_script("--taxonomy", str(TAXONOMY), "--eval-file", str(eval_file))

            self.assertEqual(result.returncode, 1)
            self.assertIn("unsupported failure_type unknown_failure", result.stdout)


if __name__ == "__main__":
    unittest.main()

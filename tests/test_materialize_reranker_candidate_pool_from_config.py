from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "data" / "materialize_reranker_candidate_pool_from_config.py"


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


def eval_row(item_id: str) -> dict:
    return {
        "id": item_id,
        "task_family": "anti_pseudo_depth",
        "privacy_level": "public_synthetic",
        "prompt": [{"role": "user", "content": "Which answer is more useful?"}],
        "candidate_a": {"role": "assistant", "content": "Ship the narrow fix and measure incidents."},
        "candidate_b": {"role": "assistant", "content": "Consider the broader tradeoff landscape."},
        "gold": "candidate_a",
        "failure_type": "pseudo_depth",
    }


class MaterializeRerankerCandidatePoolFromConfigTest(unittest.TestCase):
    def test_materializes_eval_pool_from_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            eval_file = root / "eval.jsonl"
            config_file = root / "config.json"
            output_file = root / "pool.jsonl"
            audit_file = root / "audit.json"
            write_jsonl(eval_file, [eval_row("item_0001")])
            write_json(
                config_file,
                {
                    "schema_version": "reranker_candidate_pool_config_v0",
                    "training_data": False,
                    "split": "eval_candidate_pool",
                    "candidate_order_seed": 11,
                    "evals": [{"name": "anti_pseudo_depth_v0", "eval_file": str(eval_file)}],
                },
            )

            result = run_script(
                "--config",
                str(config_file),
                "--output-file",
                str(output_file),
                "--audit-file",
                str(audit_file),
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            rows = [json.loads(line) for line in output_file.read_text(encoding="utf-8").splitlines()]
            self.assertEqual(rows[0]["schema_version"], "reranker_candidate_pool_item_v0")
            self.assertEqual(rows[0]["id"], "anti_pseudo_depth_v0:item_0001")
            self.assertFalse(rows[0]["label"]["training_allowed"])
            audit = json.loads(audit_file.read_text(encoding="utf-8"))
            self.assertEqual(audit["item_count"], 1)

    def test_rejects_training_data_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            config_file = root / "config.json"
            write_json(
                config_file,
                {
                    "schema_version": "reranker_candidate_pool_config_v0",
                    "training_data": True,
                    "split": "eval_candidate_pool",
                    "evals": [],
                },
            )

            result = run_script(
                "--config",
                str(config_file),
                "--output-file",
                str(root / "pool.jsonl"),
                "--audit-file",
                str(root / "audit.json"),
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("training_data to false", result.stdout)


if __name__ == "__main__":
    unittest.main()

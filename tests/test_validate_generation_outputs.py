from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "validate_generation_outputs.py"


def write_jsonl(path: Path, rows: list[dict]) -> None:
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


def batch_rows(arm: str = "a0") -> list[dict]:
    return [
        {
            "id": "item_0001",
            "arm": arm,
            "messages": [{"role": "user", "content": "Prompt 1"}],
        },
        {
            "id": "item_0002",
            "arm": arm,
            "messages": [{"role": "user", "content": "Prompt 2"}],
        },
        {
            "id": "item_0003",
            "arm": arm,
            "messages": [{"role": "user", "content": "Prompt 3"}],
        },
    ]


class ValidateGenerationOutputsTest(unittest.TestCase):
    def test_validates_and_normalizes_supported_response_shapes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "batch.jsonl"
            generations = root / "generations.jsonl"
            normalized = root / "normalized.jsonl"
            write_jsonl(batch, batch_rows("a0"))
            write_jsonl(
                generations,
                [
                    {"id": "item_0001", "arm": "a0", "response": "Response one."},
                    {"id": "item_0002", "arm": "a0", "content": "Response two."},
                    {
                        "id": "item_0003",
                        "arm": "a0",
                        "completion": [{"role": "assistant", "content": "Response three."}],
                    },
                ],
            )

            result = run_script(
                "--batch-file",
                str(batch),
                "--generations",
                str(generations),
                "--normalized-output",
                str(normalized),
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("generated_items: 3", result.stdout)
            self.assertIn("arm: a0", result.stdout)
            normalized_rows = read_jsonl(normalized)
            self.assertEqual(
                normalized_rows,
                [
                    {"id": "item_0001", "arm": "a0", "response": "Response one."},
                    {"id": "item_0002", "arm": "a0", "response": "Response two."},
                    {"id": "item_0003", "arm": "a0", "response": "Response three."},
                ],
            )

    def test_rejects_missing_and_extra_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "batch.jsonl"
            generations = root / "generations.jsonl"
            write_jsonl(batch, batch_rows("a2"))
            write_jsonl(
                generations,
                [
                    {"id": "item_0001", "arm": "a2", "response": "One."},
                    {"id": "item_extra", "arm": "a2", "response": "Extra."},
                ],
            )

            result = run_script("--batch-file", str(batch), "--generations", str(generations))

            self.assertEqual(result.returncode, 1)
            self.assertIn("missing_generations: 2", result.stdout)
            self.assertIn("extra_generations: 1", result.stdout)

    def test_rejects_arm_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "batch.jsonl"
            generations = root / "generations.jsonl"
            write_jsonl(batch, batch_rows("a0"))
            write_jsonl(
                generations,
                [
                    {"id": "item_0001", "arm": "a0", "response": "One."},
                    {"id": "item_0002", "arm": "a2", "response": "Two."},
                    {"id": "item_0003", "arm": "a0", "response": "Three."},
                ],
            )

            result = run_script("--batch-file", str(batch), "--generations", str(generations))

            self.assertEqual(result.returncode, 1)
            self.assertIn("arm_mismatches: 1", result.stdout)
            self.assertIn("item_0002", result.stdout)

    def test_rejects_empty_response(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            batch = root / "batch.jsonl"
            generations = root / "generations.jsonl"
            write_jsonl(batch, batch_rows("a0")[:1])
            write_jsonl(generations, [{"id": "item_0001", "arm": "a0", "response": ""}])

            result = run_script("--batch-file", str(batch), "--generations", str(generations))

            self.assertEqual(result.returncode, 1)
            self.assertIn("generation row missing response content", result.stdout)


if __name__ == "__main__":
    unittest.main()

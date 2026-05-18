import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "data" / "validate_training_jsonl.py"
SFT_SAMPLE = (
    REPO_ROOT
    / "data"
    / "processed"
    / "public_synthetic"
    / "contextual_discernment_sft_sample.jsonl"
)
PREFERENCE_SAMPLE = (
    REPO_ROOT
    / "data"
    / "processed"
    / "public_synthetic"
    / "contextual_discernment_preference_sample.jsonl"
)


def run_validator(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")


class ValidateTrainingJsonlTests(unittest.TestCase):
    def test_validates_public_sft_sample(self) -> None:
        result = run_validator("--format", "sft", str(SFT_SAMPLE))

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("validated_rows: 5", result.stdout)
        self.assertIn("format: sft", result.stdout)

    def test_validates_public_preference_sample(self) -> None:
        result = run_validator("--format", "preference", str(PREFERENCE_SAMPLE))

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("validated_rows: 5", result.stdout)
        self.assertIn("format: preference", result.stdout)

    def test_auto_detects_sft_and_preference_files(self) -> None:
        sft_result = run_validator(str(SFT_SAMPLE))
        pref_result = run_validator(str(PREFERENCE_SAMPLE))

        self.assertEqual(sft_result.returncode, 0, sft_result.stdout)
        self.assertIn("format: sft", sft_result.stdout)
        self.assertEqual(pref_result.returncode, 0, pref_result.stdout)
        self.assertIn("format: preference", pref_result.stdout)

    def test_rejects_private_rows_by_default(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "private.jsonl"
            write_jsonl(
                path,
                [
                    {
                        "id": "sft_private_0001",
                        "task_family": "brain_insight",
                        "privacy_level": "private_seeded",
                        "split": "train_sample",
                        "prompt": [{"role": "user", "content": "Question"}],
                        "completion": [{"role": "assistant", "content": "Answer"}],
                        "rubric_tags": ["grounding"],
                        "source_notes": "Private local row.",
                    }
                ],
            )

            result = run_validator("--format", "sft", str(path))

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("private privacy_level is not allowed", result.stdout)

    def test_allows_private_rows_when_explicitly_requested(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "private.jsonl"
            write_jsonl(
                path,
                [
                    {
                        "id": "sft_private_0001",
                        "task_family": "brain_insight",
                        "privacy_level": "private_seeded",
                        "split": "private_local",
                        "prompt": [{"role": "user", "content": "Question"}],
                        "completion": [{"role": "assistant", "content": "Answer"}],
                        "rubric_tags": ["grounding"],
                        "source_notes": "Private local row.",
                    }
                ],
            )

            result = run_validator("--format", "sft", "--allow-private", str(path))

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("privacy_levels:", result.stdout)
        self.assertIn("private_seeded=1", result.stdout)

    def test_rejects_duplicate_ids(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "duplicates.jsonl"
            row = {
                "id": "pref_duplicate",
                "task_family": "anti_pseudo_depth",
                "privacy_level": "public_synthetic",
                "split": "train_sample",
                "prompt": [{"role": "user", "content": "Question"}],
                "chosen": [{"role": "assistant", "content": "Better"}],
                "rejected": [{"role": "assistant", "content": "Worse"}],
                "preference_reason": "Chosen is more grounded.",
                "rubric_tags": ["anti_pseudo_depth"],
            }
            write_jsonl(path, [row, row])

            result = run_validator("--format", "preference", str(path))

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate id pref_duplicate", result.stdout)

    def test_rejects_missing_assistant_completion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "bad_sft.jsonl"
            write_jsonl(
                path,
                [
                    {
                        "id": "sft_bad_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "split": "train_sample",
                        "prompt": [{"role": "user", "content": "Question"}],
                        "completion": [{"role": "user", "content": "Not an assistant answer"}],
                        "rubric_tags": ["anti_pseudo_depth"],
                        "source_notes": "Synthetic row.",
                    }
                ],
            )

            result = run_validator("--format", "sft", str(path))

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("completion message 1 must use role assistant", result.stdout)


if __name__ == "__main__":
    unittest.main()

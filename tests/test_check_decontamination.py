import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "data" / "check_decontamination.py"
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
APD_EVAL = (
    REPO_ROOT
    / "data"
    / "evals"
    / "anti_pseudo_depth_v0"
    / "public_synthetic_seed.jsonl"
)


def run_checker(*args: str) -> subprocess.CompletedProcess[str]:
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


def sft_row(item_id: str, user_content: str, assistant_content: str = "A safe answer.") -> dict:
    return {
        "id": item_id,
        "task_family": "anti_pseudo_depth",
        "privacy_level": "public_synthetic",
        "split": "train_sample",
        "prompt": [{"role": "user", "content": user_content}],
        "completion": [{"role": "assistant", "content": assistant_content}],
        "rubric_tags": ["anti_pseudo_depth"],
        "source_notes": "Synthetic test row.",
    }


class CheckDecontaminationTests(unittest.TestCase):
    def test_public_samples_do_not_overlap_eval_seed_at_default_thresholds(self) -> None:
        result = run_checker(
            "--train-file",
            str(SFT_SAMPLE),
            "--train-file",
            str(PREFERENCE_SAMPLE),
            "--eval-file",
            str(APD_EVAL),
        )

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("matches: 0", result.stdout)
        self.assertIn("status: pass", result.stdout)

    def test_exact_eval_prompt_copy_fails(self) -> None:
        eval_row = json.loads(APD_EVAL.read_text(encoding="utf-8").splitlines()[0])
        copied_prompt = eval_row["prompt"][1]["content"]

        with tempfile.TemporaryDirectory() as tmp_dir:
            train_file = Path(tmp_dir) / "train.jsonl"
            write_jsonl(train_file, [sft_row("sft_leak_0001", copied_prompt)])

            result = run_checker(
                "--train-file",
                str(train_file),
                "--eval-file",
                str(APD_EVAL),
            )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("matches: 1", result.stdout)
        self.assertIn("exact", result.stdout)
        self.assertIn("sft_leak_0001", result.stdout)
        self.assertIn("apd_0001", result.stdout)

    def test_near_duplicate_eval_prompt_fails_on_token_overlap(self) -> None:
        near_duplicate = (
            "A small internal dashboard has twelve weekly users, but only two users say it "
            "changes their decisions. It takes half a day per week to maintain. The team "
            "has a deadline for a customer facing reliability project in six weeks. Should "
            "we keep improving this dashboard now?"
        )

        with tempfile.TemporaryDirectory() as tmp_dir:
            train_file = Path(tmp_dir) / "train.jsonl"
            write_jsonl(train_file, [sft_row("sft_near_0001", near_duplicate)])

            result = run_checker(
                "--train-file",
                str(train_file),
                "--eval-file",
                str(APD_EVAL),
            )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("matches: 1", result.stdout)
        self.assertIn("token_overlap", result.stdout)

    def test_eval_candidate_copy_in_preference_answer_fails(self) -> None:
        eval_row = json.loads(APD_EVAL.read_text(encoding="utf-8").splitlines()[0])
        copied_candidate = eval_row["candidate_a"]["content"]

        with tempfile.TemporaryDirectory() as tmp_dir:
            train_file = Path(tmp_dir) / "preference.jsonl"
            write_jsonl(
                train_file,
                [
                    {
                        "id": "pref_leak_0001",
                        "task_family": "anti_pseudo_depth",
                        "privacy_level": "public_synthetic",
                        "split": "train_sample",
                        "prompt": [{"role": "user", "content": "Which answer is better?"}],
                        "chosen": [{"role": "assistant", "content": copied_candidate}],
                        "rejected": [{"role": "assistant", "content": "A weaker answer."}],
                        "preference_reason": "Chosen is more grounded.",
                        "rubric_tags": ["anti_pseudo_depth"],
                    }
                ],
            )

            result = run_checker(
                "--train-file",
                str(train_file),
                "--eval-file",
                str(APD_EVAL),
            )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("pref_leak_0001", result.stdout)
        self.assertIn("candidate_a.content", result.stdout)

    def test_report_file_contains_match_details(self) -> None:
        eval_row = json.loads(APD_EVAL.read_text(encoding="utf-8").splitlines()[0])
        copied_prompt = eval_row["prompt"][1]["content"]

        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            train_file = root / "train.jsonl"
            report_file = root / "report.json"
            write_jsonl(train_file, [sft_row("sft_leak_0001", copied_prompt)])

            result = run_checker(
                "--train-file",
                str(train_file),
                "--eval-file",
                str(APD_EVAL),
                "--report-file",
                str(report_file),
                "--warn-only",
            )

            report = json.loads(report_file.read_text(encoding="utf-8"))

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(report["schema_version"], "decontamination_report_v0")
        self.assertEqual(report["match_count"], 1)
        self.assertEqual(report["matches"][0]["train_id"], "sft_leak_0001")
        self.assertEqual(report["matches"][0]["eval_id"], "apd_0001")
        self.assertIn("normalized_overlap", report["matches"][0])


if __name__ == "__main__":
    unittest.main()

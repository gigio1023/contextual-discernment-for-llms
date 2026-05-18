import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "data" / "check_semantic_overlap.py"
SFT_SAMPLE = (
    REPO_ROOT
    / "data"
    / "processed"
    / "public_synthetic"
    / "contextual_discernment_sft_sample.jsonl"
)
APD_EVAL = (
    REPO_ROOT
    / "data"
    / "evals"
    / "anti_pseudo_depth_v0"
    / "public_synthetic_seed.jsonl"
)


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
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


def embedding_row(segment_id: str, source: str, item_id: str, vector: list[float]) -> dict:
    return {
        "segment_id": segment_id,
        "source": source,
        "file": f"{source}.jsonl",
        "line_number": 1,
        "item_id": item_id,
        "field_path": "prompt[0].content",
        "text": f"{source} text",
        "embedding": vector,
    }


class CheckSemanticOverlapTests(unittest.TestCase):
    def test_prepare_writes_train_and_eval_segments(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_file = Path(tmp_dir) / "segments.jsonl"

            result = run_script(
                "prepare",
                "--train-file",
                str(SFT_SAMPLE),
                "--eval-file",
                str(APD_EVAL),
                "--output-file",
                str(output_file),
            )

            rows = [
                json.loads(line)
                for line in output_file.read_text(encoding="utf-8").splitlines()
                if line
            ]

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertGreater(len(rows), 0)
        self.assertIn("source", rows[0])
        self.assertIn("segment_id", rows[0])
        self.assertEqual({"train", "eval"}, {row["source"] for row in rows})
        self.assertIn("wrote_segments:", result.stdout)

    def test_check_passes_when_embeddings_are_dissimilar(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            embedding_file = Path(tmp_dir) / "embeddings.jsonl"
            write_jsonl(
                embedding_file,
                [
                    embedding_row("train:1", "train", "sft_clean_0001", [1.0, 0.0]),
                    embedding_row("eval:1", "eval", "eval_clean_0001", [0.0, 1.0]),
                ],
            )

            result = run_script("check", "--embedding-file", str(embedding_file))

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("matches: 0", result.stdout)
        self.assertIn("status: pass", result.stdout)

    def test_check_fails_on_high_cosine_similarity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            embedding_file = Path(tmp_dir) / "embeddings.jsonl"
            write_jsonl(
                embedding_file,
                [
                    embedding_row("train:1", "train", "sft_near_0001", [1.0, 0.0]),
                    embedding_row("eval:1", "eval", "apd_0001", [0.99, 0.01]),
                ],
            )

            result = run_script("check", "--embedding-file", str(embedding_file))

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("matches: 1", result.stdout)
        self.assertIn("sft_near_0001", result.stdout)
        self.assertIn("apd_0001", result.stdout)
        self.assertIn("cosine", result.stdout)

    def test_check_rejects_missing_embedding(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            embedding_file = Path(tmp_dir) / "embeddings.jsonl"
            write_jsonl(
                embedding_file,
                [
                    {
                        "segment_id": "train:1",
                        "source": "train",
                        "item_id": "sft_bad_0001",
                    }
                ],
            )

            result = run_script("check", "--embedding-file", str(embedding_file))

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("embedding must be a non-empty numeric list", result.stdout)

    def test_report_file_contains_semantic_match_details(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            embedding_file = root / "embeddings.jsonl"
            report_file = root / "semantic_report.json"
            write_jsonl(
                embedding_file,
                [
                    embedding_row("train:1", "train", "sft_near_0001", [1.0, 0.0]),
                    embedding_row("eval:1", "eval", "apd_0001", [0.99, 0.01]),
                ],
            )

            result = run_script(
                "check",
                "--embedding-file",
                str(embedding_file),
                "--report-file",
                str(report_file),
                "--warn-only",
            )

            report = json.loads(report_file.read_text(encoding="utf-8"))

        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(report["schema_version"], "semantic_overlap_report_v0")
        self.assertEqual(report["match_count"], 1)
        self.assertEqual(report["matches"][0]["train_id"], "sft_near_0001")
        self.assertEqual(report["matches"][0]["eval_id"], "apd_0001")
        self.assertGreater(report["matches"][0]["cosine"], 0.99)


if __name__ == "__main__":
    unittest.main()

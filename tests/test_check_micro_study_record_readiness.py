from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "evals" / "check_micro_study_record_readiness.py"
CONFIG = REPO_ROOT / "configs" / "no_weight_baseline_v0" / "anti_pseudo_depth_micro_study.json"


def run_script(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        cwd=REPO_ROOT,
        text=True,
        capture_output=True,
        check=False,
    )


READY_RECORD = """# No-Weight Micro-Study Run

Date: 2026-05-16
Run id: real-run
Hypothesis: H1
Model: Qwen/Qwen2.5-Coder-32B-Instruct
Provider: hf-inference-providers
Eval file: data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
Item count: 20
Arms: A0, A2, A3
Promotion rule: This micro-study can justify a larger no-weight eval run, but cannot justify adapter or reranker training by itself.

## Aggregate Results

| Arm | Metric | Value | Count |
|-----|--------|------:|------:|
| A0 | generated preferred over reference | 0.400 | 8/20 |
| A2 | generated preferred over reference | 0.650 | 13/20 |
| A3 | fixed-candidate accuracy | 0.750 | 15/20 |

## Miss Review

| Item id | Arm | Observed result | Failure code | Short rationale | Next edit |
|---------|-----|-----------------|--------------|-----------------|-----------|
| apd_0010 | A3 | selected candidate_b, gold candidate_a | missing_hinge | The judge missed the deciding constraint. | Add hinge-specific examples. |

## Critique

Methodological risk: Single 20-item run can only guide the next diagnostic step.
Theoretical risk: Improvement may reflect style preference rather than contextual discernment.
Practical risk: Provider behavior may drift, so record model and endpoint.
Statistical risk: Report item-level outcomes; do not make effect-size claims.
Reviewer risk: A reviewer could object that public-synthetic rows are too small and hand-authored.

## Decision

Decision category: expand public-synthetic eval
Decision branch: expand public-synthetic eval
Next action: Expand Anti-Pseudo-Depth Bench to 100 public-synthetic items.
Reason: Errors cluster around missing decision hinges after scaffold improvement.
Do not do: train adapter from this study, train reranker from this study, update model weights, export private traces.

## Artifact Links

- Report: `experiments/no_weight_baseline_v0/real-run/report.json`
- Manifest: `experiments/no_weight_baseline_v0/real-run/manifest.json`
"""


class CheckMicroStudyRecordReadinessTest(unittest.TestCase):
    def test_ready_record_passes_and_writes_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            record = root / "study-record.md"
            output = root / "readiness.json"
            record.write_text(READY_RECORD, encoding="utf-8")

            result = run_script("--record", str(record), "--output-file", str(output))

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "ready")
            self.assertEqual(report["blockers"], [])
            self.assertEqual(report["aggregate_rows"], 3)
            self.assertEqual(report["miss_review_rows"], 1)
            self.assertEqual(report["metadata"]["hypothesis"], "H1")
            self.assertEqual(report["metadata_policy"]["required_arms"], ["A0", "A2", "A3"])
            self.assertEqual(
                report["record_sha256"],
                hashlib.sha256(READY_RECORD.encode("utf-8")).hexdigest(),
            )

    def test_ready_record_passes_configured_decision_policy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            record = root / "study-record.md"
            output = root / "readiness.json"
            record.write_text(READY_RECORD, encoding="utf-8")

            result = run_script(
                "--record",
                str(record),
                "--config",
                str(CONFIG),
                "--output-file",
                str(output),
            )

            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "ready")
            self.assertEqual(report["decision_policy"]["decision_category"], "expand public-synthetic eval")
            self.assertEqual(report["decision_policy"]["decision_branch"], "expand public-synthetic eval")

    def test_configured_policy_rejects_unknown_decision_category(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            record = Path(tmp_dir) / "study-record.md"
            record.write_text(
                READY_RECORD.replace(
                    "Decision category: expand public-synthetic eval",
                    "Decision category: train reranker",
                ),
                encoding="utf-8",
            )

            result = run_script("--record", str(record), "--config", str(CONFIG))

            self.assertEqual(result.returncode, 1)
            self.assertIn("decision category must match one configured allowed outcome", result.stdout)

    def test_configured_policy_requires_all_disallowed_outcomes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            record = Path(tmp_dir) / "study-record.md"
            record.write_text(
                READY_RECORD.replace(
                    "train adapter from this study, train reranker from this study, update model weights, export private traces",
                    "train adapter from this study",
                ),
                encoding="utf-8",
            )

            result = run_script("--record", str(record), "--config", str(CONFIG))

            self.assertEqual(result.returncode, 1)
            self.assertIn("Do not do field must include every configured disallowed outcome", result.stdout)

    def test_decision_branch_must_match_decision_category(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            record = Path(tmp_dir) / "study-record.md"
            record.write_text(
                READY_RECORD.replace(
                    "Decision branch: expand public-synthetic eval",
                    "Decision branch: revise no-weight scaffold",
                ),
                encoding="utf-8",
            )

            result = run_script("--record", str(record), "--config", str(CONFIG))

            self.assertEqual(result.returncode, 1)
            self.assertIn("decision branch must match Decision category", result.stdout)

    def test_metadata_requires_arms_and_promotion_rule(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            record = Path(tmp_dir) / "study-record.md"
            record.write_text(
                READY_RECORD.replace(
                    "Arms: A0, A2, A3",
                    "Arms: A0, A2",
                ).replace(
                    "Promotion rule: This micro-study can justify a larger no-weight eval run, but cannot justify adapter or reranker training by itself.",
                    "Promotion rule: This run supports the next training step.",
                ),
                encoding="utf-8",
            )

            result = run_script("--record", str(record))

            self.assertEqual(result.returncode, 1)
            self.assertIn("metadata Arms must include A0, A2, and A3", result.stdout)
            self.assertIn("metadata Promotion rule must say this study cannot justify adapter or reranker training", result.stdout)

    def test_configured_metadata_must_match_micro_study_policy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            record = Path(tmp_dir) / "study-record.md"
            record.write_text(
                READY_RECORD.replace("Item count: 20", "Item count: 19"),
                encoding="utf-8",
            )

            result = run_script("--record", str(record), "--config", str(CONFIG))

            self.assertEqual(result.returncode, 1)
            self.assertIn("metadata Item count must be 20", result.stdout)

    def test_todo_record_is_not_ready(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            record = Path(tmp_dir) / "study-record.md"
            record.write_text(READY_RECORD.replace("missing_hinge", "TODO"), encoding="utf-8")

            result = run_script("--record", str(record))

            self.assertEqual(result.returncode, 1)
            self.assertIn("readiness_status: not_ready", result.stdout)
            self.assertIn("record still contains TODO markers", result.stdout)


if __name__ == "__main__":
    unittest.main()

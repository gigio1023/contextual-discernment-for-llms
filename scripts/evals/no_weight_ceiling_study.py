#!/usr/bin/env python
"""Prepare the no-weight ceiling mini-study package."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from a2k_mini_study import prepare_generation as prepare_a2k_generation
from check_prompt_contract import build_report as build_prompt_contract_report
from prepare_generation_batch import prepare as prepare_generation_batch
from prepare_pairwise_judge_batch import prepare as prepare_pairwise_judge_batch


DEFAULT_EVALS = [
    "anti_pseudo_depth_v0=data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl",
    "brain_insight_v0=data/evals/brain_insight_v0/public_synthetic_seed.jsonl",
    "counterframe_anti_sycophancy_v0=data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl",
]
DEFAULT_BASELINE_RUN = (
    "experiments/no_weight_baseline_v0/"
    "anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z"
)
GENERATION_ARMS = ("a0", "a1a", "a2")
ALL_STUDY_ARMS = ("A0", "A1a", "A2", "A2-k", "A3")


def utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_number}: row must be a JSON object")
            rows.append(row)
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def parse_eval_spec(spec: str) -> tuple[str, Path]:
    if "=" not in spec:
        raise ValueError(f"{spec}: expected NAME=PATH")
    name, path_text = spec.split("=", 1)
    name = name.strip()
    path = Path(path_text.strip())
    if not name:
        raise ValueError(f"{spec}: eval name is empty")
    if not path.exists():
        raise ValueError(f"{spec}: eval file does not exist")
    return name, path


def relative(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return str(path)


def local_runtime_status() -> dict[str, Any]:
    nvidia_smi = shutil.which("nvidia-smi")
    nvidia_probe: dict[str, Any] = {"available": bool(nvidia_smi)}
    if nvidia_smi:
        result = subprocess.run(
            [nvidia_smi, "--query-gpu=name,memory.total", "--format=csv,noheader"],
            text=True,
            capture_output=True,
            check=False,
        )
        nvidia_probe.update(
            {
                "returncode": result.returncode,
                "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip(),
            }
        )

    try:
        import torch  # type: ignore[import-not-found]

        torch_probe = {
            "importable": True,
            "version": getattr(torch, "__version__", None),
            "cuda_available": bool(torch.cuda.is_available()),
            "cuda_device_count": int(torch.cuda.device_count()) if torch.cuda.is_available() else 0,
        }
    except Exception as exc:  # pragma: no cover - records local runtime reality.
        torch_probe = {"importable": False, "error": repr(exc)}

    return {
        "checked_at": utc_now(),
        "nvidia_smi": nvidia_probe,
        "torch": torch_probe,
        "env": {
            "HF_TOKEN_present": bool(os.environ.get("HF_TOKEN")),
            "OPENAI_API_KEY_present": bool(os.environ.get("OPENAI_API_KEY")),
        },
    }


def eval_item_count(eval_file: Path) -> int:
    return len(read_jsonl(eval_file))


def arm_generation_command(batch_file: str, output_file: str, temperature: str) -> list[str]:
    return [
        "uv",
        "run",
        "--no-sync",
        "python",
        "scripts/evals/run_transformers_chat_batch.py",
        "--batch-file",
        batch_file,
        "--output-file",
        output_file,
        "--mode",
        "generation",
        "--model",
        "Qwen/Qwen2.5-Coder-7B-Instruct",
        "--max-new-tokens",
        "256",
        "--temperature",
        temperature,
        "--torch-dtype",
        "float16",
        "--load-in-4bit",
        "--overwrite",
    ]


def judge_command(batch_file: str, output_file: str) -> list[str]:
    return [
        "uv",
        "run",
        "--no-sync",
        "python",
        "scripts/evals/run_transformers_chat_batch.py",
        "--batch-file",
        batch_file,
        "--output-file",
        output_file,
        "--mode",
        "judge",
        "--model",
        "Qwen/Qwen2.5-Coder-7B-Instruct",
        "--max-new-tokens",
        "128",
        "--temperature",
        "0",
        "--torch-dtype",
        "float16",
        "--load-in-4bit",
        "--overwrite",
    ]


def build_exact_next_commands(manifest: dict[str, Any]) -> list[list[str]]:
    commands: list[list[str]] = []
    for eval_entry in manifest["evals"]:
        eval_file = eval_entry["eval_file"]
        artifacts = eval_entry["artifacts"]
        expected = eval_entry["expected_outputs"]
        for arm in GENERATION_ARMS:
            commands.append(
                arm_generation_command(
                    artifacts[f"{arm}_generation_batch"],
                    expected[f"{arm}_generations_raw"],
                    "0",
                )
            )
            commands.append(
                [
                    "uv",
                    "run",
                    "--no-sync",
                    "python",
                    "scripts/evals/validate_generation_outputs.py",
                    "--batch-file",
                    artifacts[f"{arm}_generation_batch"],
                    "--generations",
                    expected[f"{arm}_generations_raw"],
                    "--normalized-output",
                    expected[f"{arm}_generations"],
                ]
            )
            commands.append(
                [
                    "uv",
                    "run",
                    "--no-sync",
                    "python",
                    "scripts/evals/prepare_generated_answer_judge_batch.py",
                    "prepare",
                    "--eval-file",
                    eval_file,
                    "--generations",
                    expected[f"{arm}_generations"],
                    "--judge-file",
                    expected[f"{arm}_vs_reference_judge_batch"],
                    "--key-file",
                    expected[f"{arm}_vs_reference_key"],
                    "--seed",
                    "23",
                ]
            )
            commands.append(judge_command(expected[f"{arm}_vs_reference_judge_batch"], expected[f"{arm}_vs_reference_judge_predictions"]))
            commands.append(
                [
                    "uv",
                    "run",
                    "--no-sync",
                    "python",
                    "scripts/evals/prepare_generated_answer_judge_batch.py",
                    "convert",
                    "--key-file",
                    expected[f"{arm}_vs_reference_key"],
                    "--judge-predictions",
                    expected[f"{arm}_vs_reference_judge_predictions"],
                    "--converted-predictions",
                    expected[f"{arm}_vs_reference_converted"],
                ]
            )
        commands.append(
            arm_generation_command(
                artifacts["a2k_generation_batch"],
                expected["a2k_generations_raw"],
                "0.7",
            )
        )
        commands.append(
            [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/validate_generation_outputs.py",
                "--batch-file",
                artifacts["a2k_generation_batch"],
                "--generations",
                expected["a2k_generations_raw"],
                "--normalized-output",
                expected["a2k_generations"],
            ]
        )
        commands.append(
            [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/a2k_mini_study.py",
                "prepare-selection",
                "--eval-file",
                eval_file,
                "--generations",
                expected["a2k_generations"],
                "--judge-file",
                expected["a2k_selection_judge_batch"],
                "--key-file",
                expected["a2k_selection_key"],
                "--samples",
                str(manifest["samples_per_item_for_a2k"]),
                "--seed",
                "17",
            ]
        )
        commands.append(judge_command(expected["a2k_selection_judge_batch"], expected["a2k_selection_predictions"]))
        commands.append(
            [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/a2k_mini_study.py",
                "convert-selection",
                "--generations",
                expected["a2k_generations"],
                "--key-file",
                expected["a2k_selection_key"],
                "--judge-predictions",
                expected["a2k_selection_predictions"],
                "--selected-generations",
                expected["a2k_selected_generations"],
                "--item-selection",
                expected["a2k_item_selection"],
                "--summary-file",
                expected["a2k_selection_summary"],
                "--samples",
                str(manifest["samples_per_item_for_a2k"]),
            ]
        )
        commands.append(
            [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/prepare_generated_answer_judge_batch.py",
                "prepare",
                "--eval-file",
                eval_file,
                "--generations",
                expected["a2k_selected_generations"],
                "--judge-file",
                expected["a2k_vs_reference_judge_batch"],
                "--key-file",
                expected["a2k_vs_reference_key"],
                "--seed",
                "29",
            ]
        )
        commands.append(judge_command(expected["a2k_vs_reference_judge_batch"], expected["a2k_vs_reference_judge_predictions"]))
        commands.append(
            [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/prepare_generated_answer_judge_batch.py",
                "convert",
                "--key-file",
                expected["a2k_vs_reference_key"],
                "--judge-predictions",
                expected["a2k_vs_reference_judge_predictions"],
                "--converted-predictions",
                expected["a2k_vs_reference_converted"],
            ]
        )
        commands.append(judge_command(artifacts["a3_judge_batch"], expected["a3_judge_predictions"]))
        commands.append(
            [
                "uv",
                "run",
                "--no-sync",
                "python",
                "scripts/evals/prepare_pairwise_judge_batch.py",
                "convert",
                "--key-file",
                artifacts["a3_judge_key"],
                "--judge-predictions",
                expected["a3_judge_predictions"],
                "--candidate-predictions",
                expected["a3_candidate_predictions"],
            ]
        )
    commands.append(
        [
            "uv",
            "run",
            "--no-sync",
            "python",
            "scripts/evals/no_weight_ceiling_study.py",
            "report-after-runtime",
            "--manifest",
            manifest["artifacts"]["manifest"],
        ]
    )
    return commands


def summarize_completed_apd_baseline(baseline_run_dir: Path) -> dict[str, Any] | None:
    report_path = baseline_run_dir / "report.json"
    if not report_path.exists():
        return None
    report = read_json(report_path)
    summary: dict[str, Any] = {
        "source_run_id": report.get("run_id"),
        "source_run_dir": str(baseline_run_dir),
        "status": "available",
        "model": report.get("model"),
        "metrics": {},
    }
    for eval_entry in report.get("evals", []):
        if eval_entry.get("name") != "anti_pseudo_depth_v0":
            continue
        for comparison in eval_entry.get("generated_comparisons", []):
            arm = comparison.get("arm")
            summary["metrics"][str(arm)] = {
                "generated_preferred": comparison.get("wins", {}).get("generated"),
                "reference_preferred": comparison.get("wins", {}).get("reference"),
                "items": comparison.get("scored_items"),
                "generated_win_rate": comparison.get("generated_win_rate"),
            }
        pairwise = eval_entry.get("pairwise", {})
        summary["metrics"]["a3"] = {
            "accuracy": pairwise.get("accuracy"),
            "correct": pairwise.get("correct"),
            "items": pairwise.get("scored_items"),
        }
    return summary


def copy_completed_apd_items(baseline_run_dir: Path) -> list[dict[str, Any]]:
    item_results = baseline_run_dir / "item-results.jsonl"
    if not item_results.exists():
        return []
    rows = []
    for row in read_jsonl(item_results):
        copied = dict(row)
        copied["study_role"] = "completed_external_baseline"
        copied["source_run_id"] = baseline_run_dir.name
        copied["no_weight_ceiling_status"] = "included_as_prior_real_model_evidence"
        rows.append(copied)
    return rows


def residual_failure_summary(item_rows: list[dict[str, Any]]) -> dict[str, Any]:
    misses_by_arm: dict[str, Counter[str]] = defaultdict(Counter)
    items_by_failure: Counter[str] = Counter()
    for row in item_rows:
        failure_type = str(row.get("failure_type") or "unknown")
        items_by_failure[failure_type] += 1
        arms = row.get("arms")
        if not isinstance(arms, dict):
            continue
        for arm_name in ("A0", "A2"):
            arm = arms.get(arm_name)
            if isinstance(arm, dict) and arm.get("winner") == "reference":
                misses_by_arm[arm_name][failure_type] += 1
        arm = arms.get("A3")
        if isinstance(arm, dict) and arm.get("correct") is False:
            misses_by_arm["A3"][failure_type] += 1
    return {
        "items_by_failure_type": dict(sorted(items_by_failure.items())),
        "misses_by_arm_and_failure_type": {
            arm: dict(sorted(counter.items())) for arm, counter in sorted(misses_by_arm.items())
        },
    }


def write_item_results_md(path: Path, item_rows: list[dict[str, Any]]) -> None:
    lines = [
        "# No-Weight Ceiling Mini-Study Item Results",
        "",
        "This file contains only completed real-model item rows available at package time.",
        "For this runtime-blocked package, those rows come from the prior APD T4 baseline run.",
        "",
        "| Item | Slice | Failure type | A0 | A2 | A3 |",
        "|---|---|---|---|---|---|",
    ]
    for row in item_rows:
        arms = row.get("arms", {})
        a0 = arms.get("A0", {}).get("winner", "pending") if isinstance(arms, dict) else "pending"
        a2 = arms.get("A2", {}).get("winner", "pending") if isinstance(arms, dict) else "pending"
        a3 = arms.get("A3", {}).get("correct", "pending") if isinstance(arms, dict) else "pending"
        lines.append(
            f"| `{row.get('item_id')}` | `{row.get('eval_name')}` | "
            f"`{row.get('failure_type')}` | {a0} | {a2} | {a3} |"
        )
    write_text(path, "\n".join(lines) + "\n")


def write_residual_analysis_md(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# No-Weight Ceiling Residual-Failure Analysis",
        "",
        "Status: runtime-blocked for the full no-weight ceiling.",
        "",
        "Residual clusters below are from completed prior APD real-model evidence only. "
        "A1a, A2-k, and the Brain Insight / Counterframe slices remain unmeasured in this package.",
        "",
        "## APD Completed Evidence",
        "",
    ]
    misses = summary.get("misses_by_arm_and_failure_type", {})
    if not misses:
        lines.append("No completed miss rows were available.")
    for arm, counter in misses.items():
        lines.append(f"### {arm}")
        lines.append("")
        if not counter:
            lines.append("- No misses recorded.")
        for failure_type, count in counter.items():
            lines.append(f"- `{failure_type}`: {count} misses")
        lines.append("")
    lines.extend(
        [
            "## Unmeasured Residuals",
            "",
            "- A1a self-context expansion may reduce missing-hinge and under-context failures, but no model output exists yet.",
            "- A2-k may expose pass@k-style latent good answers, but candidate generations and verifier selection are not yet run.",
            "- Brain Insight and Counterframe slices need the same arm outputs before cross-slice residual clusters can be claimed.",
            "- A1b web/tool grounding remains out of scope for this unit because it needs a source-capture contract.",
        ]
    )
    write_text(path, "\n".join(lines) + "\n")


def write_study_record(path: Path, run_id: str, report: dict[str, Any], readiness: dict[str, Any]) -> None:
    baseline = report["completed_external_baselines"].get("anti_pseudo_depth_v0")
    metrics = baseline.get("metrics", {}) if isinstance(baseline, dict) else {}
    lines = [
        "# No-Weight Ceiling Mini-Study v0",
        "",
        f"Run id: `{run_id}`",
        f"Status: {report['status']}",
        "",
        "## Research Question",
        "",
        (
            "Before any learned intervention, how far can a frozen instruction/coding-capable "
            "model get on context-dependent judgment using direct answering, self-context "
            "expansion, structured output, multi-sample test-time compute, and verifier-guided selection?"
        ),
        "",
        "## Hypothesis",
        "",
        (
            "The conservative null is that no-weight prompting and test-time compute are sufficient "
            "for many seed items; training is justified only if residual failure clusters survive "
            "the strongest no-weight ceiling."
        ),
        "",
        "## Dataset / Slice",
        "",
    ]
    for eval_entry in report["evals"]:
        lines.append(
            f"- `{eval_entry['name']}`: {eval_entry['items']} public-synthetic pairwise items."
        )
    lines.extend(
        [
            "",
            "## Arms And Controls",
            "",
            "- A0 direct frozen-model answer.",
            "- A1a self-reasoned context expansion without external tools.",
            "- A2 structured output / decision scaffold.",
            "- A2-k k=3 multi-sample structured output.",
            "- A3 verifier-guided selection over fixed candidates.",
            "- A1b web/tool grounding was intentionally not run in this unit.",
            "",
            "## Metrics And Rubric",
            "",
            (
                "Generated arms are compared against reference strong answers by generated-preferred "
                "rate. A3 is scored by fixed-candidate accuracy. Residual failure clusters are counted "
                "by the seed row failure taxonomy and preserved for manual review."
            ),
            "",
            "## Aggregate Results",
            "",
            "| Slice | Arm | Metric | Result | Evidence status |",
            "|---|---|---|---|---|",
        ]
    )
    if metrics:
        for arm in ("a0", "a2"):
            metric = metrics.get(arm, {})
            lines.append(
                f"| anti_pseudo_depth_v0 | {arm.upper()} | generated preferred | "
                f"{metric.get('generated_preferred')}/{metric.get('items')} = "
                f"{metric.get('generated_win_rate')} | prior real T4 run |"
            )
        a3 = metrics.get("a3", {})
        lines.append(
            f"| anti_pseudo_depth_v0 | A3 | fixed-candidate accuracy | "
            f"{a3.get('correct')}/{a3.get('items')} = {a3.get('accuracy')} | prior real T4 run |"
        )
    for eval_entry in report["evals"]:
        for arm in ("A1a", "A2-k"):
            lines.append(f"| {eval_entry['name']} | {arm} | pending | runtime-blocked | not measured |")
        if eval_entry["name"] != "anti_pseudo_depth_v0":
            for arm in ("A0", "A2", "A3"):
                lines.append(f"| {eval_entry['name']} | {arm} | pending | runtime-blocked | not measured |")
    lines.extend(
        [
            "",
            "## Residual Failure Clusters",
            "",
            "The only measured residuals are from APD A0/A2/A3 prior real-model evidence. "
            "Cross-slice residual clusters cannot be claimed until the recorded GPU commands run.",
            "",
            "## Ablation Interpretation",
            "",
            (
                "The prior APD result suggests structured output improved over A0 and fixed-candidate "
                "selection was strong on that slice, but this package does not yet measure whether "
                "A1a or A2-k closes the remaining misses or whether the pattern transfers to Brain "
                "Insight and Counterframe items."
            ),
            "",
            "## Validity Threats",
            "",
            "- Runtime is blocked locally; no new model outputs were generated for this run package.",
            "- The APD evidence is prior real-model evidence, not a fresh multi-slice ceiling run.",
            "- Seed files are small public-synthetic pilots and cannot support broad model-improvement claims.",
            "- LLM-as-judge comparisons may be biased; manual review remains necessary for paper claims.",
            "- A1b web/tool grounding is unmeasured and requires a source-capture contract.",
            "",
            "## Decision",
            "",
            report["next_decision"],
            "",
            "## Readiness",
            "",
            f"Study-readiness status: `{readiness['status']}`.",
        ]
    )
    write_text(path, "\n".join(lines) + "\n")


def prepare_blocked_package(
    run_dir: Path,
    run_id: str,
    eval_specs: list[str],
    baseline_run_dir: Path,
    samples: int,
    seed: int,
    overwrite: bool,
) -> dict[str, Any]:
    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists() and not overwrite:
        raise ValueError(f"{manifest_path} already exists; pass --overwrite")
    repo_root = Path.cwd().resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    parsed = [parse_eval_spec(spec) for spec in eval_specs]
    eval_entries: list[dict[str, Any]] = []
    prompt_contract_files: list[Path] = []
    command_log_rows: list[dict[str, Any]] = []
    created_at = utc_now()

    for eval_name, eval_file in parsed:
        eval_dir = run_dir / eval_name
        eval_dir.mkdir(parents=True, exist_ok=True)
        artifacts: dict[str, str] = {}
        expected_outputs: dict[str, str] = {}

        for arm in GENERATION_ARMS:
            batch_path = eval_dir / f"{arm}_generation_batch.jsonl"
            prepare_generation_batch(eval_file, batch_path, arm)
            artifacts[f"{arm}_generation_batch"] = relative(batch_path, repo_root)
            expected_outputs[f"{arm}_generations_raw"] = relative(
                eval_dir / f"{arm}_generations_raw.jsonl", repo_root
            )
            expected_outputs[f"{arm}_generations"] = relative(
                eval_dir / f"{arm}_generations.jsonl", repo_root
            )
            expected_outputs[f"{arm}_vs_reference_judge_batch"] = relative(
                eval_dir / f"{arm}_vs_reference_judge_batch.jsonl", repo_root
            )
            expected_outputs[f"{arm}_vs_reference_key"] = relative(
                eval_dir / f"{arm}_vs_reference_key.jsonl", repo_root
            )
            expected_outputs[f"{arm}_vs_reference_judge_predictions"] = relative(
                eval_dir / f"{arm}_vs_reference_judge_predictions.jsonl", repo_root
            )
            expected_outputs[f"{arm}_vs_reference_converted"] = relative(
                eval_dir / f"{arm}_vs_reference_converted.jsonl", repo_root
            )
            prompt_contract_files.append(batch_path)

        a2k_batch = eval_dir / "a2k_generation_batch.jsonl"
        prepare_a2k_generation(eval_file, a2k_batch, samples)
        artifacts["a2k_generation_batch"] = relative(a2k_batch, repo_root)
        expected_outputs["a2k_generations_raw"] = relative(
            eval_dir / "a2k_generations_raw.jsonl", repo_root
        )
        expected_outputs["a2k_generations"] = relative(eval_dir / "a2k_generations.jsonl", repo_root)
        expected_outputs["a2k_selection_judge_batch"] = relative(
            eval_dir / "a2k_selection_judge_batch.jsonl", repo_root
        )
        expected_outputs["a2k_selection_key"] = relative(
            eval_dir / "a2k_selection_key.jsonl", repo_root
        )
        expected_outputs["a2k_selection_predictions"] = relative(
            eval_dir / "a2k_selection_predictions.jsonl", repo_root
        )
        expected_outputs["a2k_item_selection"] = relative(
            eval_dir / "a2k_item_selection.jsonl", repo_root
        )
        expected_outputs["a2k_selection_summary"] = relative(
            eval_dir / "a2k_selection_summary.json", repo_root
        )
        expected_outputs["a2k_selected_generations"] = relative(
            eval_dir / "a2k_selected_generations.jsonl", repo_root
        )
        expected_outputs["a2k_vs_reference_judge_batch"] = relative(
            eval_dir / "a2k_vs_reference_judge_batch.jsonl", repo_root
        )
        expected_outputs["a2k_vs_reference_key"] = relative(
            eval_dir / "a2k_vs_reference_key.jsonl", repo_root
        )
        expected_outputs["a2k_vs_reference_judge_predictions"] = relative(
            eval_dir / "a2k_vs_reference_judge_predictions.jsonl", repo_root
        )
        expected_outputs["a2k_vs_reference_converted"] = relative(
            eval_dir / "a2k_vs_reference_converted.jsonl", repo_root
        )
        prompt_contract_files.append(a2k_batch)

        a3_batch = eval_dir / "a3_judge_batch.jsonl"
        a3_key = eval_dir / "a3_judge_key.jsonl"
        prepare_pairwise_judge_batch(eval_file, a3_batch, a3_key, seed)
        artifacts["a3_judge_batch"] = relative(a3_batch, repo_root)
        artifacts["a3_judge_key"] = relative(a3_key, repo_root)
        expected_outputs["a3_judge_predictions"] = relative(
            eval_dir / "a3_judge_predictions.jsonl", repo_root
        )
        expected_outputs["a3_candidate_predictions"] = relative(
            eval_dir / "a3_candidate_predictions.jsonl", repo_root
        )
        prompt_contract_files.append(a3_batch)

        eval_entries.append(
            {
                "name": eval_name,
                "eval_file": relative(eval_file, repo_root),
                "items": eval_item_count(eval_file),
                "arms": list(ALL_STUDY_ARMS),
                "artifacts": artifacts,
                "expected_outputs": expected_outputs,
            }
        )

    prompt_contract = build_prompt_contract_report(prompt_contract_files)
    prompt_contract_path = run_dir / "prompt_contract.json"
    write_json(prompt_contract_path, prompt_contract)
    command_log_rows.append(
        {
            "created_at": created_at,
            "kind": "local_command",
            "status": "pass",
            "summary": (
                "Prepared A0/A1a/A2/A2-k generation batches and A3 fixed-candidate judge "
                "batches for the no-weight ceiling package."
            ),
        }
    )
    command_log_rows.append(
        {
            "created_at": created_at,
            "kind": "local_command",
            "status": prompt_contract["status"],
            "summary": (
                f"Prompt contract checked {len(prompt_contract_files)} provider-bound batch files "
                f"with {len(prompt_contract['blockers'])} blockers."
            ),
        }
    )

    completed_items = copy_completed_apd_items(baseline_run_dir)
    item_results_path = run_dir / "item-results.jsonl"
    item_results_md_path = run_dir / "item-results.md"
    write_jsonl(item_results_path, completed_items)
    write_item_results_md(item_results_md_path, completed_items)
    residual_summary = residual_failure_summary(completed_items)
    residual_md_path = run_dir / "residual-failure-analysis.md"
    write_residual_analysis_md(residual_md_path, residual_summary)

    manifest: dict[str, Any] = {
        "schema_version": "no_weight_ceiling_mini_study_manifest_v0",
        "run_id": run_id,
        "created_at": created_at,
        "status": "runtime_blocked_non_runtime_artifacts_ready",
        "study": "No-Weight Ceiling Mini-Study v0",
        "model": {
            "name": "Qwen/Qwen2.5-Coder-7B-Instruct",
            "provider": "transformers-cuda",
            "weight_update": False,
        },
        "samples_per_item_for_a2k": samples,
        "seed": seed,
        "evals": eval_entries,
        "baseline_evidence": {
            "anti_pseudo_depth_v0": relative(baseline_run_dir, repo_root),
        },
        "non_goals": ["A1b web/tool grounding", "A4/A5/A6 training", "RL", "private traces"],
        "artifacts": {
            "manifest": relative(manifest_path, repo_root),
            "prompt_contract": relative(prompt_contract_path, repo_root),
            "runtime_limitation": relative(run_dir / "runtime-limitation.json", repo_root),
            "command_log": relative(run_dir / "run-command-log.jsonl", repo_root),
            "report": relative(run_dir / "report.json", repo_root),
            "item_results_jsonl": relative(item_results_path, repo_root),
            "item_results_md": relative(item_results_md_path, repo_root),
            "residual_failure_analysis": relative(residual_md_path, repo_root),
            "study_readiness": relative(run_dir / "study-readiness.json", repo_root),
            "study_record": relative(run_dir / "study-record.md", repo_root),
        },
    }
    write_json(manifest_path, manifest)

    runtime_status = local_runtime_status()
    runtime_limitation = {
        "schema_version": "no_weight_ceiling_runtime_limitation_v0",
        "created_at": utc_now(),
        "run_id": run_id,
        "status": "runtime_blocked",
        "reason": (
            "The local Codex process does not expose a usable CUDA/Transformers runtime. "
            "No mock output is accepted as model evidence for this study."
        ),
        "local_runtime_status": runtime_status,
        "colab_sync_requirement": (
            "If using the VS Code Colab T4 workflow, sync this run package and the updated "
            "scripts/evals directory into /content/contextual-discernment-for-llms before running."
        ),
        "exact_next_commands": build_exact_next_commands(manifest),
    }
    write_json(run_dir / "runtime-limitation.json", runtime_limitation)
    command_log_rows.append(
        {
            "created_at": utc_now(),
            "kind": "local_runtime_probe",
            "status": "blocked",
            "summary": runtime_limitation["reason"],
            "runtime_status": runtime_status,
        }
    )
    write_jsonl(run_dir / "run-command-log.jsonl", command_log_rows)

    completed_baseline = summarize_completed_apd_baseline(baseline_run_dir)
    report = {
        "schema_version": "no_weight_ceiling_mini_study_report_v0",
        "created_at": utc_now(),
        "run_id": run_id,
        "status": "runtime_blocked_non_runtime_artifacts_ready",
        "study": "No-Weight Ceiling Mini-Study v0",
        "research_question": (
            "How far can frozen no-weight and test-time-compute arms get before any learned "
            "intervention on context-dependent judgment seed tasks?"
        ),
        "evals": [
            {"name": entry["name"], "items": entry["items"], "arms_prepared": entry["arms"]}
            for entry in eval_entries
        ],
        "completed_external_baselines": {
            "anti_pseudo_depth_v0": completed_baseline,
        },
        "prompt_contract": {
            "status": prompt_contract["status"],
            "files": len(prompt_contract["files"]),
            "blockers": prompt_contract["blockers"],
        },
        "residual_failure_summary": residual_summary,
        "runtime_limitation": relative(run_dir / "runtime-limitation.json", repo_root),
        "unsupported_claims": [
            "No A1a, A2-k, Brain Insight, or Counterframe model-output result is claimed.",
            "No learned intervention is justified by this package.",
            "No cross-slice residual cluster is claimed until the recorded runtime commands complete.",
        ],
        "next_decision": (
            "Run the recorded GPU commands after syncing the updated runner package into Colab. "
            "If A2-k contains good candidates that A3 selects, prefer reranker-first later; if A2 "
            "helps but is verbose and A2-k adds little, consider scaffold-distillation-first later; "
            "reward modeling remains not justified."
        ),
    }
    write_json(run_dir / "report.json", report)

    readiness = {
        "schema_version": "no_weight_ceiling_study_readiness_v0",
        "created_at": utc_now(),
        "run_id": run_id,
        "status": "runtime_blocked",
        "non_runtime_artifacts_complete": True,
        "prompt_contract_status": prompt_contract["status"],
        "empirical_package_ready": False,
        "blockers": [
            {
                "id": "gpu_runtime_not_available_to_codex_process",
                "kind": "runtime",
                "description": runtime_limitation["reason"],
            },
            {
                "id": "a1b_not_in_scope",
                "kind": "method_scope",
                "description": "A1b web/tool grounding was not run because source capture is a separate study.",
            },
        ],
        "completion_basis": (
            "This satisfies the fallback gate only: all non-runtime artifacts are complete and "
            "the exact runtime blocker and next commands are recorded."
        ),
    }
    write_json(run_dir / "study-readiness.json", readiness)
    write_study_record(run_dir / "study-record.md", run_id, report, readiness)
    print(f"wrote_manifest: {manifest_path}")
    print(f"wrote_report: {run_dir / 'report.json'}")
    print(f"status: {report['status']}")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare_parser = subparsers.add_parser("prepare-blocked-package")
    prepare_parser.add_argument("--run-dir", required=True, type=Path)
    prepare_parser.add_argument("--run-id", required=True)
    prepare_parser.add_argument("--eval", action="append", dest="eval_specs")
    prepare_parser.add_argument("--baseline-run-dir", default=DEFAULT_BASELINE_RUN, type=Path)
    prepare_parser.add_argument("--samples", default=3, type=int)
    prepare_parser.add_argument("--seed", default=0, type=int)
    prepare_parser.add_argument("--overwrite", action="store_true")

    report_parser = subparsers.add_parser("report-after-runtime")
    report_parser.add_argument("--manifest", required=True, type=Path)

    args = parser.parse_args()
    try:
        if args.command == "prepare-blocked-package":
            prepare_blocked_package(
                run_dir=args.run_dir,
                run_id=args.run_id,
                eval_specs=args.eval_specs or DEFAULT_EVALS,
                baseline_run_dir=args.baseline_run_dir,
                samples=args.samples,
                seed=args.seed,
                overwrite=args.overwrite,
            )
            return 0
        if args.command == "report-after-runtime":
            manifest = read_json(args.manifest)
            print(
                "runtime_report_not_implemented: use the prepared generation, judge, conversion, "
                "and scoring commands in runtime-limitation.json, then extend this report path "
                "once completed outputs exist."
            )
            print(f"run_id: {manifest.get('run_id')}")
            return 1
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    raise AssertionError(f"unhandled command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())

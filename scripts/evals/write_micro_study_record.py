#!/usr/bin/env python
"""Write a markdown review record from a no-weight micro-study report."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


VALID_CANDIDATE_WINNERS = {"candidate_a", "candidate_b"}
VALID_REFERENCE_WINNERS = {"generated", "reference"}


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root value must be a JSON object")
    return value


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: row must be a JSON object")
            rows.append(value)
    return rows


def resolve_path(path_value: Any, base_dir: Path) -> Path:
    if not isinstance(path_value, str) or not path_value:
        raise ValueError("path value must be a non-empty string")
    path = Path(path_value)
    if path.is_absolute():
        return path
    return base_dir / path


def row_map(rows: list[dict[str, Any]], source: Path) -> dict[str, dict[str, Any]]:
    mapped: dict[str, dict[str, Any]] = {}
    for row in rows:
        item_id = row.get("id")
        if not isinstance(item_id, str) or not item_id:
            raise ValueError(f"{source}: row missing string id")
        if item_id in mapped:
            raise ValueError(f"{source}: duplicate id {item_id}")
        mapped[item_id] = row
    return mapped


def prediction_map(path: Path, valid_winners: set[str]) -> dict[str, str]:
    mapped: dict[str, str] = {}
    for row in read_jsonl(path):
        item_id = row.get("id")
        winner = row.get("winner")
        if not isinstance(item_id, str) or not item_id:
            raise ValueError(f"{path}: row missing string id")
        if winner not in valid_winners:
            expected = " or ".join(sorted(valid_winners))
            raise ValueError(f"{path}: {item_id}: winner must be {expected}")
        if item_id in mapped:
            raise ValueError(f"{path}: duplicate id {item_id}")
        mapped[item_id] = str(winner)
    return mapped


def require_single_eval(report: dict[str, Any]) -> dict[str, Any]:
    evals = report.get("evals")
    if not isinstance(evals, list) or len(evals) != 1 or not isinstance(evals[0], dict):
        raise ValueError("micro-study report must contain exactly one eval")
    return evals[0]


def fmt_rate(value: Any) -> str:
    if not isinstance(value, int | float) or isinstance(value, bool):
        return "n/a"
    return f"{value:.3f}"


def display_scalar(value: Any) -> str:
    if value is None:
        return "unknown"
    return str(value)


def maybe_pairwise_predictions(eval_report: dict[str, Any], base_dir: Path) -> dict[str, str]:
    pairwise = eval_report.get("pairwise")
    if not isinstance(pairwise, dict):
        return {}
    prediction_file = pairwise.get("prediction_file")
    if not isinstance(prediction_file, str) or not prediction_file:
        return {}
    return prediction_map(resolve_path(prediction_file, base_dir), VALID_CANDIDATE_WINNERS)


def generated_prediction_sets(eval_report: dict[str, Any], base_dir: Path) -> dict[str, dict[str, str]]:
    results: dict[str, dict[str, str]] = {}
    comparisons = eval_report.get("generated_comparisons", [])
    if not isinstance(comparisons, list):
        raise ValueError("generated_comparisons must be a list")
    for comparison in comparisons:
        if not isinstance(comparison, dict):
            raise ValueError("generated comparison entries must be objects")
        arm = comparison.get("arm")
        converted = comparison.get("converted_predictions")
        if not isinstance(arm, str) or not arm:
            raise ValueError("generated comparison missing string arm")
        if not isinstance(converted, str) or not converted:
            continue
        results[arm] = prediction_map(resolve_path(converted, base_dir), VALID_REFERENCE_WINNERS)
    return results


def aggregate_rows(eval_report: dict[str, Any]) -> list[str]:
    lines = [
        "| Arm | Metric | Value | Count |",
        "|-----|--------|------:|------:|",
    ]
    for comparison in eval_report.get("generated_comparisons", []):
        if not isinstance(comparison, dict):
            continue
        arm = str(comparison.get("arm", "unknown"))
        wins = comparison.get("wins", {})
        generated_wins = wins.get("generated", 0) if isinstance(wins, dict) else 0
        total = comparison.get("scored_items", 0)
        lines.append(
            f"| {arm.upper()} | generated preferred over reference | "
            f"{fmt_rate(comparison.get('generated_win_rate'))} | {generated_wins}/{total} |"
        )
    pairwise = eval_report.get("pairwise")
    if isinstance(pairwise, dict):
        correct = pairwise.get("correct", 0)
        total = pairwise.get("scored_items", 0)
        lines.append(
            f"| A3 | fixed-candidate accuracy | {fmt_rate(pairwise.get('accuracy'))} | "
            f"{correct}/{total} |"
        )
    return lines


def miss_review_rows(
    eval_rows: dict[str, dict[str, Any]],
    generated_predictions: dict[str, dict[str, str]],
    pairwise_predictions: dict[str, str],
) -> list[str]:
    lines = [
        "| Item id | Arm | Observed result | Failure code | Short rationale | Next edit |",
        "|---------|-----|-----------------|--------------|-----------------|-----------|",
    ]
    for item_id in sorted(eval_rows):
        row = eval_rows[item_id]
        failure_type = str(row.get("failure_type", "unknown"))
        gold = row.get("gold")
        for arm in sorted(generated_predictions):
            winner = generated_predictions[arm].get(item_id)
            if winner == "reference":
                lines.append(
                    f"| {item_id} | {arm.upper()} | reference preferred | TODO | "
                    f"Review against `{failure_type}`. | TODO |"
                )
        pairwise_winner = pairwise_predictions.get(item_id)
        if pairwise_winner and pairwise_winner != gold:
            lines.append(
                f"| {item_id} | A3 | selected {pairwise_winner}, gold {gold} | TODO | "
                f"Review against `{failure_type}`. | TODO |"
    )
    if len(lines) == 2:
        audit_item_id = sorted(eval_rows)[0] if eval_rows else "manual_audit"
        lines.append(
            f"| {audit_item_id} | MANUAL_AUDIT | no automatic miss rows | "
            "no_failure_manual_audit | TODO | TODO |"
        )
    return lines


def build_record(report_path: Path, hypothesis: str, decision_prompt: str) -> str:
    base_dir = Path.cwd()
    report = read_json(report_path)
    eval_report = require_single_eval(report)
    eval_file = resolve_path(eval_report.get("eval_file"), base_dir)
    eval_rows = row_map(read_jsonl(eval_file), eval_file)
    pairwise_predictions = maybe_pairwise_predictions(eval_report, base_dir)
    generated_predictions = generated_prediction_sets(eval_report, base_dir)

    model = report.get("model", {})
    model_name = display_scalar(model.get("name")) if isinstance(model, dict) else "unknown"
    provider = display_scalar(model.get("provider")) if isinstance(model, dict) else "unknown"
    micro_study = report.get("micro_study")
    if isinstance(micro_study, dict):
        hypothesis = str(micro_study.get("hypothesis") or hypothesis)
    promotion_rule = report.get("promotion_rule")
    if not isinstance(promotion_rule, str) or not promotion_rule:
        promotion_rule = "This run alone cannot justify adapter or reranker training."
    disallowed_outcomes: list[str] = []
    allowed_outcomes: list[str] = []
    if isinstance(micro_study, dict) and isinstance(micro_study.get("disallowed_outcomes"), list):
        disallowed_outcomes = [str(item) for item in micro_study["disallowed_outcomes"] if item]
    if isinstance(micro_study, dict) and isinstance(micro_study.get("allowed_outcomes"), list):
        allowed_outcomes = [str(item) for item in micro_study["allowed_outcomes"] if item]
    if not disallowed_outcomes:
        disallowed_outcomes = ["train an adapter or reranker from this run alone"]
    if not allowed_outcomes:
        allowed_outcomes = ["revise eval items", "revise no-weight scaffold", "expand public-synthetic eval", "stop this branch"]

    lines = [
        "# No-Weight Micro-Study Run",
        "",
        f"Date: {report.get('created_at', 'unknown')}",
        f"Run id: {report.get('run_id', 'unknown')}",
        f"Hypothesis: {hypothesis}",
        f"Model: {model_name}",
        f"Provider: {provider}",
        f"Eval file: {eval_report.get('eval_file')}",
        f"Item count: {eval_report.get('items', len(eval_rows))}",
        "Arms: A0, A2, A3",
        f"Promotion rule: {promotion_rule}",
        "",
        "## Aggregate Results",
        "",
        *aggregate_rows(eval_report),
        "",
        "## Miss Review",
        "",
        *miss_review_rows(eval_rows, generated_predictions, pairwise_predictions),
        "",
        "## Critique",
        "",
        "Methodological risk: TODO",
        "Theoretical risk: TODO",
        "Practical risk: TODO",
        "Statistical risk: TODO",
        "Reviewer risk: TODO",
        "",
        "## Decision",
        "",
        "Decision category: TODO",
        "Decision branch: TODO",
        f"Allowed decision categories: {', '.join(allowed_outcomes)}.",
        f"Next action: {decision_prompt}",
        "Reason: TODO",
        f"Do not do: {', '.join(disallowed_outcomes)}.",
        "",
        "## Artifact Links",
        "",
        f"- Report: `{report_path}`",
        f"- Manifest: `{report.get('manifest_file', 'unknown')}`",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--hypothesis", default="H1")
    parser.add_argument("--decision-prompt", default="TODO")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    if args.output_file.exists() and not args.overwrite:
        print(f"error: {args.output_file} already exists; pass --overwrite to replace it")
        return 1

    try:
        record = build_record(args.report, args.hypothesis, args.decision_prompt)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    args.output_file.parent.mkdir(parents=True, exist_ok=True)
    args.output_file.write_text(record, encoding="utf-8")
    print(f"wrote_study_record: {args.output_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python
"""Write item-level result rows from a completed no-weight micro-study report."""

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
            stripped = line.strip()
            if not stripped:
                continue
            try:
                row = json.loads(stripped)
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
            handle.write(json.dumps(row, ensure_ascii=True, sort_keys=True) + "\n")


def resolve_path(path_value: Any, base_dir: Path) -> Path:
    if not isinstance(path_value, str) or not path_value:
        raise ValueError("path value must be a non-empty string")
    path = Path(path_value)
    if path.is_absolute():
        return path
    return base_dir / path


def row_id(row: dict[str, Any], source: Path) -> str:
    item_id = row.get("id")
    if not isinstance(item_id, str) or not item_id:
        raise ValueError(f"{source}: row missing string id")
    return item_id


def row_map(path: Path) -> dict[str, dict[str, Any]]:
    mapped: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(path):
        item_id = row_id(row, path)
        if item_id in mapped:
            raise ValueError(f"{path}: duplicate id {item_id}")
        mapped[item_id] = row
    return mapped


def require_single_eval(report: dict[str, Any]) -> dict[str, Any]:
    evals = report.get("evals")
    if not isinstance(evals, list) or len(evals) != 1 or not isinstance(evals[0], dict):
        raise ValueError("micro-study report must contain exactly one eval")
    return evals[0]


def manifest_eval_entry(report: dict[str, Any], eval_name: str, base_dir: Path) -> dict[str, Any]:
    manifest = read_json(resolve_path(report.get("manifest_file"), base_dir))
    evals = manifest.get("evals")
    if not isinstance(evals, list):
        raise ValueError("manifest evals must be a list")
    for entry in evals:
        if isinstance(entry, dict) and entry.get("name") == eval_name:
            return entry
    raise ValueError(f"manifest missing eval entry {eval_name}")


def expected_output(entry: dict[str, Any], key: str, base_dir: Path) -> Path:
    expected = entry.get("expected_outputs")
    if not isinstance(expected, dict):
        raise ValueError("manifest eval entry missing expected_outputs")
    return resolve_path(expected.get(key), base_dir)


def prediction_map(path: Path, valid_winners: set[str]) -> dict[str, str]:
    mapped: dict[str, str] = {}
    for row in read_jsonl(path):
        item_id = row_id(row, path)
        winner = row.get("winner")
        if winner not in valid_winners:
            expected = " or ".join(sorted(valid_winners))
            raise ValueError(f"{path}: {item_id}: winner must be {expected}")
        if item_id in mapped:
            raise ValueError(f"{path}: duplicate prediction for {item_id}")
        mapped[item_id] = str(winner)
    return mapped


def response_map(path: Path) -> dict[str, str]:
    mapped: dict[str, str] = {}
    for row in read_jsonl(path):
        item_id = row_id(row, path)
        response = row.get("response")
        if not isinstance(response, str) or not response:
            raise ValueError(f"{path}: {item_id}: response must be a non-empty string")
        if item_id in mapped:
            raise ValueError(f"{path}: duplicate generation for {item_id}")
        mapped[item_id] = response
    return mapped


def generated_comparison_paths(eval_report: dict[str, Any], base_dir: Path) -> dict[str, Path]:
    comparisons = eval_report.get("generated_comparisons")
    if not isinstance(comparisons, list):
        raise ValueError("generated_comparisons must be a list")
    paths: dict[str, Path] = {}
    for comparison in comparisons:
        if not isinstance(comparison, dict):
            raise ValueError("generated comparison entries must be objects")
        arm = comparison.get("arm")
        converted = comparison.get("converted_predictions")
        if not isinstance(arm, str) or not arm:
            raise ValueError("generated comparison missing string arm")
        if arm in paths:
            raise ValueError(f"duplicate generated comparison arm {arm}")
        paths[arm] = resolve_path(converted, base_dir)
    return paths


def pairwise_prediction_path(eval_report: dict[str, Any], base_dir: Path) -> Path | None:
    pairwise = eval_report.get("pairwise")
    if not isinstance(pairwise, dict):
        return None
    value = pairwise.get("prediction_file")
    if not isinstance(value, str) or not value:
        return None
    return resolve_path(value, base_dir)


def candidate_content(eval_row: dict[str, Any], candidate: str) -> str:
    value = eval_row.get(candidate)
    if not isinstance(value, dict):
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: {candidate} must be an object")
    content = value.get("content")
    if not isinstance(content, str) or not content:
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: {candidate}.content missing")
    return content


def build_item_results(report_path: Path) -> list[dict[str, Any]]:
    base_dir = Path.cwd()
    report = read_json(report_path)
    eval_report = require_single_eval(report)
    eval_name = eval_report.get("name")
    if not isinstance(eval_name, str) or not eval_name:
        raise ValueError("eval report missing string name")

    eval_file = resolve_path(eval_report.get("eval_file"), base_dir)
    eval_rows = row_map(eval_file)
    manifest_entry = manifest_eval_entry(report, eval_name, base_dir)
    generated_paths = generated_comparison_paths(eval_report, base_dir)
    generated_predictions = {
        arm: prediction_map(path, VALID_REFERENCE_WINNERS)
        for arm, path in generated_paths.items()
    }
    generated_responses = {
        arm: response_map(expected_output(manifest_entry, f"{arm}_generations", base_dir))
        for arm in generated_paths
    }

    pairwise_path = pairwise_prediction_path(eval_report, base_dir)
    pairwise_predictions = (
        prediction_map(pairwise_path, VALID_CANDIDATE_WINNERS) if pairwise_path else {}
    )

    results: list[dict[str, Any]] = []
    for item_id in sorted(eval_rows):
        eval_row = eval_rows[item_id]
        gold = eval_row.get("gold")
        if gold not in VALID_CANDIDATE_WINNERS:
            raise ValueError(f"{eval_file}: {item_id}: gold must be candidate_a or candidate_b")

        arms: dict[str, Any] = {}
        for arm in sorted(generated_predictions):
            winner = generated_predictions[arm].get(item_id)
            generated_preferred = winner == "generated"
            arms[arm.upper()] = {
                "comparison": "generated_vs_reference",
                "winner": winner,
                "generated_preferred": generated_preferred,
                "needs_review": not generated_preferred,
                "generated_answer": generated_responses[arm].get(item_id),
            }

        predicted = pairwise_predictions.get(item_id)
        if predicted is not None:
            arms["A3"] = {
                "comparison": "fixed_candidate_selection",
                "predicted_candidate": predicted,
                "correct": predicted == gold,
                "needs_review": predicted != gold,
                "selected_answer": candidate_content(eval_row, predicted),
            }

        results.append(
            {
                "schema_version": "micro_study_item_result_v0",
                "run_id": report.get("run_id"),
                "eval_name": eval_name,
                "item_id": item_id,
                "domain": eval_row.get("domain"),
                "failure_type": eval_row.get("failure_type"),
                "prompt": eval_row.get("prompt"),
                "gold_candidate": gold,
                "reference_answer": candidate_content(eval_row, str(gold)),
                "arms": arms,
                "manual_review": {
                    "failure_code": "TODO",
                    "rationale": "TODO",
                    "next_edit": "TODO",
                },
            }
        )
    return results


def arm_summary(arm_result: dict[str, Any] | None) -> str:
    if not isinstance(arm_result, dict):
        return "missing"
    if arm_result.get("comparison") == "generated_vs_reference":
        winner = arm_result.get("winner")
        return "generated" if winner == "generated" else "reference"
    if arm_result.get("comparison") == "fixed_candidate_selection":
        predicted = arm_result.get("predicted_candidate")
        status = "correct" if arm_result.get("correct") else "miss"
        return f"{predicted} ({status})"
    return "unknown"


def write_markdown(path: Path, rows: list[dict[str, Any]]) -> None:
    lines = [
        "# Micro-Study Item Results",
        "",
        "| Item id | Domain | Failure type | A0 | A2 | A3 | Manual code |",
        "|---------|--------|--------------|----|----|----|-------------|",
    ]
    for row in rows:
        arms = row.get("arms", {})
        arms = arms if isinstance(arms, dict) else {}
        manual = row.get("manual_review", {})
        manual = manual if isinstance(manual, dict) else {}
        lines.append(
            "| "
            f"{row.get('item_id')} | "
            f"{row.get('domain', 'unknown')} | "
            f"{row.get('failure_type', 'unknown')} | "
            f"{arm_summary(arms.get('A0'))} | "
            f"{arm_summary(arms.get('A2'))} | "
            f"{arm_summary(arms.get('A3'))} | "
            f"{manual.get('failure_code', 'TODO')} |"
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--output-jsonl", required=True, type=Path)
    parser.add_argument("--output-md", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    outputs = [args.output_jsonl]
    if args.output_md is not None:
        outputs.append(args.output_md)
    for path in outputs:
        if path.exists() and not args.overwrite:
            print(f"error: {path} already exists; pass --overwrite to replace it")
            return 1

    try:
        rows = build_item_results(args.report)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    write_jsonl(args.output_jsonl, rows)
    if args.output_md is not None:
        write_markdown(args.output_md, rows)

    print(f"item_results: {len(rows)}")
    print(f"wrote_item_results_jsonl: {args.output_jsonl}")
    if args.output_md is not None:
        print(f"wrote_item_results_md: {args.output_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

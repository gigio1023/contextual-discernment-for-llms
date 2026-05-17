#!/usr/bin/env python
"""Prepare structured manual-review rows from a no-weight micro-study report."""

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


def require_single_eval(report: dict[str, Any]) -> dict[str, Any]:
    evals = report.get("evals")
    if not isinstance(evals, list) or len(evals) != 1 or not isinstance(evals[0], dict):
        raise ValueError("micro-study report must contain exactly one eval")
    return evals[0]


def map_rows(rows: list[dict[str, Any]], source: Path) -> dict[str, dict[str, Any]]:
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
            raise ValueError(f"{path}: duplicate prediction for {item_id}")
        mapped[item_id] = str(winner)
    return mapped


def response_map(path: Path) -> dict[str, str]:
    mapped: dict[str, str] = {}
    for row in read_jsonl(path):
        item_id = row.get("id")
        response = row.get("response")
        if not isinstance(item_id, str) or not item_id:
            raise ValueError(f"{path}: row missing string id")
        if not isinstance(response, str) or not response:
            raise ValueError(f"{path}: {item_id}: response must be a non-empty string")
        if item_id in mapped:
            raise ValueError(f"{path}: duplicate generation for {item_id}")
        mapped[item_id] = response
    return mapped


def manifest_eval_entry(report: dict[str, Any], eval_name: str, base_dir: Path) -> dict[str, Any]:
    manifest_file = resolve_path(report.get("manifest_file"), base_dir)
    manifest = read_json(manifest_file)
    evals = manifest.get("evals")
    if not isinstance(evals, list):
        raise ValueError(f"{manifest_file}: evals must be a list")
    for entry in evals:
        if isinstance(entry, dict) and entry.get("name") == eval_name:
            return entry
    raise ValueError(f"{manifest_file}: missing eval entry {eval_name}")


def expected_output(entry: dict[str, Any], key: str, base_dir: Path) -> Path:
    expected = entry.get("expected_outputs")
    if not isinstance(expected, dict):
        raise ValueError("manifest eval entry missing expected_outputs")
    return resolve_path(expected.get(key), base_dir)


def review_stub(initial_failure_type: str) -> dict[str, str]:
    return {
        "failure_code": "TODO",
        "rationale": "TODO",
        "next_edit": "TODO",
        "initial_failure_type": initial_failure_type,
    }


def base_review_item(
    report: dict[str, Any],
    eval_report: dict[str, Any],
    eval_row: dict[str, Any],
    arm: str,
    observed_result: str,
) -> dict[str, Any]:
    item_id = str(eval_row["id"])
    return {
        "schema_version": "micro_study_review_item_v0",
        "id": f"{report.get('run_id', 'unknown')}:{item_id}:{arm}",
        "run_id": report.get("run_id"),
        "eval_name": eval_report.get("name"),
        "item_id": item_id,
        "arm": arm,
        "observed_result": observed_result,
        "domain": eval_row.get("domain"),
        "failure_type": eval_row.get("failure_type"),
        "prompt": eval_row.get("prompt"),
        "gold": eval_row.get("gold"),
        "review": review_stub(str(eval_row.get("failure_type", "unknown"))),
    }


def build_review_queue(report_path: Path) -> list[dict[str, Any]]:
    base_dir = Path.cwd()
    report = read_json(report_path)
    eval_report = require_single_eval(report)
    eval_name = eval_report.get("name")
    if not isinstance(eval_name, str) or not eval_name:
        raise ValueError("eval report missing string name")

    eval_file = resolve_path(eval_report.get("eval_file"), base_dir)
    eval_rows = map_rows(read_jsonl(eval_file), eval_file)
    manifest_entry = manifest_eval_entry(report, eval_name, base_dir)

    queue: list[dict[str, Any]] = []

    comparisons = eval_report.get("generated_comparisons")
    if not isinstance(comparisons, list):
        raise ValueError("generated_comparisons must be a list")
    for comparison in comparisons:
        if not isinstance(comparison, dict):
            raise ValueError("generated comparison entries must be objects")
        arm = comparison.get("arm")
        converted = comparison.get("converted_predictions")
        if not isinstance(arm, str) or not arm:
            raise ValueError("generated comparison missing string arm")
        converted_path = resolve_path(converted, base_dir)
        predictions = prediction_map(converted_path, VALID_REFERENCE_WINNERS)
        generations = response_map(expected_output(manifest_entry, f"{arm}_generations", base_dir))
        for item_id in sorted(eval_rows):
            if predictions.get(item_id) != "reference":
                continue
            row = eval_rows[item_id]
            gold = row.get("gold")
            reference_answer = row.get(gold) if isinstance(gold, str) else None
            item = base_review_item(report, eval_report, row, arm.upper(), "reference preferred")
            item.update(
                {
                    "generated_answer": generations.get(item_id),
                    "reference_answer": reference_answer,
                    "predicted_winner": "reference",
                }
            )
            queue.append(item)

    pairwise = eval_report.get("pairwise")
    if isinstance(pairwise, dict) and isinstance(pairwise.get("prediction_file"), str):
        predictions = prediction_map(resolve_path(pairwise["prediction_file"], base_dir), VALID_CANDIDATE_WINNERS)
        for item_id in sorted(eval_rows):
            row = eval_rows[item_id]
            predicted = predictions.get(item_id)
            gold = row.get("gold")
            if predicted is None or predicted == gold:
                continue
            item = base_review_item(
                report,
                eval_report,
                row,
                "A3",
                f"selected {predicted}, gold {gold}",
            )
            item.update(
                {
                    "candidate_a": row.get("candidate_a"),
                    "candidate_b": row.get("candidate_b"),
                    "predicted_winner": predicted,
                }
            )
            queue.append(item)

    if not queue:
        item_id = sorted(eval_rows)[0]
        row = eval_rows[item_id]
        item = base_review_item(
            report,
            eval_report,
            row,
            "MANUAL_AUDIT",
            "no automatic miss rows",
        )
        gold = row.get("gold")
        item.update(
            {
                "candidate_a": row.get("candidate_a"),
                "candidate_b": row.get("candidate_b"),
                "reference_answer": row.get(gold) if isinstance(gold, str) else None,
                "review": {
                    "failure_code": "no_failure_manual_audit",
                    "rationale": "TODO",
                    "next_edit": "TODO",
                    "initial_failure_type": str(row.get("failure_type", "unknown")),
                },
            }
        )
        queue.append(item)

    return queue


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    if args.output_file.exists() and not args.overwrite:
        print(f"error: {args.output_file} already exists; pass --overwrite to replace it")
        return 1

    try:
        rows = build_review_queue(args.report)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    write_jsonl(args.output_file, rows)
    print(f"review_rows: {len(rows)}")
    print(f"wrote_review_queue: {args.output_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

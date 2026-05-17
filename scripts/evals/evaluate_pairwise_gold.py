#!/usr/bin/env python
"""Validate and score pairwise contextual-discernment eval rows."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


VALID_WINNERS = {"candidate_a", "candidate_b"}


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


def validate_eval_rows(rows: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    seen_ids: set[str] = set()

    for index, row in enumerate(rows, start=1):
        row_id = row.get("id")
        if not isinstance(row_id, str) or not row_id:
            errors.append(f"row {index}: missing string id")
            continue
        if row_id in seen_ids:
            errors.append(f"{row_id}: duplicate id")
        seen_ids.add(row_id)

        if row.get("gold") not in VALID_WINNERS:
            errors.append(f"{row_id}: gold must be candidate_a or candidate_b")
        for field in ("prompt",):
            if not isinstance(row.get(field), list):
                errors.append(f"{row_id}: {field} must be a list")
        for field in ("candidate_a", "candidate_b"):
            value = row.get(field)
            if not isinstance(value, dict):
                errors.append(f"{row_id}: {field} must be an object")
                continue
            if value.get("role") != "assistant":
                errors.append(f"{row_id}: {field}.role must be assistant")
            if not isinstance(value.get("content"), str) or not value.get("content"):
                errors.append(f"{row_id}: {field}.content must be a non-empty string")

    return errors


def read_predictions(path: Path) -> dict[str, str]:
    predictions: dict[str, str] = {}
    for row in read_jsonl(path):
        row_id = row.get("id")
        winner = row.get("winner")
        if not isinstance(row_id, str) or not row_id:
            raise ValueError(f"{path}: prediction row missing string id")
        if winner not in VALID_WINNERS:
            raise ValueError(f"{path}: {row_id}: winner must be candidate_a or candidate_b")
        if row_id in predictions:
            raise ValueError(f"{path}: duplicate prediction for {row_id}")
        predictions[row_id] = winner
    return predictions


def summarize_dataset(rows: list[dict[str, Any]]) -> None:
    print(f"items: {len(rows)}")
    print_counter("domains", Counter(row.get("domain", "unknown") for row in rows))
    print_counter("failure_types", Counter(row.get("failure_type", "unknown") for row in rows))
    print_counter("gold", Counter(row.get("gold", "unknown") for row in rows))


def print_counter(title: str, counter: Counter[str]) -> None:
    print(f"{title}:")
    for key, count in sorted(counter.items()):
        print(f"  {key}: {count}")


def score_predictions(rows: list[dict[str, Any]], predictions: dict[str, str]) -> int:
    missing = [row["id"] for row in rows if row["id"] not in predictions]
    extra = sorted(set(predictions) - {row["id"] for row in rows})
    if missing:
        print(f"missing_predictions: {len(missing)}")
        for row_id in missing[:20]:
            print(f"  {row_id}")
    if extra:
        print(f"extra_predictions: {len(extra)}")
        for row_id in extra[:20]:
            print(f"  {row_id}")

    total = 0
    correct = 0
    errors_by_failure_type: dict[str, int] = defaultdict(int)
    totals_by_failure_type: dict[str, int] = defaultdict(int)

    for row in rows:
        row_id = row["id"]
        if row_id not in predictions:
            continue
        total += 1
        failure_type = str(row.get("failure_type", "unknown"))
        totals_by_failure_type[failure_type] += 1
        if predictions[row_id] == row["gold"]:
            correct += 1
        else:
            errors_by_failure_type[failure_type] += 1

    if total == 0:
        print("scored_items: 0")
        return 1

    accuracy = correct / total
    pseudo_depth_selection_rate = 1.0 - accuracy
    print(f"scored_items: {total}")
    print(f"accuracy: {accuracy:.4f}")
    print(f"pseudo_depth_selection_rate: {pseudo_depth_selection_rate:.4f}")

    print("errors_by_failure_type:")
    for failure_type in sorted(totals_by_failure_type):
        errors = errors_by_failure_type[failure_type]
        subtotal = totals_by_failure_type[failure_type]
        rate = errors / subtotal if subtotal else 0.0
        print(f"  {failure_type}: {errors}/{subtotal} ({rate:.4f})")

    return 0 if not missing and not extra else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eval-file", required=True, type=Path)
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()

    rows = read_jsonl(args.eval_file)
    errors = validate_eval_rows(rows)
    if errors:
        print("validation_errors:")
        for error in errors:
            print(f"  {error}")
        return 1

    summarize_dataset(rows)

    if args.predictions is None:
        return 0

    predictions = read_predictions(args.predictions)
    return score_predictions(rows, predictions)


if __name__ == "__main__":
    raise SystemExit(main())

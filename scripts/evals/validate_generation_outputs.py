#!/usr/bin/env python
"""Validate and normalize provider-neutral generation outputs."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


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


def row_id(row: dict[str, Any], source: Path) -> str:
    value = row.get("id")
    if not isinstance(value, str) or not value:
        raise ValueError(f"{source}: row missing string id")
    return value


def extract_generation(row: dict[str, Any]) -> str:
    for field in ("response", "content", "completion"):
        value = row.get(field)
        if isinstance(value, str) and value.strip():
            return value
        if isinstance(value, list):
            contents = [
                item.get("content")
                for item in value
                if isinstance(item, dict) and item.get("role") == "assistant"
            ]
            if contents and isinstance(contents[-1], str) and contents[-1].strip():
                return contents[-1]
    raise ValueError(f"{row.get('id', '<unknown>')}: generation row missing response content")


def read_batch(path: Path) -> dict[str, dict[str, Any]]:
    batch: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(path):
        item_id = row_id(row, path)
        if item_id in batch:
            raise ValueError(f"{path}: duplicate batch id {item_id}")
        arm = row.get("arm")
        if not isinstance(arm, str) or not arm:
            raise ValueError(f"{path}: {item_id}: batch row missing string arm")
        batch[item_id] = row
    return batch


def read_generations(path: Path) -> dict[str, dict[str, Any]]:
    generations: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(path):
        item_id = row_id(row, path)
        if item_id in generations:
            raise ValueError(f"{path}: duplicate generation id {item_id}")
        generations[item_id] = row
    return generations


def validate(batch_file: Path, generations_file: Path) -> tuple[int, list[dict[str, str]]]:
    batch = read_batch(batch_file)
    generations = read_generations(generations_file)

    batch_ids = set(batch)
    generation_ids = set(generations)
    missing = sorted(batch_ids - generation_ids)
    extra = sorted(generation_ids - batch_ids)
    arm_mismatches: list[str] = []
    normalized: list[dict[str, str]] = []
    errors: list[str] = []

    for item_id in sorted(batch_ids & generation_ids):
        generation = generations[item_id]
        expected_arm = batch[item_id]["arm"]
        actual_arm = generation.get("arm")
        if actual_arm != expected_arm:
            arm_mismatches.append(item_id)
        try:
            response = extract_generation(generation)
        except ValueError as exc:
            errors.append(str(exc))
            continue
        normalized.append({"id": item_id, "arm": expected_arm, "response": response})

    if missing:
        print(f"missing_generations: {len(missing)}")
        for item_id in missing[:20]:
            print(f"  {item_id}")
    if extra:
        print(f"extra_generations: {len(extra)}")
        for item_id in extra[:20]:
            print(f"  {item_id}")
    if arm_mismatches:
        print(f"arm_mismatches: {len(arm_mismatches)}")
        for item_id in arm_mismatches[:20]:
            expected = batch[item_id]["arm"]
            actual = generations[item_id].get("arm")
            print(f"  {item_id}: expected={expected}, actual={actual}")
    if errors:
        print("generation_errors:")
        for error in errors[:20]:
            print(f"  {error}")

    if missing or extra or arm_mismatches or errors:
        return 1, normalized

    arms = Counter(row["arm"] for row in normalized)
    print(f"generated_items: {len(normalized)}")
    for arm, count in sorted(arms.items()):
        print(f"arm: {arm}")
        print(f"  items: {count}")
    return 0, normalized


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-file", required=True, type=Path)
    parser.add_argument("--generations", required=True, type=Path)
    parser.add_argument("--normalized-output", type=Path)
    args = parser.parse_args()

    try:
        status, normalized = validate(args.batch_file, args.generations)
        if status == 0 and args.normalized_output is not None:
            write_jsonl(args.normalized_output, normalized)
            print(f"normalized_output: {args.normalized_output}")
        return status
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

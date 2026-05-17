#!/usr/bin/env python
"""Validate eval row failure_type values against a taxonomy config."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


SUPPORTED_SCHEMA = "eval_failure_taxonomy_v0"


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root must be a JSON object")
    return value


def read_jsonl(path: Path) -> list[tuple[int, dict[str, Any]]]:
    rows: list[tuple[int, dict[str, Any]]] = []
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
            rows.append((line_number, value))
    return rows


def names_from_entries(value: Any, field_name: str) -> set[str]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field_name} must be a non-empty list")
    names: set[str] = set()
    for index, entry in enumerate(value):
        if not isinstance(entry, dict):
            raise ValueError(f"{field_name}[{index}] must be an object")
        name = entry.get("name")
        if not isinstance(name, str) or not name:
            raise ValueError(f"{field_name}[{index}].name must be a non-empty string")
        if name in names:
            raise ValueError(f"{field_name}: duplicate name {name}")
        names.add(name)
    return names


def build_report(taxonomy_path: Path, eval_file: Path) -> dict[str, Any]:
    taxonomy = read_json(taxonomy_path)
    if taxonomy.get("schema_version") != SUPPORTED_SCHEMA:
        raise ValueError(f"{taxonomy_path}: unsupported schema_version")

    eval_name = taxonomy.get("eval_name")
    task_family = taxonomy.get("task_family")
    if not isinstance(eval_name, str) or not eval_name:
        raise ValueError("taxonomy eval_name must be a non-empty string")
    if not isinstance(task_family, str) or not task_family:
        raise ValueError("taxonomy task_family must be a non-empty string")

    allowed = names_from_entries(taxonomy.get("allowed_failure_types"), "allowed_failure_types")
    manual_codes = names_from_entries(taxonomy.get("manual_review_codes"), "manual_review_codes")
    rows = read_jsonl(eval_file)
    counts: Counter[str] = Counter()
    blockers: list[str] = []
    seen_ids: set[str] = set()

    for line_number, row in rows:
        item_id = row.get("id")
        if not isinstance(item_id, str) or not item_id:
            blockers.append(f"{eval_file}:{line_number}: missing string id")
        elif item_id in seen_ids:
            blockers.append(f"{eval_file}:{line_number}: duplicate id {item_id}")
        else:
            seen_ids.add(item_id)

        if row.get("task_family") != task_family:
            blockers.append(f"{eval_file}:{line_number}: task_family must be {task_family}")

        failure_type = row.get("failure_type")
        if not isinstance(failure_type, str) or not failure_type:
            blockers.append(f"{eval_file}:{line_number}: failure_type must be a non-empty string")
            continue
        counts[failure_type] += 1
        if failure_type not in allowed:
            blockers.append(f"{eval_file}:{line_number}: unsupported failure_type {failure_type}")

    return {
        "schema_version": "eval_failure_taxonomy_report_v0",
        "status": "pass" if not blockers else "fail",
        "taxonomy_file": str(taxonomy_path),
        "eval_file": str(eval_file),
        "eval_name": eval_name,
        "task_family": task_family,
        "items": len(rows),
        "allowed_failure_type_count": len(allowed),
        "manual_review_code_count": len(manual_codes),
        "failure_type_counts": dict(sorted(counts.items())),
        "blockers": blockers,
    }


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--taxonomy", required=True, type=Path)
    parser.add_argument("--eval-file", required=True, type=Path)
    parser.add_argument("--report-file", type=Path)
    args = parser.parse_args()

    try:
        report = build_report(args.taxonomy, args.eval_file)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    if args.report_file:
        write_json(args.report_file, report)

    print(f"taxonomy_status: {report['status']}")
    print(f"items: {report['items']}")
    print(f"failure_types: {len(report['failure_type_counts'])}")
    print(f"blockers: {len(report['blockers'])}")
    for blocker in report["blockers"]:
        print(f"blocker: {blocker}")
    if args.report_file:
        print(f"wrote_taxonomy_report: {args.report_file}")
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

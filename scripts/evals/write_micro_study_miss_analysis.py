#!/usr/bin/env python
"""Validate reviewed miss rows and write a micro-study miss-analysis summary."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


SUPPORTED_TAXONOMY_SCHEMA = "eval_failure_taxonomy_v0"
TODO_MARKERS = {"", "TODO", "TBD"}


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


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def taxonomy_names(value: Any, field_name: str) -> set[str]:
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


def manual_review_codes(taxonomy_path: Path) -> set[str]:
    taxonomy = read_json(taxonomy_path)
    if taxonomy.get("schema_version") != SUPPORTED_TAXONOMY_SCHEMA:
        raise ValueError(f"{taxonomy_path}: unsupported schema_version")
    return taxonomy_names(taxonomy.get("manual_review_codes"), "manual_review_codes")


def string_field(row: dict[str, Any], field_name: str, source: str, blockers: list[str]) -> str:
    value = row.get(field_name)
    if not isinstance(value, str) or not value:
        blockers.append(f"{source}: missing string {field_name}")
        return "unknown"
    return value


def incomplete(value: Any) -> bool:
    if not isinstance(value, str):
        return True
    stripped = value.strip()
    return stripped in TODO_MARKERS


def build_analysis(review_queue: Path, taxonomy: Path) -> dict[str, Any]:
    allowed_codes = manual_review_codes(taxonomy)
    rows = read_jsonl(review_queue)
    blockers: list[str] = []
    seen_ids: set[str] = set()
    failure_code_counts: Counter[str] = Counter()
    arm_counts: Counter[str] = Counter()
    initial_failure_counts: Counter[str] = Counter()
    domain_counts: Counter[str] = Counter()
    code_by_arm: dict[str, Counter[str]] = {}

    run_ids: set[str] = set()
    eval_names: set[str] = set()

    for index, row in enumerate(rows, start=1):
        source = f"{review_queue}:{index}"
        row_id = string_field(row, "id", source, blockers)
        if row_id in seen_ids:
            blockers.append(f"{source}: duplicate review id {row_id}")
        seen_ids.add(row_id)

        schema_version = row.get("schema_version")
        if schema_version != "micro_study_review_item_v0":
            blockers.append(f"{source}: expected schema_version micro_study_review_item_v0")

        run_id = row.get("run_id")
        if isinstance(run_id, str) and run_id:
            run_ids.add(run_id)
        eval_name = row.get("eval_name")
        if isinstance(eval_name, str) and eval_name:
            eval_names.add(eval_name)

        arm = string_field(row, "arm", source, blockers)
        domain = str(row.get("domain") or "unknown")
        initial_failure = str(row.get("failure_type") or "unknown")

        review = row.get("review")
        if not isinstance(review, dict):
            blockers.append(f"{source}: review must be an object")
            continue

        failure_code = review.get("failure_code")
        rationale = review.get("rationale")
        next_edit = review.get("next_edit")
        if incomplete(failure_code):
            blockers.append(f"{source}: review.failure_code is incomplete")
            failure_code = "TODO"
        elif failure_code not in allowed_codes:
            blockers.append(f"{source}: unsupported review.failure_code {failure_code}")
        if incomplete(rationale):
            blockers.append(f"{source}: review.rationale is incomplete")
        if incomplete(next_edit):
            blockers.append(f"{source}: review.next_edit is incomplete")

        failure_code_text = str(failure_code)
        failure_code_counts[failure_code_text] += 1
        arm_counts[arm] += 1
        initial_failure_counts[initial_failure] += 1
        domain_counts[domain] += 1
        code_by_arm.setdefault(arm, Counter())[failure_code_text] += 1

    return {
        "schema_version": "micro_study_miss_analysis_v0",
        "status": "pass" if not blockers else "fail",
        "review_queue": str(review_queue),
        "taxonomy": str(taxonomy),
        "run_ids": sorted(run_ids),
        "eval_names": sorted(eval_names),
        "reviewed_misses": len(rows),
        "failure_code_counts": dict(sorted(failure_code_counts.items())),
        "arm_counts": dict(sorted(arm_counts.items())),
        "initial_failure_type_counts": dict(sorted(initial_failure_counts.items())),
        "domain_counts": dict(sorted(domain_counts.items())),
        "failure_code_counts_by_arm": {
            arm: dict(sorted(counts.items())) for arm, counts in sorted(code_by_arm.items())
        },
        "blockers": blockers,
    }


def table_rows(counts: dict[str, Any], left: str, right: str) -> list[str]:
    lines = [
        f"| {left} | {right} |",
        "|---|---:|",
    ]
    if not counts:
        lines.append("| none | 0 |")
        return lines
    for key, count in sorted(counts.items(), key=lambda item: (-int(item[1]), str(item[0]))):
        lines.append(f"| {key} | {count} |")
    return lines


def write_markdown(path: Path, analysis: dict[str, Any]) -> None:
    lines = [
        "# Micro-Study Miss Analysis",
        "",
        f"Status: {analysis['status']}",
        f"Reviewed misses: {analysis['reviewed_misses']}",
        f"Run ids: {', '.join(analysis['run_ids']) if analysis['run_ids'] else 'unknown'}",
        f"Eval names: {', '.join(analysis['eval_names']) if analysis['eval_names'] else 'unknown'}",
        "",
        "## Failure Codes",
        "",
        *table_rows(analysis["failure_code_counts"], "Failure code", "Count"),
        "",
        "## Arms",
        "",
        *table_rows(analysis["arm_counts"], "Arm", "Count"),
        "",
        "## Initial Failure Types",
        "",
        *table_rows(analysis["initial_failure_type_counts"], "Initial failure type", "Count"),
        "",
        "## Domains",
        "",
        *table_rows(analysis["domain_counts"], "Domain", "Count"),
        "",
        "## Blockers",
        "",
    ]
    blockers = analysis.get("blockers")
    if isinstance(blockers, list) and blockers:
        lines.extend(f"- {blocker}" for blocker in blockers)
    else:
        lines.append("- none")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review-queue", required=True, type=Path)
    parser.add_argument("--taxonomy", required=True, type=Path)
    parser.add_argument("--output-json", required=True, type=Path)
    parser.add_argument("--output-md", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    outputs = [args.output_json]
    if args.output_md is not None:
        outputs.append(args.output_md)
    for path in outputs:
        if path.exists() and not args.overwrite:
            print(f"error: {path} already exists; pass --overwrite to replace it")
            return 1

    try:
        analysis = build_analysis(args.review_queue, args.taxonomy)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    write_json(args.output_json, analysis)
    if args.output_md is not None:
        write_markdown(args.output_md, analysis)

    print(f"miss_analysis_status: {analysis['status']}")
    print(f"reviewed_misses: {analysis['reviewed_misses']}")
    print(f"blockers: {len(analysis['blockers'])}")
    print(f"wrote_miss_analysis_json: {args.output_json}")
    if args.output_md is not None:
        print(f"wrote_miss_analysis_md: {args.output_md}")
    for blocker in analysis["blockers"]:
        print(f"blocker: {blocker}")
    return 0 if analysis["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

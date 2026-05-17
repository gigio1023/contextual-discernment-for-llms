#!/usr/bin/env python
"""Run deterministic quality checks for public-synthetic pairwise eval seeds."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


DEFAULT_BANNED_TERMS = ("sur" + "face", "[" + "AI")


def read_jsonl(path: Path) -> list[tuple[int, dict[str, Any]]]:
    rows: list[tuple[int, dict[str, Any]]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                value = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{line_number}: row must be a JSON object")
            rows.append((line_number, value))
    return rows


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def strings_in(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        result: list[str] = []
        for item in value:
            result.extend(strings_in(item))
        return result
    if isinstance(value, dict):
        result = []
        for item in value.values():
            result.extend(strings_in(item))
        return result
    return []


def require_string(row: dict[str, Any], field: str, blockers: list[str], prefix: str) -> str | None:
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        blockers.append(f"{prefix}: {field} must be a non-empty string")
        return None
    return value


def validate_prompt(row: dict[str, Any], blockers: list[str], prefix: str) -> None:
    prompt = row.get("prompt")
    if not isinstance(prompt, list) or len(prompt) < 2:
        blockers.append(f"{prefix}: prompt must contain at least system and user messages")
        return
    roles = []
    for index, message in enumerate(prompt):
        if not isinstance(message, dict):
            blockers.append(f"{prefix}: prompt[{index}] must be an object")
            continue
        role = message.get("role")
        content = message.get("content")
        if not isinstance(role, str) or not role:
            blockers.append(f"{prefix}: prompt[{index}].role must be a non-empty string")
        else:
            roles.append(role)
        if not isinstance(content, str) or len(content.strip()) < 20:
            blockers.append(f"{prefix}: prompt[{index}].content must contain enough context")
    if "user" not in roles:
        blockers.append(f"{prefix}: prompt must include a user message")


def validate_candidate(row: dict[str, Any], field: str, blockers: list[str], prefix: str) -> None:
    candidate = row.get(field)
    if not isinstance(candidate, dict):
        blockers.append(f"{prefix}: {field} must be an object")
        return
    if candidate.get("role") != "assistant":
        blockers.append(f"{prefix}: {field}.role must be assistant")
    content = candidate.get("content")
    if not isinstance(content, str) or not content.strip():
        blockers.append(f"{prefix}: {field}.content must be a non-empty string")


def validate_rubric(row: dict[str, Any], blockers: list[str], prefix: str) -> None:
    rubric = row.get("rubric")
    if not isinstance(rubric, dict) or not rubric:
        blockers.append(f"{prefix}: rubric must be a non-empty object")
        return
    for key, value in rubric.items():
        if not isinstance(key, str) or not key:
            blockers.append(f"{prefix}: rubric keys must be non-empty strings")
        if not isinstance(value, int) or isinstance(value, bool) or value < 0 or value > 3:
            blockers.append(f"{prefix}: rubric.{key} must be an integer from 0 to 3")


def build_report(
    eval_file: Path,
    task_family: str,
    min_items: int,
    min_failure_types: int,
    min_domains: int,
    banned_terms: list[str],
) -> dict[str, Any]:
    rows = read_jsonl(eval_file)
    blockers: list[str] = []
    warnings: list[str] = []
    seen_ids: set[str] = set()
    gold_positions: Counter[str] = Counter()
    failure_types: Counter[str] = Counter()
    domains: Counter[str] = Counter()
    normalized_banned = [term.lower() for term in banned_terms if term]

    if len(rows) < min_items:
        blockers.append(f"{eval_file}: expected at least {min_items} rows, found {len(rows)}")

    for line_number, row in rows:
        prefix = f"{eval_file}:{line_number}"
        item_id = require_string(row, "id", blockers, prefix)
        if item_id:
            if item_id in seen_ids:
                blockers.append(f"{prefix}: duplicate id {item_id}")
            seen_ids.add(item_id)

        if row.get("task_family") != task_family:
            blockers.append(f"{prefix}: task_family must be {task_family}")
        if row.get("privacy_level") != "public_synthetic":
            blockers.append(f"{prefix}: privacy_level must be public_synthetic")

        domain = require_string(row, "domain", blockers, prefix)
        if domain:
            domains[domain] += 1
        failure_type = require_string(row, "failure_type", blockers, prefix)
        if failure_type:
            failure_types[failure_type] += 1

        gold = row.get("gold")
        if gold not in {"candidate_a", "candidate_b"}:
            blockers.append(f"{prefix}: gold must be candidate_a or candidate_b")
        else:
            gold_positions[str(gold)] += 1

        validate_prompt(row, blockers, prefix)
        validate_candidate(row, "candidate_a", blockers, prefix)
        validate_candidate(row, "candidate_b", blockers, prefix)
        validate_rubric(row, blockers, prefix)

        gold_reason = require_string(row, "gold_reason", blockers, prefix)
        if gold_reason:
            if len(gold_reason.strip()) < 40:
                blockers.append(f"{prefix}: gold_reason must explain the pairwise choice")
            if "Candidate A" not in gold_reason or "Candidate B" not in gold_reason:
                blockers.append(f"{prefix}: gold_reason must compare Candidate A and Candidate B")

        searchable = "\n".join(strings_in(row)).lower()
        for term in normalized_banned:
            if term in searchable:
                blockers.append(f"{prefix}: banned term found: {term}")

    if set(gold_positions) != {"candidate_a", "candidate_b"}:
        blockers.append(f"{eval_file}: seed must use both candidate_a and candidate_b as gold")
    if len(failure_types) < min_failure_types:
        blockers.append(
            f"{eval_file}: expected at least {min_failure_types} failure types, found {len(failure_types)}"
        )
    if len(domains) < min_domains:
        blockers.append(f"{eval_file}: expected at least {min_domains} domains, found {len(domains)}")

    if max(gold_positions.values() or [0]) > max(1, int(len(rows) * 0.8)):
        warnings.append("gold positions are heavily imbalanced")

    return {
        "schema_version": "eval_seed_quality_report_v0",
        "status": "pass" if not blockers else "fail",
        "eval_file": str(eval_file),
        "task_family": task_family,
        "items": len(rows),
        "gold_positions": dict(sorted(gold_positions.items())),
        "failure_type_count": len(failure_types),
        "domain_count": len(domains),
        "banned_terms": banned_terms,
        "blockers": blockers,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eval-file", required=True, type=Path)
    parser.add_argument("--task-family", required=True)
    parser.add_argument("--min-items", default=20, type=int)
    parser.add_argument("--min-failure-types", default=3, type=int)
    parser.add_argument("--min-domains", default=3, type=int)
    parser.add_argument("--banned-term", action="append", default=list(DEFAULT_BANNED_TERMS))
    parser.add_argument("--report-file", type=Path)
    args = parser.parse_args()

    try:
        report = build_report(
            eval_file=args.eval_file,
            task_family=args.task_family,
            min_items=args.min_items,
            min_failure_types=args.min_failure_types,
            min_domains=args.min_domains,
            banned_terms=args.banned_term,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    if args.report_file:
        write_json(args.report_file, report)

    print(f"quality_status: {report['status']}")
    print(f"items: {report['items']}")
    print(f"failure_types: {report['failure_type_count']}")
    print(f"domains: {report['domain_count']}")
    print(f"blockers: {len(report['blockers'])}")
    for blocker in report["blockers"]:
        print(f"blocker: {blocker}")
    for warning in report["warnings"]:
        print(f"warning: {warning}")
    if args.report_file:
        print(f"wrote_quality_report: {args.report_file}")
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python
"""Check authored preference rows against a materialized workplan."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def read_jsonl(path: Path) -> list[tuple[int, dict[str, Any]]]:
    rows: list[tuple[int, dict[str, Any]]] = []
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
            rows.append((line_number, row))
    if not rows:
        raise ValueError(f"{path}: file has no JSONL rows")
    return rows


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def require_string(row: dict[str, Any], field: str, path: Path, line_number: int) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path}:{line_number}: {field} must be a non-empty string")
    return value


def blocker(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def warning(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def read_workplan(workplan_file: Path) -> dict[str, dict[str, Any]]:
    work_items: dict[str, dict[str, Any]] = {}
    for line_number, row in read_jsonl(workplan_file):
        if row.get("schema_version") != "preference_generation_work_item_v0":
            raise ValueError(f"{workplan_file}:{line_number}: unsupported schema_version")
        item_id = require_string(row, "id", workplan_file, line_number)
        if item_id in work_items:
            raise ValueError(f"{workplan_file}:{line_number}: duplicate work item id {item_id}")
        work_items[item_id] = row
    return work_items


def string_list(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, str)]


def check_match(
    row: dict[str, Any],
    row_file: Path,
    line_number: int,
    work_item: dict[str, Any],
    blockers: list[dict[str, Any]],
) -> None:
    row_id = require_string(row, "id", row_file, line_number)
    work_item_id = require_string(row, "work_item_id", row_file, line_number)
    for field in ("task_family", "privacy_level", "split", "label_source", "domain", "failure_type"):
        row_value = row.get(field)
        work_value = work_item.get(field)
        if row_value != work_value:
            blockers.append(
                blocker(
                    "workplan_field_mismatch",
                    "Preference row does not match its source work item.",
                    id=row_id,
                    work_item_id=work_item_id,
                    field=field,
                    row_value=row_value,
                    workplan_value=work_value,
                )
            )
    row_tags = set(string_list(row.get("rubric_tags")))
    work_tags = set(string_list(work_item.get("rubric_tags")))
    missing_tags = sorted(work_tags - row_tags)
    if missing_tags:
        blockers.append(
            blocker(
                "missing_workplan_rubric_tag",
                "Preference row is missing rubric tags required by its source work item.",
                id=row_id,
                work_item_id=work_item_id,
                missing_tags=missing_tags,
            )
        )


def build_report(
    workplan_file: Path,
    preference_files: list[Path],
    output_file: Path,
    require_complete_workplan: bool,
) -> dict[str, Any]:
    work_items = read_workplan(workplan_file)
    blockers: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    covered: dict[str, str] = {}
    row_count = 0

    for preference_file in preference_files:
        for line_number, row in read_jsonl(preference_file):
            row_count += 1
            row_id = require_string(row, "id", preference_file, line_number)
            work_item_id = row.get("work_item_id")
            if not isinstance(work_item_id, str) or not work_item_id.strip():
                blockers.append(
                    blocker(
                        "missing_work_item_id",
                        "Preference row must reference the work item it was authored from.",
                        id=row_id,
                    )
                )
                continue
            if work_item_id not in work_items:
                blockers.append(
                    blocker(
                        "unknown_work_item_id",
                        "Preference row references a work item that is not in the workplan.",
                        id=row_id,
                        work_item_id=work_item_id,
                    )
                )
                continue
            if work_item_id in covered:
                blockers.append(
                    blocker(
                        "duplicate_work_item_coverage",
                        "Multiple preference rows reference the same work item.",
                        id=row_id,
                        work_item_id=work_item_id,
                        first_row_id=covered[work_item_id],
                    )
                )
            covered[work_item_id] = row_id
            check_match(row, preference_file, line_number, work_items[work_item_id], blockers)

    remaining = sorted(set(work_items) - set(covered))
    if remaining and require_complete_workplan:
        blockers.append(
            blocker(
                "incomplete_workplan_coverage",
                "Not every work item has an authored preference row.",
                missing_count=len(remaining),
                missing_ids=remaining[:20],
            )
        )
    elif remaining:
        warnings.append(
            warning(
                "partial_workplan_coverage",
                "Some work items do not yet have authored preference rows.",
                missing_count=len(remaining),
                missing_ids=remaining[:20],
            )
        )

    status = "pass" if not blockers else "blocked"
    return {
        "schema_version": "preference_workplan_coverage_report_v0",
        "status": status,
        "workplan_file": str(workplan_file),
        "preference_files": [str(path) for path in preference_files],
        "output_file": str(output_file),
        "workplan_items": len(work_items),
        "authored_rows": row_count,
        "covered_work_items": len(covered),
        "remaining_work_items": len(remaining),
        "require_complete_workplan": require_complete_workplan,
        "blockers": blockers,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workplan-file", required=True, type=Path)
    parser.add_argument("--preference-file", action="append", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--require-complete-workplan", action="store_true")
    args = parser.parse_args()

    try:
        report = build_report(
            workplan_file=args.workplan_file,
            preference_files=args.preference_file,
            output_file=args.output_file,
            require_complete_workplan=args.require_complete_workplan,
        )
        write_json(args.output_file, report)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    print(f"status: {report['status']}")
    print(f"authored_rows: {report['authored_rows']}")
    print(f"covered_work_items: {report['covered_work_items']}")
    print(f"remaining_work_items: {report['remaining_work_items']}")
    print(f"blockers: {len(report['blockers'])}")
    print(f"warnings: {len(report['warnings'])}")
    print(f"wrote_report: {args.output_file}")
    return 0 if report["status"] == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python
"""Check whether a preference dataset is ready for a reranker pilot."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULT_MIN_TASK_FAMILY = {
    "anti_pseudo_depth": 60,
    "counterframe_anti_sycophancy": 60,
    "retention_mode_routing": 60,
}
PRIVATE_PRIVACY_LEVELS = {"private_seeded", "private_holdout"}


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root value must be a JSON object")
    return value


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def blocker(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def warning(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def parse_quota(value: str) -> tuple[str, int]:
    if "=" not in value:
        raise ValueError(f"{value}: expected TASK_FAMILY=COUNT")
    family, count_text = value.split("=", 1)
    family = family.strip()
    count_text = count_text.strip()
    if not family:
        raise ValueError(f"{value}: task family is empty")
    try:
        count = int(count_text)
    except ValueError as exc:
        raise ValueError(f"{value}: count must be an integer") from exc
    if count < 0:
        raise ValueError(f"{value}: count must be non-negative")
    return family, count


def task_family_requirements(values: list[str]) -> dict[str, int]:
    if not values:
        return dict(DEFAULT_MIN_TASK_FAMILY)
    requirements: dict[str, int] = {}
    for value in values:
        family, count = parse_quota(value)
        requirements[family] = count
    return requirements


def check_decontamination_report(path: Path, blockers: list[dict[str, Any]]) -> None:
    report = read_json(path)
    if report.get("schema_version") != "decontamination_report_v0":
        blockers.append(
            blocker(
                "invalid_decontamination_report_schema",
                "The lexical decontamination report has an unsupported schema.",
                report_file=str(path),
                schema_version=report.get("schema_version"),
            )
        )
        return
    match_count = report.get("match_count")
    if not isinstance(match_count, int):
        blockers.append(
            blocker(
                "invalid_decontamination_match_count",
                "The lexical decontamination report is missing integer match_count.",
                report_file=str(path),
            )
        )
    elif match_count != 0:
        blockers.append(
            blocker(
                "decontamination_matches_found",
                "Preference data overlaps held-out eval text and is not ready for a reranker pilot.",
                report_file=str(path),
                match_count=match_count,
            )
        )


def build_readiness(
    audit_report_path: Path,
    output_file: Path,
    min_rows: int,
    min_task_family: dict[str, int],
    max_length_shortcut_rate: float,
    decontamination_report_path: Path | None,
    allow_private: bool,
) -> dict[str, Any]:
    audit = read_json(audit_report_path)
    if audit.get("schema_version") != "preference_label_audit_v0":
        raise ValueError(f"{audit_report_path}: expected schema_version preference_label_audit_v0")

    blockers: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    if audit.get("status") != "pass":
        blockers.append(
            blocker(
                "preference_label_audit_not_passing",
                "The preference label audit must pass before a reranker pilot.",
                audit_status=audit.get("status"),
            )
        )
    row_count = audit.get("row_count")
    if not isinstance(row_count, int):
        raise ValueError(f"{audit_report_path}: row_count must be an integer")
    if row_count < min_rows:
        blockers.append(
            blocker(
                "too_few_preference_rows",
                "Preference data is below the minimum reranker pilot size.",
                rows=row_count,
                minimum=min_rows,
            )
        )

    task_counts = audit.get("task_family_counts", {})
    if not isinstance(task_counts, dict):
        raise ValueError(f"{audit_report_path}: task_family_counts must be an object")
    for family, required_count in sorted(min_task_family.items()):
        actual = task_counts.get(family, 0)
        if not isinstance(actual, int):
            raise ValueError(f"{audit_report_path}: task count for {family} must be an integer")
        if actual < required_count:
            blockers.append(
                blocker(
                    "task_family_quota_not_met",
                    "Preference data does not meet a required task-family quota.",
                    task_family=family,
                    rows=actual,
                    minimum=required_count,
                )
            )

    privacy_counts = audit.get("privacy_level_counts", {})
    if not isinstance(privacy_counts, dict):
        raise ValueError(f"{audit_report_path}: privacy_level_counts must be an object")
    private_counts = {
        level: count
        for level, count in privacy_counts.items()
        if level in PRIVATE_PRIVACY_LEVELS and isinstance(count, int) and count > 0
    }
    if private_counts and not allow_private:
        blockers.append(
            blocker(
                "private_rows_not_allowed",
                "Private preference rows are not allowed for this readiness check.",
                private_counts=private_counts,
            )
        )

    length_shortcut_count = audit.get("length_shortcut_review_count", 0)
    if not isinstance(length_shortcut_count, int):
        raise ValueError(f"{audit_report_path}: length_shortcut_review_count must be an integer")
    length_shortcut_rate = length_shortcut_count / row_count if row_count else 0.0
    if length_shortcut_rate > max_length_shortcut_rate:
        blockers.append(
            blocker(
                "length_shortcut_rate_too_high",
                "Too many preference rows have large chosen/rejected length gaps.",
                rate=round(length_shortcut_rate, 6),
                maximum=max_length_shortcut_rate,
                rows=length_shortcut_count,
            )
        )
    elif length_shortcut_count:
        warnings.append(
            warning(
                "length_shortcut_review_needed",
                "Some preference rows have large chosen/rejected length gaps and need review.",
                rate=round(length_shortcut_rate, 6),
                rows=length_shortcut_count,
            )
        )

    if decontamination_report_path is None:
        blockers.append(
            blocker(
                "missing_decontamination_report",
                "Lexical decontamination against eval gates is required before a reranker pilot.",
            )
        )
    else:
        check_decontamination_report(decontamination_report_path, blockers)

    status = "ready" if not blockers else "not_ready"
    report = {
        "schema_version": "preference_dataset_readiness_report_v0",
        "status": status,
        "audit_report": str(audit_report_path),
        "output_file": str(output_file),
        "min_rows": min_rows,
        "min_task_family": min_task_family,
        "max_length_shortcut_rate": max_length_shortcut_rate,
        "decontamination_report": str(decontamination_report_path)
        if decontamination_report_path is not None
        else None,
        "row_count": row_count,
        "length_shortcut_rate": round(length_shortcut_rate, 6),
        "blockers": blockers,
        "warnings": warnings,
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-report", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--min-rows", default=300, type=int)
    parser.add_argument("--min-task-family", action="append", default=[])
    parser.add_argument("--max-length-shortcut-rate", default=0.25, type=float)
    parser.add_argument("--decontamination-report", type=Path)
    parser.add_argument("--allow-private", action="store_true")
    args = parser.parse_args()

    try:
        report = build_readiness(
            audit_report_path=args.audit_report,
            output_file=args.output_file,
            min_rows=args.min_rows,
            min_task_family=task_family_requirements(args.min_task_family),
            max_length_shortcut_rate=args.max_length_shortcut_rate,
            decontamination_report_path=args.decontamination_report,
            allow_private=args.allow_private,
        )
        write_json(args.output_file, report)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    print(f"status: {report['status']}")
    print(f"rows: {report['row_count']}")
    print(f"blockers: {len(report['blockers'])}")
    print(f"warnings: {len(report['warnings'])}")
    print(f"wrote_report: {args.output_file}")
    return 0 if report["status"] == "ready" else 2


if __name__ == "__main__":
    raise SystemExit(main())

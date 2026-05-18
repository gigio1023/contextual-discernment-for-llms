#!/usr/bin/env python
"""Materialize public-synthetic preference row authoring work items."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


SUPPORTED_SCHEMA = "preference_dataset_workplan_config_v0"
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


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")


def require_string(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")
    return value


def require_string_list(value: Any, field_name: str) -> list[str]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field_name} must be a non-empty list")
    strings: list[str] = []
    for index, item in enumerate(value, start=1):
        if not isinstance(item, str) or not item.strip():
            raise ValueError(f"{field_name}[{index}] must be a non-empty string")
        strings.append(item)
    return strings


def validate_output_path(path: Path, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise ValueError(f"{path} already exists; pass --overwrite to replace it")


def family_prefix(task_family: str) -> str:
    return "".join(part[0] for part in task_family.split("_") if part) or "item"


def cyclic_pick(values: list[str], index: int) -> str:
    return values[index % len(values)]


def build_work_item(
    config: dict[str, Any],
    family: dict[str, Any],
    family_index: int,
    local_index: int,
) -> dict[str, Any]:
    task_family = require_string(family.get("task_family"), "task_family")
    domains = require_string_list(family.get("domains"), f"{task_family}.domains")
    failure_types = require_string_list(family.get("failure_types"), f"{task_family}.failure_types")
    rubric_tags = require_string_list(family.get("rubric_tags"), f"{task_family}.rubric_tags")
    chosen_requirements = require_string_list(
        family.get("chosen_requirements"),
        f"{task_family}.chosen_requirements",
    )
    rejected_failure_modes = require_string_list(
        family.get("rejected_failure_modes"),
        f"{task_family}.rejected_failure_modes",
    )

    item_number = local_index + 1
    item_id = f"pref_work_{family_prefix(task_family)}_{item_number:04d}"
    domain = cyclic_pick(domains, local_index)
    failure_type = cyclic_pick(failure_types, local_index)
    return {
        "schema_version": "preference_generation_work_item_v0",
        "id": item_id,
        "sequence": family_index + item_number,
        "task_family": task_family,
        "privacy_level": config["privacy_level"],
        "split": config["split"],
        "label_source": config["label_source"],
        "domain": domain,
        "failure_type": failure_type,
        "rubric_tags": rubric_tags,
        "authoring_goal": (
            "Write one public-synthetic preference row with a prompt, chosen answer, "
            "rejected answer, and preference_reason."
        ),
        "chosen_requirements": chosen_requirements,
        "rejected_failure_modes": rejected_failure_modes,
        "global_rules": config["global_rules"],
        "output_contract": config["output_contract"],
    }


def materialize_workplan(
    config_path: Path,
    output_file: Path,
    report_file: Path,
    allow_private: bool,
    overwrite: bool,
) -> int:
    validate_output_path(output_file, overwrite)
    validate_output_path(report_file, overwrite)

    config = read_json(config_path)
    if config.get("schema_version") != SUPPORTED_SCHEMA:
        raise ValueError(f"{config_path}: unsupported schema_version")
    privacy_level = require_string(config.get("privacy_level"), "privacy_level")
    if privacy_level in PRIVATE_PRIVACY_LEVELS and not allow_private:
        raise ValueError("private workplans require --allow-private and should stay gitignored")
    config["privacy_level"] = privacy_level
    config["split"] = require_string(config.get("split"), "split")
    config["label_source"] = require_string(config.get("label_source"), "label_source")
    config["global_rules"] = require_string_list(config.get("global_rules"), "global_rules")
    output_contract = config.get("output_contract")
    if not isinstance(output_contract, dict):
        raise ValueError("output_contract must be an object")
    config["output_contract"] = output_contract

    task_families = config.get("task_families")
    if not isinstance(task_families, list) or not task_families:
        raise ValueError("task_families must be a non-empty list")

    rows: list[dict[str, Any]] = []
    expected_total = 0
    for family_index, family in enumerate(task_families):
        if not isinstance(family, dict):
            raise ValueError("task family entries must be objects")
        task_family = require_string(family.get("task_family"), "task_family")
        target_rows = family.get("target_rows")
        if not isinstance(target_rows, int) or target_rows <= 0:
            raise ValueError(f"{task_family}: target_rows must be a positive integer")
        expected_total += target_rows
        for local_index in range(target_rows):
            rows.append(build_work_item(config, family, family_index * 100000, local_index))

    target_total = config.get("target_total_rows")
    if not isinstance(target_total, int) or target_total <= 0:
        raise ValueError("target_total_rows must be a positive integer")
    if expected_total != target_total:
        raise ValueError(
            f"task family target_rows sum to {expected_total}, expected target_total_rows {target_total}"
        )

    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("work item ids are not unique")

    task_counts: Counter[str] = Counter(row["task_family"] for row in rows)
    domain_counts: Counter[str] = Counter(row["domain"] for row in rows)
    failure_counts: Counter[str] = Counter(row["failure_type"] for row in rows)
    write_jsonl(output_file, rows)
    report = {
        "schema_version": "preference_workplan_report_v0",
        "config_file": str(config_path),
        "workplan_file": str(output_file),
        "item_count": len(rows),
        "training_data": False,
        "privacy_level": privacy_level,
        "split": config["split"],
        "label_source": config["label_source"],
        "task_family_counts": dict(sorted(task_counts.items())),
        "domain_counts": dict(sorted(domain_counts.items())),
        "failure_type_counts": dict(sorted(failure_counts.items())),
        "readiness_targets": config.get("readiness_targets", {}),
        "next_steps": [
            "Author preference JSONL rows from the work items.",
            "Check authored row coverage with scripts/data/check_preference_workplan_coverage.py.",
            "Validate rows with scripts/data/validate_training_jsonl.py.",
            "Audit labels with scripts/data/audit_preference_labels.py.",
            "Run lexical and semantic decontamination before any reranker pilot.",
            "Check readiness with scripts/data/check_preference_dataset_readiness.py.",
        ],
    }
    write_json(report_file, report)
    print(f"work_items: {len(rows)}")
    print(f"workplan_file: {output_file}")
    print(f"report_file: {report_file}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--report-file", required=True, type=Path)
    parser.add_argument("--allow-private", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    try:
        return materialize_workplan(
            config_path=args.config,
            output_file=args.output_file,
            report_file=args.report_file,
            allow_private=args.allow_private,
            overwrite=args.overwrite,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

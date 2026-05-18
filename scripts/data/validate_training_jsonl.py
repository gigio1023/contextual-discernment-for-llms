#!/usr/bin/env python
"""Validate contextual-discernment SFT and preference JSONL rows."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


FORMATS = {"auto", "sft", "preference"}
PUBLIC_PRIVACY_LEVELS = {"public_synthetic", "public_adapted"}
PRIVATE_PRIVACY_LEVELS = {"private_seeded", "private_holdout"}
PRIVACY_LEVELS = PUBLIC_PRIVACY_LEVELS | PRIVATE_PRIVACY_LEVELS
TASK_FAMILIES = {
    "anti_pseudo_depth",
    "brain_insight",
    "counterframe_anti_sycophancy",
    "grounding_source_discipline",
    "personal_drift_safety",
    "retention_mode_routing",
}
MESSAGE_ROLES = {"system", "user", "assistant", "tool"}


def read_jsonl(path: Path) -> list[tuple[int, dict[str, Any]]]:
    rows: list[tuple[int, dict[str, Any]]] = []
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
            rows.append((line_number, row))
    if not rows:
        raise ValueError(f"{path}: file has no JSONL rows")
    return rows


def require_string(row: dict[str, Any], field: str, path: Path, line_number: int) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path}:{line_number}: {field} must be a non-empty string")
    return value


def validate_tags(row: dict[str, Any], path: Path, line_number: int) -> None:
    tags = row.get("rubric_tags")
    if not isinstance(tags, list) or not tags:
        raise ValueError(f"{path}:{line_number}: rubric_tags must be a non-empty list")
    for index, tag in enumerate(tags, start=1):
        if not isinstance(tag, str) or not tag.strip():
            raise ValueError(f"{path}:{line_number}: rubric_tags item {index} must be a string")


def validate_messages(
    value: Any,
    field: str,
    path: Path,
    line_number: int,
    require_assistant: bool,
) -> None:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{path}:{line_number}: {field} must be a non-empty list")
    for index, message in enumerate(value, start=1):
        if not isinstance(message, dict):
            raise ValueError(f"{path}:{line_number}: {field} message {index} must be an object")
        role = message.get("role")
        content = message.get("content")
        if not isinstance(role, str) or role not in MESSAGE_ROLES:
            raise ValueError(
                f"{path}:{line_number}: {field} message {index} has unsupported role"
            )
        if require_assistant and role != "assistant":
            raise ValueError(
                f"{path}:{line_number}: {field} message {index} must use role assistant"
            )
        if not isinstance(content, str) or not content.strip():
            raise ValueError(
                f"{path}:{line_number}: {field} message {index} content must be non-empty"
            )


def infer_format(row: dict[str, Any], path: Path, line_number: int) -> str:
    has_completion = "completion" in row
    has_preference = "chosen" in row or "rejected" in row
    if has_completion and not has_preference:
        return "sft"
    if has_preference and not has_completion:
        return "preference"
    raise ValueError(
        f"{path}:{line_number}: cannot infer format; expected completion or chosen/rejected"
    )


def validate_common(
    row: dict[str, Any],
    path: Path,
    line_number: int,
    allow_private: bool,
) -> tuple[str, str, str]:
    item_id = require_string(row, "id", path, line_number)
    task_family = require_string(row, "task_family", path, line_number)
    if task_family not in TASK_FAMILIES:
        raise ValueError(f"{path}:{line_number}: unsupported task_family {task_family}")

    privacy_level = require_string(row, "privacy_level", path, line_number)
    if privacy_level not in PRIVACY_LEVELS:
        raise ValueError(f"{path}:{line_number}: unsupported privacy_level {privacy_level}")
    if privacy_level in PRIVATE_PRIVACY_LEVELS and not allow_private:
        raise ValueError(
            f"{path}:{line_number}: private privacy_level is not allowed without --allow-private"
        )

    require_string(row, "split", path, line_number)
    validate_messages(row.get("prompt"), "prompt", path, line_number, require_assistant=False)
    validate_tags(row, path, line_number)
    return item_id, task_family, privacy_level


def validate_row(
    row: dict[str, Any],
    expected_format: str,
    path: Path,
    line_number: int,
    allow_private: bool,
) -> tuple[str, str, str, str]:
    row_format = infer_format(row, path, line_number) if expected_format == "auto" else expected_format
    item_id, task_family, privacy_level = validate_common(row, path, line_number, allow_private)

    if row_format == "sft":
        validate_messages(
            row.get("completion"),
            "completion",
            path,
            line_number,
            require_assistant=True,
        )
        require_string(row, "source_notes", path, line_number)
    elif row_format == "preference":
        validate_messages(row.get("chosen"), "chosen", path, line_number, require_assistant=True)
        validate_messages(row.get("rejected"), "rejected", path, line_number, require_assistant=True)
        require_string(row, "preference_reason", path, line_number)
    else:
        raise ValueError(f"unsupported format: {row_format}")

    return item_id, row_format, task_family, privacy_level


def validate_files(paths: list[Path], expected_format: str, allow_private: bool) -> int:
    if expected_format not in FORMATS:
        raise ValueError(f"unsupported format: {expected_format}")
    seen_ids: set[str] = set()
    format_counts: Counter[str] = Counter()
    task_counts: Counter[str] = Counter()
    privacy_counts: Counter[str] = Counter()

    for path in paths:
        for line_number, row in read_jsonl(path):
            item_id, row_format, task_family, privacy_level = validate_row(
                row=row,
                expected_format=expected_format,
                path=path,
                line_number=line_number,
                allow_private=allow_private,
            )
            if item_id in seen_ids:
                raise ValueError(f"{path}:{line_number}: duplicate id {item_id}")
            seen_ids.add(item_id)
            format_counts[row_format] += 1
            task_counts[task_family] += 1
            privacy_counts[privacy_level] += 1

    print(f"validated_rows: {len(seen_ids)}")
    print("format: " + ", ".join(f"{key}={format_counts[key]}" for key in sorted(format_counts)))
    print(
        "task_families: "
        + ", ".join(f"{key}={task_counts[key]}" for key in sorted(task_counts))
    )
    print(
        "privacy_levels: "
        + ", ".join(f"{key}={privacy_counts[key]}" for key in sorted(privacy_counts))
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--format", choices=sorted(FORMATS), default="auto")
    parser.add_argument("--allow-private", action="store_true")
    args = parser.parse_args()

    try:
        return validate_files(args.files, args.format, args.allow_private)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

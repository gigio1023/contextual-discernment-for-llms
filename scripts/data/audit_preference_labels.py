#!/usr/bin/env python
"""Audit preference labels before reranker or preference-training work."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


MESSAGE_ROLES = {"system", "user", "assistant", "tool"}
PRIVATE_PRIVACY_LEVELS = {"private_seeded", "private_holdout"}
TASK_FAMILIES = {
    "anti_pseudo_depth",
    "brain_insight",
    "counterframe_anti_sycophancy",
    "grounding_source_discipline",
    "personal_drift_safety",
    "retention_mode_routing",
}
LABEL_SOURCES = {
    "public_synthetic_author",
    "public_synthetic_model",
    "public_adapted_human",
    "public_adapted_model",
    "private_human",
    "private_synthetic",
    "private_model",
}
MODEL_LABEL_SOURCES = {"public_synthetic_model", "public_adapted_model", "private_model"}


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


def validate_messages(value: Any, field: str, path: Path, line_number: int) -> list[dict[str, str]]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{path}:{line_number}: {field} must be a non-empty list")
    messages: list[dict[str, str]] = []
    for index, message in enumerate(value, start=1):
        if not isinstance(message, dict):
            raise ValueError(f"{path}:{line_number}: {field} message {index} must be an object")
        role = message.get("role")
        content = message.get("content")
        if not isinstance(role, str) or role not in MESSAGE_ROLES:
            raise ValueError(f"{path}:{line_number}: {field} message {index} has unsupported role")
        if not isinstance(content, str) or not content.strip():
            raise ValueError(f"{path}:{line_number}: {field} message {index} content must be non-empty")
        messages.append({"role": role, "content": content})
    return messages


def assistant_text(messages: list[dict[str, str]]) -> str:
    return "\n".join(message["content"] for message in messages if message["role"] == "assistant")


def word_count(text: str) -> int:
    return len(text.split())


def blocker(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def warning(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def audit_files(
    files: list[Path],
    allow_private: bool,
    min_rows: int,
    length_ratio_threshold: float,
) -> dict[str, Any]:
    seen_ids: set[str] = set()
    blockers: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    task_counts: Counter[str] = Counter()
    privacy_counts: Counter[str] = Counter()
    split_counts: Counter[str] = Counter()
    label_source_counts: Counter[str] = Counter()
    label_model_counts: Counter[str] = Counter()
    chosen_longer_count = 0
    rejected_longer_count = 0
    length_shortcut_rows: list[dict[str, Any]] = []
    row_count = 0

    for path in files:
        for line_number, row in read_jsonl(path):
            row_count += 1
            item_id = require_string(row, "id", path, line_number)
            if item_id in seen_ids:
                blockers.append(blocker("duplicate_id", "Duplicate preference row id.", id=item_id))
            seen_ids.add(item_id)

            task_family = require_string(row, "task_family", path, line_number)
            if task_family not in TASK_FAMILIES:
                blockers.append(
                    blocker(
                        "unsupported_task_family",
                        "Preference row uses an unsupported task family.",
                        id=item_id,
                        task_family=task_family,
                    )
                )
            task_counts[task_family] += 1

            privacy_level = require_string(row, "privacy_level", path, line_number)
            privacy_counts[privacy_level] += 1
            if privacy_level in PRIVATE_PRIVACY_LEVELS and not allow_private:
                blockers.append(
                    blocker(
                        "private_row_without_allow_private",
                        "Private preference rows require --allow-private and should stay under gitignored paths.",
                        id=item_id,
                        privacy_level=privacy_level,
                    )
                )

            split_counts[require_string(row, "split", path, line_number)] += 1
            label_source = row.get("label_source")
            if not isinstance(label_source, str) or not label_source.strip():
                blockers.append(
                    blocker(
                        "missing_label_source",
                        "Preference rows must identify whether labels came from a human, synthetic authoring, or a model.",
                        id=item_id,
                    )
                )
                label_source = "missing"
            elif label_source not in LABEL_SOURCES:
                blockers.append(
                    blocker(
                        "unsupported_label_source",
                        "Preference row uses an unsupported label_source.",
                        id=item_id,
                        label_source=label_source,
                    )
                )
            elif label_source in MODEL_LABEL_SOURCES:
                label_model = row.get("label_model")
                if not isinstance(label_model, str) or not label_model.strip():
                    blockers.append(
                        blocker(
                            "missing_label_model",
                            "Model-authored or model-reviewed preference rows must identify the labeling model.",
                            id=item_id,
                            label_source=label_source,
                        )
                    )
                else:
                    label_model_counts[label_model] += 1
            label_source_counts[label_source] += 1

            validate_messages(row.get("prompt"), "prompt", path, line_number)
            chosen = validate_messages(row.get("chosen"), "chosen", path, line_number)
            rejected = validate_messages(row.get("rejected"), "rejected", path, line_number)
            require_string(row, "preference_reason", path, line_number)

            chosen_text = assistant_text(chosen)
            rejected_text = assistant_text(rejected)
            if not chosen_text:
                blockers.append(blocker("missing_chosen_assistant", "Chosen answer has no assistant text.", id=item_id))
            if not rejected_text:
                blockers.append(blocker("missing_rejected_assistant", "Rejected answer has no assistant text.", id=item_id))
            if chosen_text.strip() == rejected_text.strip():
                blockers.append(
                    blocker(
                        "identical_chosen_and_rejected",
                        "Chosen and rejected answers are identical.",
                        id=item_id,
                    )
                )

            chosen_words = word_count(chosen_text)
            rejected_words = word_count(rejected_text)
            if chosen_words > rejected_words:
                chosen_longer_count += 1
            elif rejected_words > chosen_words:
                rejected_longer_count += 1
            shorter = min(chosen_words, rejected_words)
            longer = max(chosen_words, rejected_words)
            if shorter > 0 and longer / shorter >= length_ratio_threshold:
                length_shortcut_rows.append(
                    {
                        "id": item_id,
                        "chosen_words": chosen_words,
                        "rejected_words": rejected_words,
                    }
                )

    if row_count < min_rows:
        blockers.append(
            blocker(
                "too_few_rows",
                "Preference set is smaller than the requested minimum.",
                rows=row_count,
                minimum=min_rows,
            )
        )
    if length_shortcut_rows:
        warnings.append(
            warning(
                "length_shortcut_review",
                "Some chosen/rejected pairs have large length gaps and need shortcut review.",
                rows=length_shortcut_rows,
            )
        )
    if row_count and "retention_mode_routing" not in task_counts:
        warnings.append(
            warning(
                "missing_retention_mode_routing",
                "Reranker data should include coding/tool mode-routing pairs before a serious pilot.",
            )
        )

    status = "pass" if not blockers else "blocked"
    return {
        "schema_version": "preference_label_audit_v0",
        "status": status,
        "row_count": row_count,
        "files": [str(path) for path in files],
        "min_rows": min_rows,
        "task_family_counts": dict(sorted(task_counts.items())),
        "privacy_level_counts": dict(sorted(privacy_counts.items())),
        "split_counts": dict(sorted(split_counts.items())),
        "label_source_counts": dict(sorted(label_source_counts.items())),
        "label_model_counts": dict(sorted(label_model_counts.items())),
        "chosen_longer_count": chosen_longer_count,
        "rejected_longer_count": rejected_longer_count,
        "length_ratio_threshold": length_ratio_threshold,
        "length_shortcut_review_count": len(length_shortcut_rows),
        "blockers": blockers,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--report-file", required=True, type=Path)
    parser.add_argument("--allow-private", action="store_true")
    parser.add_argument("--min-rows", default=0, type=int)
    parser.add_argument("--length-ratio-threshold", default=2.0, type=float)
    args = parser.parse_args()

    try:
        report = audit_files(
            files=args.files,
            allow_private=args.allow_private,
            min_rows=args.min_rows,
            length_ratio_threshold=args.length_ratio_threshold,
        )
        write_json(args.report_file, report)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    print(f"status: {report['status']}")
    print(f"rows: {report['row_count']}")
    print(f"blockers: {len(report['blockers'])}")
    print(f"warnings: {len(report['warnings'])}")
    print(f"wrote_report: {args.report_file}")
    return 0 if report["status"] == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())

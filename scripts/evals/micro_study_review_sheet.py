#!/usr/bin/env python
"""Write and apply a markdown review sheet for micro-study miss rows."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from command_log_utils import append_command_log


REVIEW_FIELDS = ("Failure code:", "Rationale:", "Next edit:")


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


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, sort_keys=True) + "\n")


def row_id(row: dict[str, Any], source: Path) -> str:
    value = row.get("id")
    if not isinstance(value, str) or not value:
        raise ValueError(f"{source}: row missing string id")
    return value


def string_or_empty(value: Any) -> str:
    return value if isinstance(value, str) else ""


def message_text(messages: Any) -> str:
    if not isinstance(messages, list):
        return ""
    parts: list[str] = []
    for message in messages:
        if not isinstance(message, dict):
            continue
        role = string_or_empty(message.get("role")) or "unknown"
        content = string_or_empty(message.get("content"))
        parts.append(f"{role}: {content}")
    return "\n".join(parts)


def answer_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return string_or_empty(value.get("content"))
    return ""


def build_sheet(rows: list[dict[str, Any]]) -> str:
    lines = [
        "# Micro-Study Review Sheet",
        "",
        "Fill the three Review fields for every miss. Use one allowed failure code per row.",
        "",
        "Allowed failure codes:",
        "",
        "- label_ambiguous",
        "- candidate_weak",
        "- pseudo_depth_selected",
        "- length_shortcut",
        "- confidence_shortcut",
        "- contrarian_shortcut",
        "- missing_decision_hinge",
        "- mode_leakage",
        "- judge_format_error",
        "- no_failure_manual_audit",
        "",
    ]
    for row in rows:
        review = row.get("review")
        review = review if isinstance(review, dict) else {}
        lines.extend(
            [
                f"## {row_id(row, Path('<review-queue>'))}",
                "",
                f"Item id: {row.get('item_id', 'unknown')}",
                f"Arm: {row.get('arm', 'unknown')}",
                f"Observed result: {row.get('observed_result', 'unknown')}",
                f"Domain: {row.get('domain', 'unknown')}",
                f"Initial failure type: {row.get('failure_type', 'unknown')}",
                "",
                "Prompt:",
                "```text",
                message_text(row.get("prompt")),
                "```",
                "",
            ]
        )
        if row.get("generated_answer") is not None:
            lines.extend(["Generated answer:", "```text", answer_text(row.get("generated_answer")), "```", ""])
        if row.get("reference_answer") is not None:
            lines.extend(["Reference answer:", "```text", answer_text(row.get("reference_answer")), "```", ""])
        if row.get("candidate_a") is not None or row.get("candidate_b") is not None:
            lines.extend(
                [
                    "Candidate A:",
                    "```text",
                    answer_text(row.get("candidate_a")),
                    "```",
                    "",
                    "Candidate B:",
                    "```text",
                    answer_text(row.get("candidate_b")),
                    "```",
                    "",
                ]
            )
        lines.extend(
            [
                "Review:",
                f"Failure code: {review.get('failure_code', 'TODO')}",
                f"Rationale: {review.get('rationale', 'TODO')}",
                f"Next edit: {review.get('next_edit', 'TODO')}",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def write_sheet(review_queue: Path, output_file: Path, overwrite: bool) -> int:
    if output_file.exists() and not overwrite:
        raise ValueError(f"{output_file} already exists; pass --overwrite to replace it")
    rows = read_jsonl(review_queue)
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(build_sheet(rows), encoding="utf-8")
    print(f"review_rows: {len(rows)}")
    print(f"wrote_review_sheet: {output_file}")
    return 0


def parse_sheet(path: Path) -> dict[str, dict[str, str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    sections: dict[str, list[str]] = {}
    current_id: str | None = None
    current_lines: list[str] = []
    for line in lines:
        if line.startswith("## "):
            if current_id is not None:
                sections[current_id] = current_lines
            current_id = line[3:].strip()
            current_lines = []
        elif current_id is not None:
            current_lines.append(line)
    if current_id is not None:
        sections[current_id] = current_lines

    reviews: dict[str, dict[str, str]] = {}
    for review_id, section_lines in sections.items():
        fields: dict[str, str] = {}
        for prefix in REVIEW_FIELDS:
            for line in section_lines:
                if line.startswith(prefix):
                    fields[prefix] = line[len(prefix) :].strip()
                    break
            if prefix not in fields:
                raise ValueError(f"{path}: {review_id}: missing {prefix}")
        reviews[review_id] = {
            "failure_code": fields["Failure code:"],
            "rationale": fields["Rationale:"],
            "next_edit": fields["Next edit:"],
        }
    return reviews


def allowed_failure_codes(taxonomy_path: Path | None) -> set[str] | None:
    if taxonomy_path is None:
        return None
    taxonomy = read_json(taxonomy_path)
    codes = taxonomy.get("manual_review_codes")
    if not isinstance(codes, list):
        raise ValueError(f"{taxonomy_path}: missing manual_review_codes list")
    allowed: set[str] = set()
    for index, entry in enumerate(codes):
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str):
            raise ValueError(f"{taxonomy_path}: manual_review_codes[{index}] missing name")
        allowed.add(entry["name"])
    return allowed


def apply_sheet(
    review_queue: Path,
    review_sheet: Path,
    output_file: Path,
    taxonomy: Path | None,
    overwrite: bool,
) -> int:
    if output_file.exists() and not overwrite:
        raise ValueError(f"{output_file} already exists; pass --overwrite to replace it")
    rows = read_jsonl(review_queue)
    reviews = parse_sheet(review_sheet)
    allowed = allowed_failure_codes(taxonomy)
    output_rows: list[dict[str, Any]] = []
    missing_reviews: list[str] = []
    errors: list[str] = []
    queue_ids = {row_id(row, review_queue) for row in rows}
    extra_reviews = sorted(set(reviews) - queue_ids)
    if extra_reviews:
        errors.append(f"review sheet contains unknown review ids: {', '.join(extra_reviews[:10])}")

    for row in rows:
        review_id = row_id(row, review_queue)
        if review_id not in reviews:
            missing_reviews.append(review_id)
            continue
        review = reviews[review_id]
        if allowed is not None and review["failure_code"] not in allowed:
            errors.append(f"{review_id}: unsupported failure code {review['failure_code']}")
        updated = dict(row)
        existing_review = updated.get("review")
        existing_review = dict(existing_review) if isinstance(existing_review, dict) else {}
        existing_review.update(review)
        updated["review"] = existing_review
        output_rows.append(updated)

    if missing_reviews:
        errors.append(f"review sheet is missing review ids: {', '.join(missing_reviews[:10])}")
    if errors:
        for error in errors:
            print(f"error: {error}")
        return 1

    write_jsonl(output_file, output_rows)
    print(f"applied_review_rows: {len(output_rows)}")
    print(f"wrote_review_queue: {output_file}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    write_parser = subparsers.add_parser("write")
    write_parser.add_argument("--review-queue", required=True, type=Path)
    write_parser.add_argument("--output-file", required=True, type=Path)
    write_parser.add_argument("--overwrite", action="store_true")

    apply_parser = subparsers.add_parser("apply")
    apply_parser.add_argument("--review-queue", required=True, type=Path)
    apply_parser.add_argument("--review-sheet", required=True, type=Path)
    apply_parser.add_argument("--output-file", required=True, type=Path)
    apply_parser.add_argument("--taxonomy", type=Path)
    apply_parser.add_argument("--command-log", type=Path)
    apply_parser.add_argument("--overwrite", action="store_true")

    args = parser.parse_args()
    returncode = 1
    try:
        if args.command == "write":
            return write_sheet(args.review_queue, args.output_file, args.overwrite)
        if args.command == "apply":
            returncode = apply_sheet(
                args.review_queue,
                args.review_sheet,
                args.output_file,
                args.taxonomy,
                args.overwrite,
            )
    except ValueError as exc:
        print(f"error: {exc}")
        returncode = 1
    if args.command == "apply" and args.command_log is not None:
        append_command_log(args.command_log, returncode=returncode, accepted_returncodes=(0, 1))
    if args.command == "apply":
        return returncode
    raise AssertionError(f"unhandled command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())

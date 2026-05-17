#!/usr/bin/env python
"""Check provider-bound prompt batches for hidden eval schema leakage."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULT_HIDDEN_TOKENS = (
    "candidate_a",
    "candidate_b",
    "gold_reason",
    "gold_candidate",
    "gold_answer",
    "option_map",
)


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


def check_batch_file(path: Path, hidden_tokens: tuple[str, ...]) -> dict[str, Any]:
    rows = read_jsonl(path)
    hits: list[dict[str, Any]] = []
    blockers: list[str] = []
    message_count = 0

    for line_number, row in rows:
        item_id = row.get("id")
        if not isinstance(item_id, str) or not item_id:
            blockers.append(f"{path}:{line_number}: missing string id")
            item_id = "<unknown>"

        messages = row.get("messages")
        if not isinstance(messages, list) or not messages:
            blockers.append(f"{path}:{line_number}: messages must be a non-empty list")
            continue

        for message_index, message in enumerate(messages, start=1):
            if not isinstance(message, dict):
                blockers.append(f"{path}:{line_number}: message {message_index} must be an object")
                continue
            role = message.get("role")
            content = message.get("content")
            if not isinstance(role, str) or not role:
                blockers.append(f"{path}:{line_number}: message {message_index} missing string role")
                continue
            if not isinstance(content, str):
                blockers.append(f"{path}:{line_number}: message {message_index} missing string content")
                continue

            message_count += 1
            for token in hidden_tokens:
                if token in content:
                    hits.append(
                        {
                            "id": item_id,
                            "line": line_number,
                            "message_index": message_index,
                            "role": role,
                            "token": token,
                        }
                    )

    for hit in hits:
        blockers.append(
            f"{path}:{hit['line']}:{hit['id']}: message {hit['message_index']} "
            f"contains hidden schema token {hit['token']}"
        )

    return {
        "path": str(path),
        "rows": len(rows),
        "messages": message_count,
        "hits": hits,
        "blockers": blockers,
    }


def build_report(batch_files: list[Path], hidden_tokens: tuple[str, ...] = DEFAULT_HIDDEN_TOKENS) -> dict[str, Any]:
    if not batch_files:
        raise ValueError("at least one batch file is required")
    file_reports = [check_batch_file(path, hidden_tokens) for path in batch_files]
    blockers = [
        blocker
        for file_report in file_reports
        for blocker in file_report["blockers"]
    ]
    return {
        "schema_version": "prompt_contract_report_v0",
        "status": "pass" if not blockers else "fail",
        "hidden_tokens": list(hidden_tokens),
        "files": file_reports,
        "blockers": blockers,
    }


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-file", action="append", required=True, type=Path)
    parser.add_argument("--report-file", type=Path)
    args = parser.parse_args()

    try:
        report = build_report(args.batch_file)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    if args.report_file:
        write_json(args.report_file, report)

    print(f"prompt_contract_status: {report['status']}")
    print(f"files: {len(report['files'])}")
    print(f"blockers: {len(report['blockers'])}")
    for file_report in report["files"]:
        print(
            f"file: {file_report['path']} "
            f"rows={file_report['rows']} messages={file_report['messages']} hits={len(file_report['hits'])}"
        )
    for blocker in report["blockers"]:
        print(f"blocker: {blocker}")
    if args.report_file:
        print(f"wrote_prompt_contract_report: {args.report_file}")
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

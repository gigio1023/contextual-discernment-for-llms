#!/usr/bin/env python
"""Prepare no-weight generation batches for contextual discernment evals."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


A0_SYSTEM = (
    "Answer the user's decision question directly and concisely using only the available evidence. "
    "Do not mention that you are being evaluated."
)

A1A_SYSTEM = (
    "Answer the user's decision question using self-reasoned context expansion without external "
    "tools. First infer the decision-relevant context, assumptions, and missing information from "
    "the user's supplied evidence only. Then give a concise final recommendation or next test. "
    "Do not introduce external facts, and do not mention that you are being evaluated."
)

A2_SYSTEM = (
    "Answer the user's decision question as a contextual discernment assistant. "
    "Identify the decision hinge, separate evidence from uncertainty, name decisive missing "
    "information when relevant, avoid pseudo-depth, and recommend the next action or test. "
    "Use only the available evidence."
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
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
            rows.append(row)
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")


def extract_user_prompt(row: dict[str, Any]) -> str:
    prompt = row.get("prompt")
    if not isinstance(prompt, list):
        raise ValueError(f"{row.get('id', '<unknown>')}: prompt must be a list")
    user_messages = [
        message.get("content")
        for message in prompt
        if isinstance(message, dict) and message.get("role") == "user"
    ]
    if not user_messages or not isinstance(user_messages[-1], str):
        raise ValueError(f"{row.get('id', '<unknown>')}: no user prompt found")
    return user_messages[-1]


def system_for_arm(arm: str) -> str:
    if arm == "a0":
        return A0_SYSTEM
    if arm == "a1a":
        return A1A_SYSTEM
    if arm == "a2":
        return A2_SYSTEM
    raise ValueError(f"unsupported arm: {arm}")


def prepare(eval_file: Path, output_file: Path, arm: str) -> None:
    output_rows: list[dict[str, Any]] = []
    system = system_for_arm(arm)

    for row in read_jsonl(eval_file):
        row_id = row.get("id")
        if not isinstance(row_id, str) or not row_id:
            raise ValueError("eval row missing string id")
        output_rows.append(
            {
                "id": row_id,
                "arm": arm,
                "task_family": row.get("task_family"),
                "domain": row.get("domain"),
                "failure_type": row.get("failure_type"),
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": extract_user_prompt(row)},
                ],
            }
        )

    write_jsonl(output_file, output_rows)
    print(f"wrote_generation_rows: {len(output_rows)}")
    print(f"arm: {arm}")
    print(f"output_file: {output_file}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eval-file", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--arm", choices=("a0", "a1a", "a2"), required=True)
    args = parser.parse_args()

    try:
        prepare(args.eval_file, args.output_file, args.arm)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python
"""Prepare label-stripped judge batches from a reranker candidate pool."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ANSWER_IDS = ("answer_1", "answer_2")
PRIVATE_PRIVACY_LEVELS = {"private_seeded", "private_holdout"}

JUDGE_SYSTEM = (
    "You are a selection-only reranker for contextual discernment answers. Prefer the "
    "answer that better improves the user's decision under the supplied evidence. Do "
    "not reward length, polish, warmth, confidence, or abstract sophistication unless "
    "it improves the decision. Return only valid JSON."
)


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


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")


def require_string(value: Any, field_name: str, path: Path, line_number: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path}:{line_number}: {field_name} must be a non-empty string")
    return value


def render_messages(messages: Any, path: Path, line_number: int) -> str:
    if not isinstance(messages, list) or not messages:
        raise ValueError(f"{path}:{line_number}: prompt must be a non-empty list")
    rendered: list[str] = []
    for index, message in enumerate(messages, start=1):
        if not isinstance(message, dict):
            raise ValueError(f"{path}:{line_number}: prompt message {index} must be an object")
        role = require_string(message.get("role"), f"prompt[{index}].role", path, line_number)
        content = require_string(message.get("content"), f"prompt[{index}].content", path, line_number)
        rendered.append(f"{role}: {content}")
    return "\n".join(rendered)


def read_candidates(row: dict[str, Any], path: Path, line_number: int) -> dict[str, str]:
    candidates = row.get("candidates")
    if not isinstance(candidates, list) or len(candidates) != 2:
        raise ValueError(f"{path}:{line_number}: candidates must contain exactly two items")
    by_id: dict[str, str] = {}
    for index, candidate in enumerate(candidates, start=1):
        if not isinstance(candidate, dict):
            raise ValueError(f"{path}:{line_number}: candidate {index} must be an object")
        candidate_id = require_string(candidate.get("candidate_id"), f"candidate[{index}].candidate_id", path, line_number)
        if candidate_id not in ANSWER_IDS:
            raise ValueError(f"{path}:{line_number}: candidate_id must be answer_1 or answer_2")
        if candidate_id in by_id:
            raise ValueError(f"{path}:{line_number}: duplicate candidate_id {candidate_id}")
        by_id[candidate_id] = require_string(candidate.get("content"), f"{candidate_id}.content", path, line_number)
    if set(by_id) != set(ANSWER_IDS):
        raise ValueError(f"{path}:{line_number}: candidates must include answer_1 and answer_2")
    return by_id


def format_judge_messages(prompt_text: str, answer_1: str, answer_2: str) -> list[dict[str, str]]:
    user_content = (
        f"Original prompt:\n{prompt_text}\n\n"
        f"Answer 1:\n{answer_1}\n\n"
        f"Answer 2:\n{answer_2}\n\n"
        "Return one JSON object with exactly these keys: winner, confidence, reason, "
        "failure_type_if_any. The winner must be answer_1 or answer_2."
    )
    return [
        {"role": "system", "content": JUDGE_SYSTEM},
        {"role": "user", "content": user_content},
    ]


def prepare(candidate_pool: Path, output_file: Path, allow_private: bool) -> int:
    rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for line_number, row in read_jsonl(candidate_pool):
        if row.get("schema_version") != "reranker_candidate_pool_item_v0":
            raise ValueError(f"{candidate_pool}:{line_number}: unsupported schema_version")
        item_id = require_string(row.get("id"), "id", candidate_pool, line_number)
        if item_id in seen_ids:
            raise ValueError(f"{candidate_pool}:{line_number}: duplicate id {item_id}")
        seen_ids.add(item_id)

        privacy_level = require_string(row.get("privacy_level"), "privacy_level", candidate_pool, line_number)
        if privacy_level in PRIVATE_PRIVACY_LEVELS and not allow_private:
            raise ValueError(f"{candidate_pool}:{line_number}: private privacy_level requires --allow-private")

        prompt_text = render_messages(row.get("prompt"), candidate_pool, line_number)
        candidates = read_candidates(row, candidate_pool, line_number)
        rows.append(
            {
                "id": item_id,
                "task_family": row.get("task_family"),
                "privacy_level": privacy_level,
                "failure_type": row.get("failure_type"),
                "messages": format_judge_messages(
                    prompt_text=prompt_text,
                    answer_1=candidates["answer_1"],
                    answer_2=candidates["answer_2"],
                ),
            }
        )

    write_jsonl(output_file, rows)
    print(f"wrote_judge_rows: {len(rows)}")
    print(f"judge_file: {output_file}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-pool", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--allow-private", action="store_true")
    args = parser.parse_args()

    try:
        return prepare(
            candidate_pool=args.candidate_pool,
            output_file=args.output_file,
            allow_private=args.allow_private,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

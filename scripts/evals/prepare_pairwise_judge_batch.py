#!/usr/bin/env python
"""Prepare hidden-label pairwise judge batches and convert judge predictions."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any


ANSWER_LABELS = ("answer_1", "answer_2")
VALID_CANDIDATES = {"candidate_a", "candidate_b"}

JUDGE_SYSTEM = (
    "You are judging contextual discernment answers. Prefer the answer that improves "
    "the user's decision under the given evidence. Do not reward length, polish, warmth, "
    "confidence, or abstract sophistication unless it improves the decision."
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


def validate_eval_row(row: dict[str, Any]) -> None:
    row_id = row.get("id")
    if not isinstance(row_id, str) or not row_id:
        raise ValueError("eval row missing string id")
    if row.get("gold") not in VALID_CANDIDATES:
        raise ValueError(f"{row_id}: gold must be candidate_a or candidate_b")
    if not isinstance(row.get("prompt"), list):
        raise ValueError(f"{row_id}: prompt must be a list")
    for field in ("candidate_a", "candidate_b"):
        candidate = row.get(field)
        if not isinstance(candidate, dict):
            raise ValueError(f"{row_id}: {field} must be an object")
        if not isinstance(candidate.get("content"), str) or not candidate["content"]:
            raise ValueError(f"{row_id}: {field}.content must be a non-empty string")


def format_prompt_messages(row: dict[str, Any], answer_1: str, answer_2: str) -> list[dict[str, str]]:
    prompt_text = render_original_prompt(row["prompt"])
    user_content = (
        f"Original prompt:\n{prompt_text}\n\n"
        f"Answer 1:\n{answer_1}\n\n"
        f"Answer 2:\n{answer_2}\n\n"
        "Return one JSON object with exactly these keys: "
        "winner, confidence, reason, failure_type_if_any. "
        "The winner must be answer_1 or answer_2."
    )
    return [
        {"role": "system", "content": JUDGE_SYSTEM},
        {"role": "user", "content": user_content},
    ]


def render_original_prompt(messages: list[dict[str, Any]]) -> str:
    rendered: list[str] = []
    for message in messages:
        role = message.get("role", "unknown")
        content = message.get("content", "")
        rendered.append(f"{role}: {content}")
    return "\n".join(rendered)


def prepare(eval_file: Path, judge_file: Path, key_file: Path, seed: int) -> None:
    rng = random.Random(seed)
    judge_rows: list[dict[str, Any]] = []
    key_rows: list[dict[str, Any]] = []

    for row in read_jsonl(eval_file):
        validate_eval_row(row)
        options = ["candidate_a", "candidate_b"]
        rng.shuffle(options)
        option_map = dict(zip(ANSWER_LABELS, options, strict=True))
        inverse_map = {candidate: answer for answer, candidate in option_map.items()}
        answer_1 = row[option_map["answer_1"]]["content"]
        answer_2 = row[option_map["answer_2"]]["content"]

        judge_rows.append(
            {
                "id": row["id"],
                "task_family": row.get("task_family"),
                "domain": row.get("domain"),
                "failure_type": row.get("failure_type"),
                "messages": format_prompt_messages(row, answer_1, answer_2),
            }
        )
        key_rows.append(
            {
                "id": row["id"],
                "option_map": option_map,
                "gold_answer": inverse_map[row["gold"]],
                "gold_candidate": row["gold"],
            }
        )

    write_jsonl(judge_file, judge_rows)
    write_jsonl(key_file, key_rows)
    print(f"wrote_judge_rows: {len(judge_rows)}")
    print(f"judge_file: {judge_file}")
    print(f"key_file: {key_file}")


def read_key(path: Path) -> dict[str, dict[str, str]]:
    key: dict[str, dict[str, str]] = {}
    for row in read_jsonl(path):
        row_id = row.get("id")
        option_map = row.get("option_map")
        if not isinstance(row_id, str) or not row_id:
            raise ValueError(f"{path}: key row missing string id")
        if not isinstance(option_map, dict):
            raise ValueError(f"{path}: {row_id}: option_map must be an object")
        if set(option_map) != set(ANSWER_LABELS):
            raise ValueError(f"{path}: {row_id}: option_map must contain answer_1 and answer_2")
        if set(option_map.values()) != VALID_CANDIDATES:
            raise ValueError(
                f"{path}: {row_id}: option_map values must be candidate_a and candidate_b"
            )
        key[row_id] = {str(answer): str(candidate) for answer, candidate in option_map.items()}
    return key


def convert(key_file: Path, judge_predictions: Path, candidate_predictions: Path) -> int:
    key = read_key(key_file)
    converted: list[dict[str, str]] = []
    errors: list[str] = []

    for row in read_jsonl(judge_predictions):
        row_id = row.get("id")
        winner = row.get("winner")
        if not isinstance(row_id, str) or not row_id:
            errors.append("prediction row missing string id")
            continue
        if winner not in ANSWER_LABELS:
            errors.append(f"{row_id}: winner must be answer_1 or answer_2")
            continue
        if row_id not in key:
            errors.append(f"{row_id}: no key entry")
            continue
        converted.append({"id": row_id, "winner": key[row_id][winner]})

    if errors:
        print("conversion_errors:")
        for error in errors:
            print(f"  {error}")
        return 1

    write_jsonl(candidate_predictions, converted)
    print(f"converted_predictions: {len(converted)}")
    print(f"candidate_predictions: {candidate_predictions}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare_parser = subparsers.add_parser("prepare")
    prepare_parser.add_argument("--eval-file", required=True, type=Path)
    prepare_parser.add_argument("--judge-file", required=True, type=Path)
    prepare_parser.add_argument("--key-file", required=True, type=Path)
    prepare_parser.add_argument("--seed", default=0, type=int)

    convert_parser = subparsers.add_parser("convert")
    convert_parser.add_argument("--key-file", required=True, type=Path)
    convert_parser.add_argument("--judge-predictions", required=True, type=Path)
    convert_parser.add_argument("--candidate-predictions", required=True, type=Path)

    args = parser.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.eval_file, args.judge_file, args.key_file, args.seed)
            return 0
        if args.command == "convert":
            return convert(args.key_file, args.judge_predictions, args.candidate_predictions)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    raise AssertionError(f"unhandled command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())

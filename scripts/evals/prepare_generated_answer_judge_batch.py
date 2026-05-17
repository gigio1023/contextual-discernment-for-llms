#!/usr/bin/env python
"""Compare generated eval answers against reference strong answers."""

from __future__ import annotations

import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ANSWER_LABELS = ("answer_1", "answer_2")
ANSWER_TYPES = {"generated", "reference"}

JUDGE_SYSTEM = (
    "You are judging a generated answer against a reference strong answer for contextual "
    "discernment. Prefer the answer that better improves the user's decision under the "
    "given evidence. Do not reward length, polish, warmth, confidence, or abstract "
    "sophistication unless it improves the decision."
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


def row_id(row: dict[str, Any], source: str) -> str:
    value = row.get("id")
    if not isinstance(value, str) or not value:
        raise ValueError(f"{source}: row missing string id")
    return value


def extract_generation(row: dict[str, Any]) -> str:
    for field in ("response", "content", "completion"):
        value = row.get(field)
        if isinstance(value, str) and value:
            return value
        if isinstance(value, list):
            contents = [
                item.get("content")
                for item in value
                if isinstance(item, dict) and item.get("role") == "assistant"
            ]
            if contents and isinstance(contents[-1], str) and contents[-1]:
                return contents[-1]
    raise ValueError(f"{row.get('id', '<unknown>')}: generation row missing response content")


def extract_user_prompt(eval_row: dict[str, Any]) -> str:
    prompt = eval_row.get("prompt")
    if not isinstance(prompt, list):
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: prompt must be a list")
    user_messages = [
        message.get("content")
        for message in prompt
        if isinstance(message, dict) and message.get("role") == "user"
    ]
    if not user_messages or not isinstance(user_messages[-1], str):
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: no user prompt found")
    return user_messages[-1]


def extract_reference(eval_row: dict[str, Any]) -> str:
    gold = eval_row.get("gold")
    if gold not in ("candidate_a", "candidate_b"):
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: invalid gold candidate")
    candidate = eval_row.get(gold)
    if not isinstance(candidate, dict):
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: gold candidate missing")
    content = candidate.get("content")
    if not isinstance(content, str) or not content:
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: gold candidate content missing")
    return content


def format_judge_messages(user_prompt: str, answer_1: str, answer_2: str) -> list[dict[str, str]]:
    user_content = (
        f"Original prompt:\n{user_prompt}\n\n"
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


def read_generations(path: Path) -> dict[str, dict[str, Any]]:
    generations: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(path):
        item_id = row_id(row, str(path))
        if item_id in generations:
            raise ValueError(f"{path}: duplicate generation for {item_id}")
        generations[item_id] = row
    return generations


def prepare(eval_file: Path, generations_file: Path, judge_file: Path, key_file: Path, seed: int) -> None:
    rng = random.Random(seed)
    generations = read_generations(generations_file)
    judge_rows: list[dict[str, Any]] = []
    key_rows: list[dict[str, Any]] = []

    for eval_row in read_jsonl(eval_file):
        item_id = row_id(eval_row, str(eval_file))
        generation_row = generations.get(item_id)
        if generation_row is None:
            raise ValueError(f"{item_id}: missing generation")

        generated = extract_generation(generation_row)
        reference = extract_reference(eval_row)
        answer_types = ["generated", "reference"]
        rng.shuffle(answer_types)
        option_map = dict(zip(ANSWER_LABELS, answer_types, strict=True))
        inverse_map = {answer_type: answer for answer, answer_type in option_map.items()}
        answer_text = {
            "generated": generated,
            "reference": reference,
        }

        judge_rows.append(
            {
                "id": item_id,
                "arm": generation_row.get("arm"),
                "task_family": eval_row.get("task_family"),
                "domain": eval_row.get("domain"),
                "failure_type": eval_row.get("failure_type"),
                "messages": format_judge_messages(
                    extract_user_prompt(eval_row),
                    answer_text[option_map["answer_1"]],
                    answer_text[option_map["answer_2"]],
                ),
            }
        )
        key_rows.append(
            {
                "id": item_id,
                "arm": generation_row.get("arm"),
                "option_map": option_map,
                "reference_answer": inverse_map["reference"],
            }
        )

    write_jsonl(judge_file, judge_rows)
    write_jsonl(key_file, key_rows)
    print(f"wrote_judge_rows: {len(judge_rows)}")
    print(f"judge_file: {judge_file}")
    print(f"key_file: {key_file}")


def read_key(path: Path) -> dict[str, dict[str, Any]]:
    key: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(path):
        item_id = row_id(row, str(path))
        option_map = row.get("option_map")
        if not isinstance(option_map, dict):
            raise ValueError(f"{path}: {item_id}: option_map must be an object")
        if set(option_map) != set(ANSWER_LABELS):
            raise ValueError(f"{path}: {item_id}: option_map must contain answer_1 and answer_2")
        if set(option_map.values()) != ANSWER_TYPES:
            raise ValueError(f"{path}: {item_id}: option_map values must be generated/reference")
        key[item_id] = {
            "arm": row.get("arm"),
            "option_map": {str(answer): str(answer_type) for answer, answer_type in option_map.items()},
        }
    return key


def convert(key_file: Path, judge_predictions: Path, converted_predictions: Path) -> int:
    key = read_key(key_file)
    converted: list[dict[str, Any]] = []
    errors: list[str] = []

    for row in read_jsonl(judge_predictions):
        item_id = row.get("id")
        winner = row.get("winner")
        if not isinstance(item_id, str) or not item_id:
            errors.append("prediction row missing string id")
            continue
        if winner not in ANSWER_LABELS:
            errors.append(f"{item_id}: winner must be answer_1 or answer_2")
            continue
        if item_id not in key:
            errors.append(f"{item_id}: no key entry")
            continue
        converted.append(
            {
                "id": item_id,
                "arm": key[item_id].get("arm"),
                "winner": key[item_id]["option_map"][winner],
            }
        )

    if errors:
        print("conversion_errors:")
        for error in errors:
            print(f"  {error}")
        return 1

    write_jsonl(converted_predictions, converted)
    print(f"converted_predictions: {len(converted)}")
    print(f"converted_file: {converted_predictions}")
    return 0


def score(converted_predictions: Path) -> int:
    rows = read_jsonl(converted_predictions)
    if not rows:
        print("scored_items: 0")
        return 1

    total = 0
    winners: Counter[str] = Counter()
    winners_by_arm: dict[str, Counter[str]] = defaultdict(Counter)

    for row in rows:
        item_id = row.get("id")
        winner = row.get("winner")
        if not isinstance(item_id, str) or not item_id:
            raise ValueError(f"{converted_predictions}: row missing string id")
        if winner not in ANSWER_TYPES:
            raise ValueError(f"{converted_predictions}: {item_id}: winner must be generated/reference")
        arm = str(row.get("arm") or "unknown")
        total += 1
        winners[winner] += 1
        winners_by_arm[arm][winner] += 1

    generated_win_rate = winners["generated"] / total
    reference_win_rate = winners["reference"] / total
    print(f"scored_items: {total}")
    print(f"generated_win_rate: {generated_win_rate:.4f}")
    print(f"reference_win_rate: {reference_win_rate:.4f}")
    print("wins_by_arm:")
    for arm in sorted(winners_by_arm):
        subtotal = sum(winners_by_arm[arm].values())
        generated = winners_by_arm[arm]["generated"]
        reference = winners_by_arm[arm]["reference"]
        print(f"  {arm}: generated={generated}, reference={reference}, total={subtotal}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare_parser = subparsers.add_parser("prepare")
    prepare_parser.add_argument("--eval-file", required=True, type=Path)
    prepare_parser.add_argument("--generations", required=True, type=Path)
    prepare_parser.add_argument("--judge-file", required=True, type=Path)
    prepare_parser.add_argument("--key-file", required=True, type=Path)
    prepare_parser.add_argument("--seed", default=0, type=int)

    convert_parser = subparsers.add_parser("convert")
    convert_parser.add_argument("--key-file", required=True, type=Path)
    convert_parser.add_argument("--judge-predictions", required=True, type=Path)
    convert_parser.add_argument("--converted-predictions", required=True, type=Path)

    score_parser = subparsers.add_parser("score")
    score_parser.add_argument("--converted-predictions", required=True, type=Path)

    args = parser.parse_args()
    try:
        if args.command == "prepare":
            prepare(args.eval_file, args.generations, args.judge_file, args.key_file, args.seed)
            return 0
        if args.command == "convert":
            return convert(args.key_file, args.judge_predictions, args.converted_predictions)
        if args.command == "score":
            return score(args.converted_predictions)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    raise AssertionError(f"unhandled command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python
"""Build a fixed selection-only reranker candidate pool from pairwise eval rows."""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path
from typing import Any


PRIVATE_PRIVACY_LEVELS = {"private_seeded", "private_holdout"}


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


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def parse_eval_spec(spec: str) -> tuple[str, Path]:
    if "=" not in spec:
        raise ValueError(f"{spec}: expected NAME=PATH")
    name, path_text = spec.split("=", 1)
    name = name.strip()
    path_text = path_text.strip()
    if not name:
        raise ValueError(f"{spec}: eval name is empty")
    if not path_text:
        raise ValueError(f"{spec}: eval path is empty")
    path = Path(path_text)
    if not path.exists():
        raise ValueError(f"{spec}: eval file does not exist")
    return name, path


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
        if not isinstance(role, str) or not role:
            raise ValueError(f"{path}:{line_number}: {field} message {index} missing role")
        if not isinstance(content, str) or not content.strip():
            raise ValueError(f"{path}:{line_number}: {field} message {index} missing content")
        messages.append({"role": role, "content": content})
    return messages


def validate_candidate(
    value: Any,
    field: str,
    path: Path,
    line_number: int,
) -> dict[str, str]:
    if not isinstance(value, dict):
        raise ValueError(f"{path}:{line_number}: {field} must be an object")
    role = value.get("role")
    content = value.get("content")
    if role != "assistant":
        raise ValueError(f"{path}:{line_number}: {field}.role must be assistant")
    if not isinstance(content, str) or not content.strip():
        raise ValueError(f"{path}:{line_number}: {field}.content must be non-empty")
    return {"role": role, "content": content}


def stable_shuffle_seed(seed: int, eval_name: str, item_id: str) -> int:
    digest = hashlib.sha256(f"{seed}:{eval_name}:{item_id}".encode("utf-8")).hexdigest()
    return int(digest[:16], 16)


def word_count(text: str) -> int:
    return len(text.split())


def candidate_payload(candidate_id: str, source_position: str, candidate: dict[str, str]) -> dict[str, Any]:
    content = candidate["content"]
    return {
        "candidate_id": candidate_id,
        "source_position": source_position,
        "role": "assistant",
        "content": content,
        "char_count": len(content),
        "word_count": word_count(content),
    }


def build_pool_item(
    eval_name: str,
    eval_file: Path,
    row: dict[str, Any],
    line_number: int,
    seed: int,
    split: str,
    allow_private: bool,
) -> dict[str, Any]:
    item_id = require_string(row, "id", eval_file, line_number)
    task_family = require_string(row, "task_family", eval_file, line_number)
    privacy_level = require_string(row, "privacy_level", eval_file, line_number)
    if privacy_level in PRIVATE_PRIVACY_LEVELS and not allow_private:
        raise ValueError(
            f"{eval_file}:{line_number}: private privacy_level requires --allow-private"
        )
    prompt = validate_messages(row.get("prompt"), "prompt", eval_file, line_number)
    candidate_a = validate_candidate(row.get("candidate_a"), "candidate_a", eval_file, line_number)
    candidate_b = validate_candidate(row.get("candidate_b"), "candidate_b", eval_file, line_number)
    gold = require_string(row, "gold", eval_file, line_number)
    if gold not in {"candidate_a", "candidate_b"}:
        raise ValueError(f"{eval_file}:{line_number}: gold must be candidate_a or candidate_b")
    failure_type = require_string(row, "failure_type", eval_file, line_number)

    source_candidates = [
        ("candidate_a", candidate_a),
        ("candidate_b", candidate_b),
    ]
    row_seed = stable_shuffle_seed(seed, eval_name, item_id)
    random.Random(row_seed).shuffle(source_candidates)

    candidates: list[dict[str, Any]] = []
    gold_candidate_id = ""
    for index, (source_position, candidate) in enumerate(source_candidates, start=1):
        candidate_id = f"answer_{index}"
        if source_position == gold:
            gold_candidate_id = candidate_id
        candidates.append(candidate_payload(candidate_id, source_position, candidate))

    return {
        "schema_version": "reranker_candidate_pool_item_v0",
        "id": f"{eval_name}:{item_id}",
        "source": {
            "eval_name": eval_name,
            "eval_file": str(eval_file),
            "row_id": item_id,
            "line_number": line_number,
        },
        "task_family": task_family,
        "privacy_level": privacy_level,
        "split": split,
        "prompt": prompt,
        "candidates": candidates,
        "label": {
            "gold_candidate_id": gold_candidate_id,
            "gold_source_position": gold,
            "label_source": "public_synthetic_eval_gold"
            if privacy_level.startswith("public_")
            else "private_eval_gold",
            "training_allowed": False,
        },
        "failure_type": failure_type,
        "rubric": row.get("rubric", {}),
        "gold_reason": row.get("gold_reason", ""),
        "candidate_order_seed": row_seed,
    }


def build_audit(
    output_file: Path,
    items: list[dict[str, Any]],
    source_counts: dict[str, int],
    seed: int,
) -> dict[str, Any]:
    task_counts: Counter[str] = Counter()
    privacy_counts: Counter[str] = Counter()
    gold_counts: Counter[str] = Counter()
    long_gap_count = 0
    for item in items:
        task_counts[item["task_family"]] += 1
        privacy_counts[item["privacy_level"]] += 1
        gold_counts[item["label"]["gold_candidate_id"]] += 1
        lengths = [candidate["word_count"] for candidate in item["candidates"]]
        if min(lengths) > 0 and max(lengths) / min(lengths) >= 2.0:
            long_gap_count += 1

    return {
        "schema_version": "reranker_candidate_pool_audit_v0",
        "candidate_pool_file": str(output_file),
        "candidate_order_seed": seed,
        "item_count": len(items),
        "candidate_count_per_item": 2,
        "training_allowed": False,
        "intended_use": "selection-only reranker evaluation scaffold; do not train on held-out eval rows",
        "source_evals": [
            {"name": name, "items": source_counts[name]} for name in sorted(source_counts)
        ],
        "task_family_counts": dict(sorted(task_counts.items())),
        "privacy_level_counts": dict(sorted(privacy_counts.items())),
        "gold_candidate_id_counts": dict(sorted(gold_counts.items())),
        "length_shortcut_review_count": long_gap_count,
        "review_notes": [
            "Candidate order is fixed by seed and hidden behind answer_1/answer_2 ids.",
            "The gold label is included for offline scoring and must be stripped from model prompts.",
            "The pool is not training data. Build a separate decontaminated preference set for reranker training.",
        ],
    }


def build_candidate_pool(
    eval_specs: list[str],
    output_file: Path,
    audit_file: Path,
    seed: int,
    split: str,
    allow_private: bool,
) -> int:
    items: list[dict[str, Any]] = []
    source_counts: dict[str, int] = {}
    seen_ids: set[str] = set()

    for spec in eval_specs:
        eval_name, eval_file = parse_eval_spec(spec)
        source_counts[eval_name] = 0
        for line_number, row in read_jsonl(eval_file):
            item = build_pool_item(
                eval_name=eval_name,
                eval_file=eval_file,
                row=row,
                line_number=line_number,
                seed=seed,
                split=split,
                allow_private=allow_private,
            )
            if item["id"] in seen_ids:
                raise ValueError(f"duplicate candidate pool id {item['id']}")
            seen_ids.add(item["id"])
            items.append(item)
            source_counts[eval_name] += 1

    write_jsonl(output_file, items)
    write_json(audit_file, build_audit(output_file, items, source_counts, seed))
    print(f"candidate_pool_items: {len(items)}")
    print(f"candidate_pool_file: {output_file}")
    print(f"audit_file: {audit_file}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eval", action="append", dest="eval_specs", required=True)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--audit-file", required=True, type=Path)
    parser.add_argument("--seed", default=0, type=int)
    parser.add_argument("--split", default="eval_candidate_pool")
    parser.add_argument("--allow-private", action="store_true")
    args = parser.parse_args()

    try:
        return build_candidate_pool(
            eval_specs=args.eval_specs,
            output_file=args.output_file,
            audit_file=args.audit_file,
            seed=args.seed,
            split=args.split,
            allow_private=args.allow_private,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

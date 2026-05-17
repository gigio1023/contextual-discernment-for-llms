#!/usr/bin/env python
"""Score selection-only reranker predictions against a fixed candidate pool."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ANSWER_IDS = {"answer_1", "answer_2"}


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


def validate_candidate_pool(candidate_pool_file: Path) -> dict[str, dict[str, Any]]:
    items: dict[str, dict[str, Any]] = {}
    for line_number, row in read_jsonl(candidate_pool_file):
        if row.get("schema_version") != "reranker_candidate_pool_item_v0":
            raise ValueError(f"{candidate_pool_file}:{line_number}: unsupported schema_version")
        item_id = require_string(row, "id", candidate_pool_file, line_number)
        if item_id in items:
            raise ValueError(f"{candidate_pool_file}:{line_number}: duplicate id {item_id}")

        candidates = row.get("candidates")
        if not isinstance(candidates, list) or len(candidates) != 2:
            raise ValueError(f"{candidate_pool_file}:{line_number}: candidates must have two items")
        by_id: dict[str, dict[str, Any]] = {}
        for candidate in candidates:
            if not isinstance(candidate, dict):
                raise ValueError(f"{candidate_pool_file}:{line_number}: candidate must be an object")
            candidate_id = candidate.get("candidate_id")
            if candidate_id not in ANSWER_IDS:
                raise ValueError(
                    f"{candidate_pool_file}:{line_number}: candidate_id must be answer_1 or answer_2"
                )
            if candidate_id in by_id:
                raise ValueError(f"{candidate_pool_file}:{line_number}: duplicate candidate_id")
            if not isinstance(candidate.get("content"), str) or not candidate["content"].strip():
                raise ValueError(f"{candidate_pool_file}:{line_number}: candidate content is required")
            by_id[candidate_id] = candidate
        if set(by_id) != ANSWER_IDS:
            raise ValueError(f"{candidate_pool_file}:{line_number}: candidates must include answer_1 and answer_2")

        label = row.get("label")
        if not isinstance(label, dict):
            raise ValueError(f"{candidate_pool_file}:{line_number}: label must be an object")
        gold_candidate_id = label.get("gold_candidate_id")
        if gold_candidate_id not in ANSWER_IDS:
            raise ValueError(f"{candidate_pool_file}:{line_number}: gold_candidate_id must be answer_1 or answer_2")

        row["_candidate_by_id"] = by_id
        items[item_id] = row
    return items


def read_predictions(predictions_file: Path) -> dict[str, str]:
    predictions: dict[str, str] = {}
    for line_number, row in read_jsonl(predictions_file):
        item_id = require_string(row, "id", predictions_file, line_number)
        winner = row.get("winner", row.get("selected_candidate_id"))
        if winner not in ANSWER_IDS:
            raise ValueError(f"{predictions_file}:{line_number}: winner must be answer_1 or answer_2")
        if item_id in predictions:
            raise ValueError(f"{predictions_file}:{line_number}: duplicate prediction for {item_id}")
        predictions[item_id] = winner
    return predictions


def empty_bucket() -> dict[str, Any]:
    return {"items": 0, "correct": 0, "accuracy": 0.0}


def increment_bucket(bucket: dict[str, Any], correct: bool) -> None:
    bucket["items"] += 1
    if correct:
        bucket["correct"] += 1
    bucket["accuracy"] = bucket["correct"] / bucket["items"]


def score(
    candidate_pool_file: Path,
    predictions_file: Path,
    report_file: Path,
) -> int:
    items = validate_candidate_pool(candidate_pool_file)
    predictions = read_predictions(predictions_file)
    missing = sorted(set(items) - set(predictions))
    extra = sorted(set(predictions) - set(items))
    blockers: list[dict[str, Any]] = []
    if missing:
        blockers.append({"code": "missing_predictions", "count": len(missing), "ids": missing[:20]})
    if extra:
        blockers.append({"code": "extra_predictions", "count": len(extra), "ids": extra[:20]})

    total = 0
    correct_count = 0
    selected_counts: Counter[str] = Counter()
    gold_counts: Counter[str] = Counter()
    privacy_counts: Counter[str] = Counter()
    task_buckets: dict[str, dict[str, Any]] = defaultdict(empty_bucket)
    failure_buckets: dict[str, dict[str, Any]] = defaultdict(empty_bucket)
    selected_longer_count = 0
    selected_shorter_count = 0
    selected_equal_length_count = 0
    item_results: list[dict[str, Any]] = []

    for item_id in sorted(set(items) & set(predictions)):
        item = items[item_id]
        winner = predictions[item_id]
        label = item["label"]
        gold = label["gold_candidate_id"]
        correct = winner == gold
        total += 1
        if correct:
            correct_count += 1
        selected_counts[winner] += 1
        gold_counts[gold] += 1

        task_family = str(item.get("task_family", "unknown"))
        failure_type = str(item.get("failure_type", "unknown"))
        privacy_level = str(item.get("privacy_level", "unknown"))
        privacy_counts[privacy_level] += 1
        increment_bucket(task_buckets[task_family], correct)
        increment_bucket(failure_buckets[failure_type], correct)

        candidates = item["_candidate_by_id"]
        selected_words = int(candidates[winner].get("word_count", 0))
        other_id = "answer_2" if winner == "answer_1" else "answer_1"
        other_words = int(candidates[other_id].get("word_count", 0))
        if selected_words > other_words:
            selected_longer_count += 1
        elif selected_words < other_words:
            selected_shorter_count += 1
        else:
            selected_equal_length_count += 1

        item_results.append(
            {
                "id": item_id,
                "task_family": task_family,
                "failure_type": failure_type,
                "winner": winner,
                "gold": gold,
                "correct": correct,
                "selected_words": selected_words,
                "other_words": other_words,
            }
        )

    accuracy = correct_count / total if total else 0.0
    report = {
        "schema_version": "reranker_candidate_pool_score_report_v0",
        "status": "complete" if not blockers else "invalid",
        "candidate_pool_file": str(candidate_pool_file),
        "predictions_file": str(predictions_file),
        "items": total,
        "candidate_pool_items": len(items),
        "correct": correct_count,
        "accuracy": accuracy,
        "selected_candidate_id_counts": dict(sorted(selected_counts.items())),
        "gold_candidate_id_counts": dict(sorted(gold_counts.items())),
        "privacy_level_counts": dict(sorted(privacy_counts.items())),
        "task_family_scores": dict(sorted(task_buckets.items())),
        "failure_type_scores": dict(sorted(failure_buckets.items())),
        "selected_longer_count": selected_longer_count,
        "selected_shorter_count": selected_shorter_count,
        "selected_equal_length_count": selected_equal_length_count,
        "blockers": blockers,
        "item_results": item_results,
    }
    write_json(report_file, report)

    print(f"status: {report['status']}")
    print(f"items: {total}")
    print(f"accuracy: {accuracy:.4f}")
    print(f"blockers: {len(blockers)}")
    print(f"wrote_report: {report_file}")
    return 0 if not blockers else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate-pool", required=True, type=Path)
    parser.add_argument("--predictions", required=True, type=Path)
    parser.add_argument("--report-file", required=True, type=Path)
    args = parser.parse_args()

    try:
        return score(
            candidate_pool_file=args.candidate_pool,
            predictions_file=args.predictions,
            report_file=args.report_file,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

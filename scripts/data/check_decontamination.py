#!/usr/bin/env python
"""Check train JSONL rows for lexical overlap with held-out eval JSONL rows."""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "can",
    "for",
    "from",
    "has",
    "have",
    "how",
    "if",
    "in",
    "is",
    "it",
    "its",
    "of",
    "on",
    "or",
    "our",
    "should",
    "so",
    "that",
    "the",
    "their",
    "this",
    "to",
    "we",
    "what",
    "when",
    "whether",
    "which",
    "with",
    "would",
    "you",
    "your",
}


@dataclass(frozen=True)
class TextSegment:
    source: str
    file: str
    line_number: int
    item_id: str
    field_path: str
    text: str
    normalized: str
    tokens: frozenset[str]


@dataclass(frozen=True)
class Match:
    match_type: str
    train_file: str
    train_line: int
    train_id: str
    train_field: str
    eval_file: str
    eval_line: int
    eval_id: str
    eval_field: str
    jaccard: float
    containment: float
    normalized_overlap: float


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


def normalize_text(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def tokenize(normalized: str) -> frozenset[str]:
    return frozenset(token for token in normalized.split() if token not in STOPWORDS)


def row_id(row: dict[str, Any], path: Path, line_number: int) -> str:
    value = row.get("id")
    return value if isinstance(value, str) and value else f"{path}:{line_number}"


def message_segments(row: dict[str, Any], field_name: str) -> list[tuple[str, str]]:
    value = row.get(field_name)
    if not isinstance(value, list):
        return []
    segments: list[tuple[str, str]] = []
    for index, message in enumerate(value):
        if isinstance(message, dict) and isinstance(message.get("content"), str):
            segments.append((f"{field_name}[{index}].content", message["content"]))
    return segments


def object_content_segment(row: dict[str, Any], field_name: str) -> list[tuple[str, str]]:
    value = row.get(field_name)
    if isinstance(value, dict) and isinstance(value.get("content"), str):
        return [(f"{field_name}.content", value["content"])]
    return []


def extract_training_texts(row: dict[str, Any]) -> list[tuple[str, str]]:
    segments: list[tuple[str, str]] = []
    for field_name in ("prompt", "completion", "chosen", "rejected"):
        segments.extend(message_segments(row, field_name))
    for field_name in ("preference_reason", "source_notes"):
        value = row.get(field_name)
        if isinstance(value, str):
            segments.append((field_name, value))
    return segments


def extract_eval_texts(row: dict[str, Any]) -> list[tuple[str, str]]:
    segments = message_segments(row, "prompt")
    segments.extend(object_content_segment(row, "candidate_a"))
    segments.extend(object_content_segment(row, "candidate_b"))
    for field_name in ("gold_reason", "trap_description", "judge_note"):
        value = row.get(field_name)
        if isinstance(value, str):
            segments.append((field_name, value))
    return segments


def build_segments(
    paths: list[Path],
    source: str,
    min_normalized_chars: int,
) -> list[TextSegment]:
    segments: list[TextSegment] = []
    extractor = extract_training_texts if source == "train" else extract_eval_texts
    for path in paths:
        for line_number, row in read_jsonl(path):
            item_id = row_id(row, path, line_number)
            for field_path, text in extractor(row):
                normalized = normalize_text(text)
                if len(normalized) < min_normalized_chars:
                    continue
                segments.append(
                    TextSegment(
                        source=source,
                        file=str(path),
                        line_number=line_number,
                        item_id=item_id,
                        field_path=field_path,
                        text=text,
                        normalized=normalized,
                        tokens=tokenize(normalized),
                    )
                )
    return segments


def compare_segments(
    train: TextSegment,
    eval_segment: TextSegment,
    min_tokens: int,
    jaccard_threshold: float,
    containment_threshold: float,
) -> Match | None:
    if train.normalized == eval_segment.normalized:
        return make_match("exact", train, eval_segment, 1.0, 1.0)

    if train.normalized in eval_segment.normalized or eval_segment.normalized in train.normalized:
        return make_match("substring", train, eval_segment, 1.0, 1.0)

    if len(train.tokens) < min_tokens or len(eval_segment.tokens) < min_tokens:
        return None
    intersection = len(train.tokens & eval_segment.tokens)
    if intersection == 0:
        return None
    union = len(train.tokens | eval_segment.tokens)
    shortest = min(len(train.tokens), len(eval_segment.tokens))
    jaccard = intersection / union
    containment = intersection / shortest
    if jaccard >= jaccard_threshold or containment >= containment_threshold:
        return make_match("token_overlap", train, eval_segment, jaccard, containment)
    return None


def make_match(
    match_type: str,
    train: TextSegment,
    eval_segment: TextSegment,
    jaccard: float,
    containment: float,
) -> Match:
    return Match(
        match_type=match_type,
        train_file=train.file,
        train_line=train.line_number,
        train_id=train.item_id,
        train_field=train.field_path,
        eval_file=eval_segment.file,
        eval_line=eval_segment.line_number,
        eval_id=eval_segment.item_id,
        eval_field=eval_segment.field_path,
        jaccard=round(jaccard, 6),
        containment=round(containment, 6),
        normalized_overlap=round(max(jaccard, containment), 6),
    )


def find_matches(
    train_segments: list[TextSegment],
    eval_segments: list[TextSegment],
    min_tokens: int,
    jaccard_threshold: float,
    containment_threshold: float,
) -> list[Match]:
    matches: list[Match] = []
    for train in train_segments:
        for eval_segment in eval_segments:
            match = compare_segments(
                train=train,
                eval_segment=eval_segment,
                min_tokens=min_tokens,
                jaccard_threshold=jaccard_threshold,
                containment_threshold=containment_threshold,
            )
            if match is not None:
                matches.append(match)
    matches.sort(
        key=lambda match: (
            -match.normalized_overlap,
            match.train_id,
            match.eval_id,
            match.train_field,
            match.eval_field,
        )
    )
    return matches


def write_report(
    report_file: Path,
    train_files: list[Path],
    eval_files: list[Path],
    train_segment_count: int,
    eval_segment_count: int,
    matches: list[Match],
    thresholds: dict[str, Any],
) -> None:
    report = {
        "schema_version": "decontamination_report_v0",
        "train_files": [str(path) for path in train_files],
        "eval_files": [str(path) for path in eval_files],
        "train_segments": train_segment_count,
        "eval_segments": eval_segment_count,
        "match_count": len(matches),
        "thresholds": thresholds,
        "matches": [asdict(match) for match in matches],
    }
    report_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.write_text(json.dumps(report, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")


def run_check(
    train_files: list[Path],
    eval_files: list[Path],
    report_file: Path | None,
    min_normalized_chars: int,
    min_tokens: int,
    jaccard_threshold: float,
    containment_threshold: float,
    warn_only: bool,
) -> int:
    if not train_files:
        raise ValueError("at least one --train-file is required")
    if not eval_files:
        raise ValueError("at least one --eval-file is required")

    train_segments = build_segments(train_files, "train", min_normalized_chars)
    eval_segments = build_segments(eval_files, "eval", min_normalized_chars)
    matches = find_matches(
        train_segments=train_segments,
        eval_segments=eval_segments,
        min_tokens=min_tokens,
        jaccard_threshold=jaccard_threshold,
        containment_threshold=containment_threshold,
    )
    thresholds = {
        "min_normalized_chars": min_normalized_chars,
        "min_tokens": min_tokens,
        "jaccard_threshold": jaccard_threshold,
        "containment_threshold": containment_threshold,
    }

    if report_file is not None:
        write_report(
            report_file=report_file,
            train_files=train_files,
            eval_files=eval_files,
            train_segment_count=len(train_segments),
            eval_segment_count=len(eval_segments),
            matches=matches,
            thresholds=thresholds,
        )

    print(f"train_segments: {len(train_segments)}")
    print(f"eval_segments: {len(eval_segments)}")
    print(f"matches: {len(matches)}")
    for match in matches[:20]:
        print(
            "match: "
            f"{match.match_type} "
            f"train_id={match.train_id} train_field={match.train_field} "
            f"eval_id={match.eval_id} eval_field={match.eval_field} "
            f"overlap={match.normalized_overlap:.3f}"
        )
    if len(matches) > 20:
        print(f"omitted_matches: {len(matches) - 20}")
    status = "warn" if matches and warn_only else "fail" if matches else "pass"
    print(f"status: {status}")
    return 0 if warn_only or not matches else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-file", action="append", type=Path, default=[])
    parser.add_argument("--eval-file", action="append", type=Path, default=[])
    parser.add_argument("--report-file", type=Path)
    parser.add_argument("--min-normalized-chars", type=int, default=80)
    parser.add_argument("--min-tokens", type=int, default=12)
    parser.add_argument("--jaccard-threshold", type=float, default=0.78)
    parser.add_argument("--containment-threshold", type=float, default=0.92)
    parser.add_argument("--warn-only", action="store_true")
    args = parser.parse_args()

    try:
        return run_check(
            train_files=args.train_file,
            eval_files=args.eval_file,
            report_file=args.report_file,
            min_normalized_chars=args.min_normalized_chars,
            min_tokens=args.min_tokens,
            jaccard_threshold=args.jaccard_threshold,
            containment_threshold=args.containment_threshold,
            warn_only=args.warn_only,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python
"""Prepare text segments and check embedding similarity between train and eval data."""

from __future__ import annotations

import argparse
import json
import math
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Segment:
    segment_id: str
    source: str
    file: str
    line_number: int
    item_id: str
    field_path: str
    text: str


@dataclass(frozen=True)
class EmbeddedSegment:
    segment_id: str
    source: str
    file: str
    line_number: int
    item_id: str
    field_path: str
    text: str
    embedding: tuple[float, ...]


@dataclass(frozen=True)
class SemanticMatch:
    train_segment_id: str
    train_file: str
    train_line: int
    train_id: str
    train_field: str
    eval_segment_id: str
    eval_file: str
    eval_line: int
    eval_id: str
    eval_field: str
    cosine: float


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


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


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
    min_chars: int,
    start_index: int,
) -> list[Segment]:
    extractor = extract_training_texts if source == "train" else extract_eval_texts
    segments: list[Segment] = []
    next_index = start_index
    for path in paths:
        for line_number, row in read_jsonl(path):
            item_id = row_id(row, path, line_number)
            for field_path, raw_text in extractor(row):
                text = normalize_text(raw_text)
                if len(text) < min_chars:
                    continue
                next_index += 1
                segments.append(
                    Segment(
                        segment_id=f"{source}:{next_index}",
                        source=source,
                        file=str(path),
                        line_number=line_number,
                        item_id=item_id,
                        field_path=field_path,
                        text=text,
                    )
                )
    return segments


def prepare_segments(
    train_files: list[Path],
    eval_files: list[Path],
    output_file: Path,
    min_chars: int,
) -> int:
    if not train_files:
        raise ValueError("at least one --train-file is required")
    if not eval_files:
        raise ValueError("at least one --eval-file is required")
    train_segments = build_segments(train_files, "train", min_chars, start_index=0)
    eval_segments = build_segments(eval_files, "eval", min_chars, start_index=0)
    rows = [asdict(segment) for segment in train_segments + eval_segments]
    write_jsonl(output_file, rows)
    print(f"train_segments: {len(train_segments)}")
    print(f"eval_segments: {len(eval_segments)}")
    print(f"wrote_segments: {len(rows)}")
    print(f"output_file: {output_file}")
    return 0


def parse_embedding(row: dict[str, Any], path: Path, line_number: int) -> tuple[float, ...]:
    value = row.get("embedding")
    if not isinstance(value, list) or not value:
        raise ValueError(f"{path}:{line_number}: embedding must be a non-empty numeric list")
    embedding: list[float] = []
    for index, item in enumerate(value, start=1):
        if not isinstance(item, (int, float)) or isinstance(item, bool):
            raise ValueError(f"{path}:{line_number}: embedding item {index} must be numeric")
        embedding.append(float(item))
    norm = math.sqrt(sum(item * item for item in embedding))
    if norm == 0.0:
        raise ValueError(f"{path}:{line_number}: embedding must not be a zero vector")
    return tuple(embedding)


def require_string(row: dict[str, Any], field: str, path: Path, line_number: int) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value:
        raise ValueError(f"{path}:{line_number}: {field} must be a non-empty string")
    return value


def read_embeddings(path: Path) -> list[EmbeddedSegment]:
    segments: list[EmbeddedSegment] = []
    seen_ids: set[str] = set()
    dimension: int | None = None
    for line_number, row in read_jsonl(path):
        embedding = parse_embedding(row, path, line_number)
        if dimension is None:
            dimension = len(embedding)
        elif len(embedding) != dimension:
            raise ValueError(f"{path}:{line_number}: embedding dimension mismatch")
        segment_id = require_string(row, "segment_id", path, line_number)
        if segment_id in seen_ids:
            raise ValueError(f"{path}:{line_number}: duplicate segment_id {segment_id}")
        seen_ids.add(segment_id)
        source = require_string(row, "source", path, line_number)
        if source not in {"train", "eval"}:
            raise ValueError(f"{path}:{line_number}: source must be train or eval")
        file_value = require_string(row, "file", path, line_number)
        line_value = row.get("line_number")
        if not isinstance(line_value, int) or line_value < 1:
            raise ValueError(f"{path}:{line_number}: line_number must be a positive integer")
        item_id = require_string(row, "item_id", path, line_number)
        field_path = require_string(row, "field_path", path, line_number)
        text = require_string(row, "text", path, line_number)
        segments.append(
            EmbeddedSegment(
                segment_id=segment_id,
                source=source,
                file=file_value,
                line_number=line_value,
                item_id=item_id,
                field_path=field_path,
                text=text,
                embedding=embedding,
            )
        )
    return segments


def cosine(left: tuple[float, ...], right: tuple[float, ...]) -> float:
    numerator = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    return numerator / (left_norm * right_norm)


def find_matches(
    segments: list[EmbeddedSegment],
    threshold: float,
    top_k: int,
) -> list[SemanticMatch]:
    train_segments = [segment for segment in segments if segment.source == "train"]
    eval_segments = [segment for segment in segments if segment.source == "eval"]
    if not train_segments:
        raise ValueError("embedding file has no train segments")
    if not eval_segments:
        raise ValueError("embedding file has no eval segments")

    matches: list[SemanticMatch] = []
    for train in train_segments:
        for eval_segment in eval_segments:
            score = cosine(train.embedding, eval_segment.embedding)
            if score >= threshold:
                matches.append(
                    SemanticMatch(
                        train_segment_id=train.segment_id,
                        train_file=train.file,
                        train_line=train.line_number,
                        train_id=train.item_id,
                        train_field=train.field_path,
                        eval_segment_id=eval_segment.segment_id,
                        eval_file=eval_segment.file,
                        eval_line=eval_segment.line_number,
                        eval_id=eval_segment.item_id,
                        eval_field=eval_segment.field_path,
                        cosine=round(score, 6),
                    )
                )
    matches.sort(
        key=lambda match: (
            -match.cosine,
            match.train_id,
            match.eval_id,
            match.train_field,
            match.eval_field,
        )
    )
    return matches[:top_k] if top_k > 0 else matches


def write_report(
    report_file: Path,
    embedding_file: Path,
    threshold: float,
    matches: list[SemanticMatch],
    train_count: int,
    eval_count: int,
) -> None:
    report = {
        "schema_version": "semantic_overlap_report_v0",
        "embedding_file": str(embedding_file),
        "threshold": threshold,
        "train_segments": train_count,
        "eval_segments": eval_count,
        "match_count": len(matches),
        "matches": [asdict(match) for match in matches],
    }
    report_file.parent.mkdir(parents=True, exist_ok=True)
    report_file.write_text(json.dumps(report, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")


def check_embeddings(
    embedding_file: Path,
    report_file: Path | None,
    threshold: float,
    top_k: int,
    warn_only: bool,
) -> int:
    if threshold <= 0.0 or threshold > 1.0:
        raise ValueError("threshold must be greater than 0 and at most 1")
    segments = read_embeddings(embedding_file)
    train_count = sum(1 for segment in segments if segment.source == "train")
    eval_count = sum(1 for segment in segments if segment.source == "eval")
    matches = find_matches(segments, threshold=threshold, top_k=top_k)
    if report_file is not None:
        write_report(
            report_file=report_file,
            embedding_file=embedding_file,
            threshold=threshold,
            matches=matches,
            train_count=train_count,
            eval_count=eval_count,
        )
    print(f"train_segments: {train_count}")
    print(f"eval_segments: {eval_count}")
    print(f"matches: {len(matches)}")
    for match in matches[:20]:
        print(
            "match: "
            f"cosine train_id={match.train_id} train_field={match.train_field} "
            f"eval_id={match.eval_id} eval_field={match.eval_field} "
            f"cosine={match.cosine:.6f}"
        )
    if len(matches) > 20:
        print(f"omitted_matches: {len(matches) - 20}")
    status = "warn" if matches and warn_only else "fail" if matches else "pass"
    print(f"status: {status}")
    return 0 if warn_only or not matches else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare_parser = subparsers.add_parser("prepare")
    prepare_parser.add_argument("--train-file", action="append", type=Path, default=[])
    prepare_parser.add_argument("--eval-file", action="append", type=Path, default=[])
    prepare_parser.add_argument("--output-file", required=True, type=Path)
    prepare_parser.add_argument("--min-chars", default=80, type=int)

    check_parser = subparsers.add_parser("check")
    check_parser.add_argument("--embedding-file", required=True, type=Path)
    check_parser.add_argument("--report-file", type=Path)
    check_parser.add_argument("--threshold", default=0.92, type=float)
    check_parser.add_argument("--top-k", default=100, type=int)
    check_parser.add_argument("--warn-only", action="store_true")

    args = parser.parse_args()
    try:
        if args.command == "prepare":
            return prepare_segments(
                train_files=args.train_file,
                eval_files=args.eval_file,
                output_file=args.output_file,
                min_chars=args.min_chars,
            )
        return check_embeddings(
            embedding_file=args.embedding_file,
            report_file=args.report_file,
            threshold=args.threshold,
            top_k=args.top_k,
            warn_only=args.warn_only,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

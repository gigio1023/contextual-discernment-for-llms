#!/usr/bin/env python
"""Write optional no-weight micro-study artifacts from a baseline report."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from check_micro_study_record_readiness import build_readiness as build_study_readiness
from check_micro_study_record_readiness import write_json
from prepare_micro_study_review_queue import build_review_queue, write_jsonl
from write_micro_study_item_results import build_item_results
from write_micro_study_item_results import write_jsonl as write_item_results_jsonl
from write_micro_study_item_results import write_markdown as write_item_results_markdown
from write_micro_study_record import build_record


def output_path(run_dir: Path, value: Any, default_name: str) -> Path:
    path = Path(value) if isinstance(value, str) and value else Path(default_name)
    if path.is_absolute():
        return path
    return run_dir / path


def maybe_write_micro_study_artifacts(
    *,
    report_file: Path,
    run_dir: Path,
    config_data: dict[str, Any],
    overwrite: bool,
    config_path: Path | None = None,
    decision_prompt: str = "Manual review required before roadmap change",
) -> dict[str, Any] | None:
    micro_study = config_data.get("micro_study")
    if not isinstance(micro_study, dict):
        return None

    output_layout = config_data.get("output_layout", {})
    if not isinstance(output_layout, dict):
        raise ValueError("output_layout must be an object")

    record_file = output_path(run_dir, output_layout.get("study_record"), "study-record.md")
    review_queue_file = output_path(
        run_dir,
        output_layout.get("review_queue"),
        "review-queue.jsonl",
    )
    item_results_file = output_path(
        run_dir,
        output_layout.get("item_results"),
        "item-results.jsonl",
    )
    item_results_md_file = output_path(
        run_dir,
        output_layout.get("item_results_markdown"),
        "item-results.md",
    )
    readiness_file = output_path(
        run_dir,
        output_layout.get("study_readiness"),
        "study-readiness.json",
    )

    for path in (
        record_file,
        review_queue_file,
        item_results_file,
        item_results_md_file,
        readiness_file,
    ):
        if path.exists() and not overwrite:
            raise ValueError(f"{path} already exists; pass --overwrite to replace it")

    hypothesis = str(micro_study.get("hypothesis") or "H1")
    record = build_record(report_file, hypothesis=hypothesis, decision_prompt=decision_prompt)
    record_file.parent.mkdir(parents=True, exist_ok=True)
    record_file.write_text(record, encoding="utf-8")

    review_rows = build_review_queue(report_file)
    write_jsonl(review_queue_file, review_rows)

    item_results = build_item_results(report_file)
    write_item_results_jsonl(item_results_file, item_results)
    write_item_results_markdown(item_results_md_file, item_results)

    readiness = build_study_readiness(record_file, config_path=config_path)
    write_json(readiness_file, readiness)

    return {
        "record_file": str(record_file),
        "review_queue_file": str(review_queue_file),
        "review_rows": len(review_rows),
        "item_results_file": str(item_results_file),
        "item_results_markdown_file": str(item_results_md_file),
        "item_results": len(item_results),
        "readiness_file": str(readiness_file),
        "readiness_status": readiness["status"],
        "readiness_blockers": len(readiness["blockers"]),
    }

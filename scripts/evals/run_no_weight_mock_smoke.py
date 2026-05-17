#!/usr/bin/env python
"""Run the full no-weight baseline plumbing with deterministic mock backends."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from check_pilot_promotion_readiness import build_readiness  # noqa: E402
from check_prompt_contract import build_report as build_prompt_contract_report  # noqa: E402
from materialize_no_weight_from_config import materialize_from_config, read_json  # noqa: E402
from micro_study_artifacts import maybe_write_micro_study_artifacts  # noqa: E402
from prepare_generated_answer_judge_batch import convert as convert_generated_judge  # noqa: E402
from prepare_generated_answer_judge_batch import prepare as prepare_generated_judge  # noqa: E402
from prepare_pairwise_judge_batch import convert as convert_pairwise_judge  # noqa: E402
from report_no_weight_baseline import build_report, write_json  # noqa: E402
from run_generation_batch import run_batch as run_generation_batch  # noqa: E402
from run_judge_batch import run_batch as run_judge_batch  # noqa: E402
from validate_generation_outputs import validate as validate_generations  # noqa: E402
from validate_generation_outputs import write_jsonl as write_generation_jsonl  # noqa: E402


def manifest_path(run_dir: Path) -> Path:
    return run_dir / "manifest.json"


def path_value(value: Any, field_name: str) -> Path:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must be a non-empty string path")
    return Path(value)


def run_mock_generation(eval_entry: dict[str, Any], arm: str, overwrite: bool) -> None:
    artifacts = eval_entry.get("artifacts")
    expected = eval_entry.get("expected_outputs")
    if not isinstance(artifacts, dict) or not isinstance(expected, dict):
        raise ValueError(f"{eval_entry.get('name')}: missing artifacts or expected_outputs")

    batch_file = path_value(artifacts.get(f"{arm}_generation_batch"), f"{arm}_generation_batch")
    raw_output = path_value(expected.get(f"{arm}_generations"), f"{arm}_generations").with_name(
        f"{arm}_generations_raw.jsonl"
    )
    normalized_output = path_value(expected.get(f"{arm}_generations"), f"{arm}_generations")

    exit_code = run_generation_batch(
        batch_file=batch_file,
        output_file=raw_output,
        backend="mock",
        model="mock-smoke",
        endpoint_url=None,
        api_key_env=None,
        temperature=0.0,
        max_tokens=None,
        timeout_seconds=60.0,
        overwrite=overwrite,
    )
    if exit_code != 0:
        raise ValueError(f"{eval_entry.get('name')}:{arm}: mock generation failed")

    status, normalized = validate_generations(batch_file, raw_output)
    if status != 0:
        raise ValueError(f"{eval_entry.get('name')}:{arm}: generation validation failed")
    write_generation_jsonl(normalized_output, normalized)


def run_mock_generated_reference_judge(
    eval_entry: dict[str, Any], arm: str, seed: int, overwrite: bool
) -> None:
    expected = eval_entry.get("expected_outputs")
    if not isinstance(expected, dict):
        raise ValueError(f"{eval_entry.get('name')}: missing expected_outputs")

    eval_file = path_value(eval_entry.get("eval_file"), "eval_file")
    generations = path_value(expected.get(f"{arm}_generations"), f"{arm}_generations")
    judge_file = path_value(
        expected.get(f"{arm}_vs_reference_judge_batch"),
        f"{arm}_vs_reference_judge_batch",
    )
    key_file = path_value(expected.get(f"{arm}_vs_reference_key"), f"{arm}_vs_reference_key")
    predictions = path_value(
        expected.get(f"{arm}_vs_reference_judge_predictions"),
        f"{arm}_vs_reference_judge_predictions",
    )
    converted = path_value(
        expected.get(f"{arm}_vs_reference_converted"),
        f"{arm}_vs_reference_converted",
    )

    prepare_generated_judge(eval_file, generations, judge_file, key_file, seed)
    exit_code = run_judge_batch(
        judge_file=judge_file,
        output_file=predictions,
        backend="mock",
        model="mock-judge",
        endpoint_url=None,
        api_key_env=None,
        mock_winner="answer_1",
        temperature=0.0,
        max_tokens=None,
        timeout_seconds=60.0,
        overwrite=overwrite,
    )
    if exit_code != 0:
        raise ValueError(f"{eval_entry.get('name')}:{arm}: generated-reference judge failed")
    if convert_generated_judge(key_file, predictions, converted) != 0:
        raise ValueError(f"{eval_entry.get('name')}:{arm}: generated-reference convert failed")


def run_mock_a3_judge(eval_entry: dict[str, Any], overwrite: bool) -> None:
    artifacts = eval_entry.get("artifacts")
    expected = eval_entry.get("expected_outputs")
    if not isinstance(artifacts, dict) or not isinstance(expected, dict):
        raise ValueError(f"{eval_entry.get('name')}: missing artifacts or expected_outputs")

    judge_file = path_value(artifacts.get("a3_judge_batch"), "a3_judge_batch")
    key_file = path_value(artifacts.get("a3_judge_key"), "a3_judge_key")
    predictions = path_value(expected.get("a3_judge_predictions"), "a3_judge_predictions")
    converted = path_value(expected.get("a3_candidate_predictions"), "a3_candidate_predictions")

    exit_code = run_judge_batch(
        judge_file=judge_file,
        output_file=predictions,
        backend="mock",
        model="mock-judge",
        endpoint_url=None,
        api_key_env=None,
        mock_winner="answer_1",
        temperature=0.0,
        max_tokens=None,
        timeout_seconds=60.0,
        overwrite=overwrite,
    )
    if exit_code != 0:
        raise ValueError(f"{eval_entry.get('name')}: A3 mock judge failed")
    if convert_pairwise_judge(key_file, predictions, converted) != 0:
        raise ValueError(f"{eval_entry.get('name')}: A3 convert failed")


def run_mock_outputs(run_dir: Path, seed: int, overwrite: bool) -> None:
    manifest = read_json(manifest_path(run_dir))
    evals = manifest.get("evals")
    if not isinstance(evals, list) or not evals:
        raise ValueError("manifest evals must be a non-empty list")

    for entry in evals:
        if not isinstance(entry, dict):
            raise ValueError("manifest eval entries must be objects")
        for arm in ("a0", "a2"):
            run_mock_generation(entry, arm, overwrite)
            run_mock_generated_reference_judge(entry, arm, seed, overwrite)
        run_mock_a3_judge(entry, overwrite)


def prompt_batch_files_from_manifest(run_dir: Path) -> list[Path]:
    manifest = read_json(manifest_path(run_dir))
    evals = manifest.get("evals")
    if not isinstance(evals, list) or not evals:
        raise ValueError("manifest evals must be a non-empty list")

    batch_files: list[Path] = []
    for entry in evals:
        if not isinstance(entry, dict):
            raise ValueError("manifest eval entries must be objects")
        artifacts = entry.get("artifacts")
        if not isinstance(artifacts, dict):
            raise ValueError(f"{entry.get('name')}: missing artifacts")
        for key in ("a0_generation_batch", "a2_generation_batch", "a3_judge_batch"):
            batch_files.append(path_value(artifacts.get(key), key))
    return batch_files


def write_prompt_contract_gate(run_dir: Path) -> None:
    report = build_prompt_contract_report(prompt_batch_files_from_manifest(run_dir))
    report_file = run_dir / "prompt_contract.json"
    write_json(report_file, report)
    manifest = read_json(manifest_path(run_dir))
    manifest["prompt_contract"] = {
        "required": True,
        "report_file": str(report_file),
        "status": report["status"],
    }
    write_json(manifest_path(run_dir), manifest)
    print(f"prompt_contract_status: {report['status']}")
    print(f"prompt_contract_blockers: {len(report['blockers'])}")
    print(f"wrote_prompt_contract_report: {report_file}")
    if report["status"] != "pass":
        raise ValueError("prompt contract gate failed")


def run_pipeline(
    config: Path,
    created_at: str,
    run_id: str | None,
    run_dir: Path | None,
    overwrite: bool,
    target: str,
) -> int:
    exit_code = materialize_from_config(
        config_path=config,
        created_at=created_at,
        explicit_run_id=run_id,
        explicit_run_dir=run_dir,
        explicit_model_name="mock-smoke",
        overwrite=overwrite,
    )
    if exit_code != 0:
        return exit_code

    config_data = read_json(config)
    if run_id is None:
        run_id = str(config_data["run_id_template"]).replace("YYYY-MM-DD", created_at)
    if run_dir is None:
        output_layout = config_data.get("output_layout", {})
        if not isinstance(output_layout, dict):
            raise ValueError("output_layout must be an object")
        template = path_value(output_layout.get("run_dir_template"), "run_dir_template")
        run_dir = Path(str(template).replace("{run_id}", run_id))

    write_prompt_contract_gate(run_dir)
    run_mock_outputs(run_dir, seed=0, overwrite=overwrite)

    report_file = run_dir / "report.json"
    report = build_report(manifest_path(run_dir))
    write_json(report_file, report)
    print(f"wrote_report: {report_file}")

    readiness_file = run_dir / "pilot_readiness.json"
    readiness = build_readiness(report_file, target)
    write_json(readiness_file, readiness)
    print(f"readiness_status: {readiness['status']}")
    print(f"readiness_blockers: {len(readiness['blockers'])}")
    print(f"wrote_readiness_report: {readiness_file}")

    study_artifacts = maybe_write_micro_study_artifacts(
        report_file=report_file,
        run_dir=run_dir,
        config_data=config_data,
        overwrite=overwrite,
        config_path=config,
    )
    if study_artifacts:
        print(f"wrote_study_record: {study_artifacts['record_file']}")
        print(f"review_rows: {study_artifacts['review_rows']}")
        print(f"wrote_review_queue: {study_artifacts['review_queue_file']}")
        print(f"item_results: {study_artifacts['item_results']}")
        print(f"wrote_item_results: {study_artifacts['item_results_file']}")
        print(f"wrote_item_results_markdown: {study_artifacts['item_results_markdown_file']}")
        print(f"study_readiness_status: {study_artifacts['readiness_status']}")
        print(f"study_readiness_blockers: {study_artifacts['readiness_blockers']}")
        print(f"wrote_study_readiness_report: {study_artifacts['readiness_file']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--created-at", default=dt.date.today().isoformat())
    parser.add_argument("--run-id")
    parser.add_argument("--run-dir", type=Path)
    parser.add_argument("--target", choices=("adapter", "reranker"), default="reranker")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    try:
        return run_pipeline(
            config=args.config,
            created_at=args.created_at,
            run_id=args.run_id,
            run_dir=args.run_dir,
            overwrite=args.overwrite,
            target=args.target,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

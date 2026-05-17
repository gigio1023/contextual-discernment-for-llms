#!/usr/bin/env python
"""Run a no-weight baseline through HTTP chat-completions backends."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from check_pilot_promotion_readiness import build_readiness  # noqa: E402
from check_prompt_contract import build_report as build_prompt_contract_report  # noqa: E402
from materialize_no_weight_from_config import eval_specs_from_config  # noqa: E402
from materialize_no_weight_from_config import materialize_eval_quality_gates  # noqa: E402
from materialize_no_weight_from_config import materialize_eval_taxonomy_gates  # noqa: E402
from materialize_no_weight_from_config import materialize_from_config, read_json  # noqa: E402
from materialize_no_weight_baseline_run import write_json  # noqa: E402
from micro_study_artifacts import maybe_write_micro_study_artifacts  # noqa: E402
from prepare_generated_answer_judge_batch import convert as convert_generated_judge  # noqa: E402
from prepare_generated_answer_judge_batch import prepare as prepare_generated_judge  # noqa: E402
from prepare_pairwise_judge_batch import convert as convert_pairwise_judge  # noqa: E402
from report_no_weight_baseline import build_report  # noqa: E402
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


def require_non_mock_model(model: str, field_name: str) -> None:
    lowered = model.lower()
    for marker in ("mock", "smoke", "dummy", "fixture", "test-only"):
        if marker in lowered:
            raise ValueError(f"{field_name} must not be a mock, smoke, fixture, or dummy model")


def validate_endpoint_url(endpoint_url: str, field_name: str) -> None:
    parsed = urlparse(endpoint_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"{field_name} must be an absolute http or https URL")


def validate_api_key_env(api_key_env: str | None, field_name: str) -> None:
    if api_key_env is None:
        return
    if not api_key_env:
        raise ValueError(f"{field_name} must be a non-empty environment variable name")
    if not os.environ.get(api_key_env):
        raise ValueError(f"{api_key_env} is not set")


def count_jsonl_rows(path: Path) -> int:
    count = 0
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            count += 1
    return count


def preflight_http_baseline(args: argparse.Namespace) -> tuple[str, Path, list[tuple[str, Path, int]]]:
    require_non_mock_model(args.generation_model, "generation-model")
    require_non_mock_model(args.judge_model, "judge-model")
    validate_endpoint_url(args.generation_endpoint_url, "generation-endpoint-url")
    validate_endpoint_url(args.judge_endpoint_url, "judge-endpoint-url")
    validate_api_key_env(args.generation_api_key_env, "generation-api-key-env")
    validate_api_key_env(args.judge_api_key_env, "judge-api-key-env")

    config_data = read_json(args.config)
    if config_data.get("schema_version") != "no_weight_baseline_run_config_v0":
        raise ValueError(f"{args.config}: unsupported schema_version")
    if config_data.get("weight_update") is not False:
        raise ValueError("no-weight config must set weight_update to false")

    run_id = infer_run_id(config_data, args.created_at, args.run_id)
    run_dir = infer_run_dir(config_data, run_id, args.run_dir)
    existing_manifest = manifest_path(run_dir)
    if existing_manifest.exists() and not args.overwrite:
        raise ValueError(f"{existing_manifest} already exists; pass --overwrite to replace it")

    _, eval_quality_failed = materialize_eval_quality_gates(
        config=config_data,
        config_dir=args.config.parent,
        run_id=run_id,
        run_dir=run_dir,
        explicit_run_dir=args.run_dir is not None,
        repo_root=Path.cwd().resolve(),
        write_reports=False,
    )
    if eval_quality_failed:
        raise ValueError("one or more required eval quality gates failed")
    _, eval_taxonomy_failed = materialize_eval_taxonomy_gates(
        config=config_data,
        config_dir=args.config.parent,
        run_id=run_id,
        run_dir=run_dir,
        explicit_run_dir=args.run_dir is not None,
        repo_root=Path.cwd().resolve(),
        write_reports=False,
    )
    if eval_taxonomy_failed:
        raise ValueError("one or more required eval taxonomy gates failed")

    eval_summaries: list[tuple[str, Path, int]] = []
    for spec in eval_specs_from_config(config_data, args.config.parent):
        name, path_text = spec.split("=", 1)
        path = Path(path_text)
        item_count = count_jsonl_rows(path)
        if item_count < 20:
            raise ValueError(f"{name}: eval seed has {item_count} items; at least 20 are required")
        eval_summaries.append((name, path, item_count))
    return run_id, run_dir, eval_summaries


def print_preflight_result(run_id: str, run_dir: Path, eval_summaries: list[tuple[str, Path, int]]) -> None:
    print("preflight_status: pass")
    print(f"run_id: {run_id}")
    print(f"run_dir: {run_dir}")
    for name, path, item_count in eval_summaries:
        print(f"eval: {name} items={item_count} file={path}")


def update_manifest_for_completed_inference(
    run_dir: Path,
    provider: str | None,
    generation_model: str,
    judge_model: str,
    generation_endpoint_url: str,
    judge_endpoint_url: str,
    generation_api_key_env: str | None,
    judge_api_key_env: str | None,
    generation_temperature: float,
    judge_temperature: float,
    generation_max_tokens: int | None,
    judge_max_tokens: int | None,
) -> None:
    path = manifest_path(run_dir)
    manifest = read_json(path)
    manifest["model"] = {
        "name": generation_model,
        "provider": provider,
        "weight_update": False,
    }
    manifest["notes"] = "Completed no-weight HTTP chat-completions inference. No model weights updated."
    manifest["inference"] = {
        "generation": {
            "backend": "http-chat-completions",
            "endpoint_url": generation_endpoint_url,
            "api_key_env": generation_api_key_env,
            "model": generation_model,
            "temperature": generation_temperature,
            "max_tokens": generation_max_tokens,
        },
        "judge": {
            "backend": "http-chat-completions",
            "endpoint_url": judge_endpoint_url,
            "api_key_env": judge_api_key_env,
            "model": judge_model,
            "temperature": judge_temperature,
            "max_tokens": judge_max_tokens,
        },
    }
    write_json(path, manifest)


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
    batch_files = prompt_batch_files_from_manifest(run_dir)
    report = build_prompt_contract_report(batch_files)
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


def run_http_generation(
    eval_entry: dict[str, Any],
    arm: str,
    endpoint_url: str,
    api_key_env: str | None,
    model: str,
    temperature: float,
    max_tokens: int | None,
    timeout_seconds: float,
    overwrite: bool,
) -> None:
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
        backend="http-chat-completions",
        model=model,
        endpoint_url=endpoint_url,
        api_key_env=api_key_env,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout_seconds=timeout_seconds,
        overwrite=overwrite,
    )
    if exit_code != 0:
        raise ValueError(f"{eval_entry.get('name')}:{arm}: HTTP generation failed")

    status, normalized = validate_generations(batch_file, raw_output)
    if status != 0:
        raise ValueError(f"{eval_entry.get('name')}:{arm}: generation validation failed")
    write_generation_jsonl(normalized_output, normalized)


def run_http_generated_reference_judge(
    eval_entry: dict[str, Any],
    arm: str,
    endpoint_url: str,
    api_key_env: str | None,
    model: str,
    temperature: float,
    max_tokens: int | None,
    timeout_seconds: float,
    seed: int,
    overwrite: bool,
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
        backend="http-chat-completions",
        model=model,
        endpoint_url=endpoint_url,
        api_key_env=api_key_env,
        mock_winner="answer_1",
        temperature=temperature,
        max_tokens=max_tokens,
        timeout_seconds=timeout_seconds,
        overwrite=overwrite,
    )
    if exit_code != 0:
        raise ValueError(f"{eval_entry.get('name')}:{arm}: generated-reference judge failed")
    if convert_generated_judge(key_file, predictions, converted) != 0:
        raise ValueError(f"{eval_entry.get('name')}:{arm}: generated-reference convert failed")


def run_http_a3_judge(
    eval_entry: dict[str, Any],
    endpoint_url: str,
    api_key_env: str | None,
    model: str,
    temperature: float,
    max_tokens: int | None,
    timeout_seconds: float,
    overwrite: bool,
) -> None:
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
        backend="http-chat-completions",
        model=model,
        endpoint_url=endpoint_url,
        api_key_env=api_key_env,
        mock_winner="answer_1",
        temperature=temperature,
        max_tokens=max_tokens,
        timeout_seconds=timeout_seconds,
        overwrite=overwrite,
    )
    if exit_code != 0:
        raise ValueError(f"{eval_entry.get('name')}: A3 judge failed")
    if convert_pairwise_judge(key_file, predictions, converted) != 0:
        raise ValueError(f"{eval_entry.get('name')}: A3 convert failed")


def run_http_outputs(
    run_dir: Path,
    generation_endpoint_url: str,
    judge_endpoint_url: str,
    generation_api_key_env: str | None,
    judge_api_key_env: str | None,
    generation_model: str,
    judge_model: str,
    generation_temperature: float,
    judge_temperature: float,
    generation_max_tokens: int | None,
    judge_max_tokens: int | None,
    timeout_seconds: float,
    overwrite: bool,
) -> None:
    manifest = read_json(manifest_path(run_dir))
    evals = manifest.get("evals")
    if not isinstance(evals, list) or not evals:
        raise ValueError("manifest evals must be a non-empty list")

    for entry in evals:
        if not isinstance(entry, dict):
            raise ValueError("manifest eval entries must be objects")
        for arm in ("a0", "a2"):
            run_http_generation(
                entry,
                arm,
                generation_endpoint_url,
                generation_api_key_env,
                generation_model,
                generation_temperature,
                generation_max_tokens,
                timeout_seconds,
                overwrite,
            )
            run_http_generated_reference_judge(
                entry,
                arm,
                judge_endpoint_url,
                judge_api_key_env,
                judge_model,
                judge_temperature,
                judge_max_tokens,
                timeout_seconds,
                seed=0,
                overwrite=overwrite,
            )
        run_http_a3_judge(
            entry,
            judge_endpoint_url,
            judge_api_key_env,
            judge_model,
            judge_temperature,
            judge_max_tokens,
            timeout_seconds,
            overwrite,
        )


def infer_run_id(config_data: dict[str, Any], created_at: str, explicit_run_id: str | None) -> str:
    if explicit_run_id:
        return explicit_run_id
    template = config_data.get("run_id_template")
    if not isinstance(template, str) or not template:
        raise ValueError("run_id_template must be a non-empty string")
    return template.replace("YYYY-MM-DD", created_at)


def infer_run_dir(config_data: dict[str, Any], run_id: str, explicit_run_dir: Path | None) -> Path:
    if explicit_run_dir is not None:
        return explicit_run_dir
    output_layout = config_data.get("output_layout", {})
    if not isinstance(output_layout, dict):
        raise ValueError("output_layout must be an object")
    template = output_layout.get("run_dir_template")
    if not isinstance(template, str) or not template:
        raise ValueError("output_layout.run_dir_template must be a non-empty string")
    return Path(template.replace("{run_id}", run_id))


def run_pipeline(args: argparse.Namespace) -> int:
    run_id, run_dir, eval_summaries = preflight_http_baseline(args)
    if args.preflight_only:
        print_preflight_result(run_id, run_dir, eval_summaries)
        return 0

    exit_code = materialize_from_config(
        config_path=args.config,
        created_at=args.created_at,
        explicit_run_id=run_id,
        explicit_run_dir=run_dir,
        explicit_model_name=args.generation_model,
        overwrite=args.overwrite,
    )
    if exit_code != 0:
        return exit_code

    write_prompt_contract_gate(run_dir)

    run_http_outputs(
        run_dir=run_dir,
        generation_endpoint_url=args.generation_endpoint_url,
        judge_endpoint_url=args.judge_endpoint_url,
        generation_api_key_env=args.generation_api_key_env,
        judge_api_key_env=args.judge_api_key_env,
        generation_model=args.generation_model,
        judge_model=args.judge_model,
        generation_temperature=args.generation_temperature,
        judge_temperature=args.judge_temperature,
        generation_max_tokens=args.generation_max_tokens,
        judge_max_tokens=args.judge_max_tokens,
        timeout_seconds=args.timeout_seconds,
        overwrite=args.overwrite,
    )
    update_manifest_for_completed_inference(
        run_dir=run_dir,
        provider=args.provider,
        generation_model=args.generation_model,
        judge_model=args.judge_model,
        generation_endpoint_url=args.generation_endpoint_url,
        judge_endpoint_url=args.judge_endpoint_url,
        generation_api_key_env=args.generation_api_key_env,
        judge_api_key_env=args.judge_api_key_env,
        generation_temperature=args.generation_temperature,
        judge_temperature=args.judge_temperature,
        generation_max_tokens=args.generation_max_tokens,
        judge_max_tokens=args.judge_max_tokens,
    )

    report_file = run_dir / "report.json"
    write_json(report_file, build_report(manifest_path(run_dir)))
    print(f"wrote_report: {report_file}")

    readiness_file = run_dir / "pilot_readiness.json"
    readiness = build_readiness(report_file, args.target)
    write_json(readiness_file, readiness)
    print(f"readiness_status: {readiness['status']}")
    print(f"readiness_blockers: {len(readiness['blockers'])}")
    print(f"wrote_readiness_report: {readiness_file}")
    study_artifacts = maybe_write_micro_study_artifacts(
        report_file=report_file,
        run_dir=run_dir,
        config_data=read_json(args.config),
        overwrite=args.overwrite,
        config_path=args.config,
    )
    if study_artifacts:
        print(f"wrote_study_record: {study_artifacts['record_file']}")
        print(f"review_rows: {study_artifacts['review_rows']}")
        print(f"wrote_review_queue: {study_artifacts['review_queue_file']}")
        print(f"study_readiness_status: {study_artifacts['readiness_status']}")
        print(f"study_readiness_blockers: {study_artifacts['readiness_blockers']}")
        print(f"wrote_study_readiness_report: {study_artifacts['readiness_file']}")
    return 0 if readiness["status"] == "ready" else 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--created-at", default=dt.date.today().isoformat())
    parser.add_argument("--run-id")
    parser.add_argument("--run-dir", type=Path)
    parser.add_argument("--provider")
    parser.add_argument("--generation-endpoint-url", required=True)
    parser.add_argument("--judge-endpoint-url", required=True)
    parser.add_argument("--generation-api-key-env")
    parser.add_argument("--judge-api-key-env")
    parser.add_argument("--generation-model", required=True)
    parser.add_argument("--judge-model", required=True)
    parser.add_argument("--generation-temperature", default=0.0, type=float)
    parser.add_argument("--judge-temperature", default=0.0, type=float)
    parser.add_argument("--generation-max-tokens", type=int)
    parser.add_argument("--judge-max-tokens", type=int)
    parser.add_argument("--timeout-seconds", default=60.0, type=float)
    parser.add_argument("--target", choices=("adapter", "reranker"), default="reranker")
    parser.add_argument("--preflight-only", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    try:
        return run_pipeline(args)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

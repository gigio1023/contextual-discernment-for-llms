#!/usr/bin/env python
"""Materialize a no-weight baseline run from a JSON run config."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[1]
sys.path.insert(0, str(SCRIPT_DIR))
sys.path.insert(0, str(REPO_ROOT / "scripts" / "data"))

from check_decontamination import run_check as run_lexical_decontamination  # noqa: E402
from check_eval_failure_taxonomy import build_report as build_eval_taxonomy_report  # noqa: E402
from check_eval_seed_quality import DEFAULT_BANNED_TERMS  # noqa: E402
from check_eval_seed_quality import build_report as build_eval_seed_quality_report  # noqa: E402
from materialize_no_weight_baseline_run import display_path, materialize, write_json  # noqa: E402


SUPPORTED_SCHEMA = "no_weight_baseline_run_config_v0"


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root must be a JSON object")
    return value


def require_string(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field_name} must be a non-empty string")
    return value


def resolve_config_path(path_value: Any, config_dir: Path) -> Path:
    path = Path(require_string(path_value, "path"))
    if path.is_absolute():
        return path
    repo_relative = REPO_ROOT / path
    if repo_relative.exists():
        return repo_relative
    return config_dir / path


def render_template(value: str, run_id: str) -> str:
    return value.replace("{run_id}", run_id)


def run_id_from_config(config: dict[str, Any], created_at: str, explicit_run_id: str | None) -> str:
    if explicit_run_id:
        return explicit_run_id
    template = require_string(config.get("run_id_template"), "run_id_template")
    return template.replace("YYYY-MM-DD", created_at)


def run_dir_from_config(config: dict[str, Any], run_id: str, explicit_run_dir: Path | None) -> Path:
    if explicit_run_dir is not None:
        return explicit_run_dir
    output_layout = config.get("output_layout")
    if not isinstance(output_layout, dict):
        raise ValueError("output_layout must be an object")
    template = require_string(output_layout.get("run_dir_template"), "output_layout.run_dir_template")
    return Path(render_template(template, run_id))


def eval_specs_from_config(config: dict[str, Any], config_dir: Path) -> list[str]:
    evals = config.get("evals")
    if not isinstance(evals, list) or not evals:
        raise ValueError("evals must be a non-empty list")
    specs: list[str] = []
    for entry in evals:
        if not isinstance(entry, dict):
            raise ValueError("eval entries must be objects")
        name = require_string(entry.get("name"), "eval.name")
        path = resolve_config_path(entry.get("eval_file"), config_dir)
        if not path.exists():
            raise ValueError(f"{path}: eval file does not exist")
        specs.append(f"{name}={path}")
    return specs


def eval_files_by_name(config: dict[str, Any], config_dir: Path) -> dict[str, Path]:
    evals = config.get("evals")
    if not isinstance(evals, list) or not evals:
        raise ValueError("evals must be a non-empty list")
    files: dict[str, Path] = {}
    for entry in evals:
        if not isinstance(entry, dict):
            raise ValueError("eval entries must be objects")
        name = require_string(entry.get("name"), "eval.name")
        if name in files:
            raise ValueError(f"duplicate eval name {name}")
        path = resolve_config_path(entry.get("eval_file"), config_dir)
        if not path.exists():
            raise ValueError(f"{path}: eval file does not exist")
        files[name] = path
    return files


def configured_model_name(config: dict[str, Any], explicit_model_name: str | None) -> str:
    if explicit_model_name:
        return explicit_model_name
    default_backends = config.get("default_local_backends", {})
    if isinstance(default_backends, dict):
        generation = default_backends.get("generation", {})
        if isinstance(generation, dict) and isinstance(generation.get("model"), str):
            return generation["model"]
    return "manual-no-weight-baseline"


def data_gate_inputs(config: dict[str, Any], config_dir: Path) -> tuple[list[Path], list[Path]]:
    inputs = config.get("data_gate_inputs", {})
    if not isinstance(inputs, dict):
        raise ValueError("data_gate_inputs must be an object")
    train_values = inputs.get("train_files", [])
    eval_values = inputs.get("eval_files", [])
    if not isinstance(train_values, list) or not isinstance(eval_values, list):
        raise ValueError("data_gate_inputs train_files and eval_files must be lists")
    train_files = [resolve_config_path(value, config_dir) for value in train_values]
    eval_files = [resolve_config_path(value, config_dir) for value in eval_values]
    for path in train_files + eval_files:
        if not path.exists():
            raise ValueError(f"{path}: data gate input does not exist")
    return train_files, eval_files


def materialize_data_gates(
    config: dict[str, Any],
    config_dir: Path,
    run_id: str,
    run_dir: Path,
    explicit_run_dir: bool,
    repo_root: Path,
) -> tuple[list[dict[str, Any]], bool]:
    gates = config.get("data_gates", [])
    if not isinstance(gates, list):
        raise ValueError("data_gates must be a list")
    train_files, eval_files = data_gate_inputs(config, config_dir)
    manifest_gates: list[dict[str, Any]] = []
    failed = False
    for gate in gates:
        if not isinstance(gate, dict):
            raise ValueError("data gate entries must be objects")
        name = require_string(gate.get("name"), "data_gates.name")
        gate_type = require_string(gate.get("type"), "data_gates.type")
        required = gate.get("required", True)
        if not isinstance(required, bool):
            raise ValueError(f"{name}: required must be a boolean")
        report_template = require_string(
            gate.get("report_file_template"),
            f"{name}.report_file_template",
        )
        rendered_report_file = Path(render_template(report_template, run_id))
        if explicit_run_dir and not rendered_report_file.is_absolute():
            report_file = run_dir / "data_gates" / rendered_report_file.name
        else:
            report_file = rendered_report_file

        if gate_type == "lexical_decontamination":
            exit_code = run_lexical_decontamination(
                train_files=train_files,
                eval_files=eval_files,
                report_file=report_file,
                min_normalized_chars=80,
                min_tokens=12,
                jaccard_threshold=0.78,
                containment_threshold=0.92,
                warn_only=not required,
            )
            if exit_code != 0:
                failed = True
        elif gate_type == "semantic_overlap":
            # Embeddings are produced outside this materializer. The report path is
            # still recorded so the no-weight report can mark it missing or score it.
            pass
        else:
            raise ValueError(f"{name}: unsupported data gate type {gate_type}")

        manifest_gates.append(
            {
                "name": name,
                "type": gate_type,
                "report_file": display_path(report_file, repo_root),
                "required": required,
            }
        )
    return manifest_gates, failed


def optional_int(value: Any, default: int, field_name: str) -> int:
    if value is None:
        return default
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"{field_name} must be an integer")
    return value


def materialize_eval_quality_gates(
    config: dict[str, Any],
    config_dir: Path,
    run_id: str,
    run_dir: Path,
    explicit_run_dir: bool,
    repo_root: Path,
    write_reports: bool = True,
) -> tuple[list[dict[str, Any]], bool]:
    gates = config.get("eval_quality_gates", [])
    if not isinstance(gates, list):
        raise ValueError("eval_quality_gates must be a list")
    if not gates:
        return [], False

    eval_files = eval_files_by_name(config, config_dir)
    manifest_gates: list[dict[str, Any]] = []
    failed = False
    for gate in gates:
        if not isinstance(gate, dict):
            raise ValueError("eval quality gate entries must be objects")
        name = require_string(gate.get("name"), "eval_quality_gates.name")
        gate_type = require_string(gate.get("type"), f"{name}.type")
        if gate_type != "pairwise_seed_quality":
            raise ValueError(f"{name}: unsupported eval quality gate type {gate_type}")
        required = gate.get("required", True)
        if not isinstance(required, bool):
            raise ValueError(f"{name}: required must be a boolean")
        eval_name = require_string(gate.get("eval_name"), f"{name}.eval_name")
        if eval_name not in eval_files:
            raise ValueError(f"{name}: unknown eval_name {eval_name}")
        task_family = require_string(gate.get("task_family"), f"{name}.task_family")
        min_items = optional_int(gate.get("min_items"), 20, f"{name}.min_items")
        min_failure_types = optional_int(
            gate.get("min_failure_types"),
            3,
            f"{name}.min_failure_types",
        )
        min_domains = optional_int(gate.get("min_domains"), 3, f"{name}.min_domains")
        banned_terms = gate.get("banned_terms")
        if banned_terms is None:
            banned_terms = list(DEFAULT_BANNED_TERMS)
        if not isinstance(banned_terms, list) or not all(isinstance(item, str) for item in banned_terms):
            raise ValueError(f"{name}: banned_terms must be a list of strings")

        report = build_eval_seed_quality_report(
            eval_file=eval_files[eval_name],
            task_family=task_family,
            min_items=min_items,
            min_failure_types=min_failure_types,
            min_domains=min_domains,
            banned_terms=banned_terms,
        )
        if required and report["status"] != "pass":
            failed = True

        manifest_entry = {
            "name": name,
            "type": gate_type,
            "eval_name": eval_name,
            "required": required,
            "status": report["status"],
        }
        report_template = gate.get("report_file_template")
        if isinstance(report_template, str) and report_template:
            rendered_report_file = Path(render_template(report_template, run_id))
            if explicit_run_dir and not rendered_report_file.is_absolute():
                report_file = run_dir / "eval_gates" / rendered_report_file.name
            else:
                report_file = rendered_report_file
            if write_reports:
                write_json(report_file, report)
            manifest_entry["report_file"] = display_path(report_file, repo_root)
        manifest_gates.append(manifest_entry)

    return manifest_gates, failed


def materialize_eval_taxonomy_gates(
    config: dict[str, Any],
    config_dir: Path,
    run_id: str,
    run_dir: Path,
    explicit_run_dir: bool,
    repo_root: Path,
    write_reports: bool = True,
) -> tuple[list[dict[str, Any]], bool]:
    gates = config.get("eval_taxonomy_gates", [])
    if not isinstance(gates, list):
        raise ValueError("eval_taxonomy_gates must be a list")
    if not gates:
        return [], False

    eval_files = eval_files_by_name(config, config_dir)
    manifest_gates: list[dict[str, Any]] = []
    failed = False
    for gate in gates:
        if not isinstance(gate, dict):
            raise ValueError("eval taxonomy gate entries must be objects")
        name = require_string(gate.get("name"), "eval_taxonomy_gates.name")
        gate_type = require_string(gate.get("type"), f"{name}.type")
        if gate_type != "failure_taxonomy":
            raise ValueError(f"{name}: unsupported eval taxonomy gate type {gate_type}")
        required = gate.get("required", True)
        if not isinstance(required, bool):
            raise ValueError(f"{name}: required must be a boolean")
        eval_name = require_string(gate.get("eval_name"), f"{name}.eval_name")
        if eval_name not in eval_files:
            raise ValueError(f"{name}: unknown eval_name {eval_name}")
        taxonomy_file = resolve_config_path(gate.get("taxonomy_file"), config_dir)
        if not taxonomy_file.exists():
            raise ValueError(f"{name}: taxonomy file does not exist: {taxonomy_file}")

        report = build_eval_taxonomy_report(taxonomy_file, eval_files[eval_name])
        if required and report["status"] != "pass":
            failed = True

        manifest_entry = {
            "name": name,
            "type": gate_type,
            "eval_name": eval_name,
            "required": required,
            "status": report["status"],
        }
        report_template = gate.get("report_file_template")
        if isinstance(report_template, str) and report_template:
            rendered_report_file = Path(render_template(report_template, run_id))
            if explicit_run_dir and not rendered_report_file.is_absolute():
                report_file = run_dir / "eval_gates" / rendered_report_file.name
            else:
                report_file = rendered_report_file
            if write_reports:
                write_json(report_file, report)
            manifest_entry["report_file"] = display_path(report_file, repo_root)
        manifest_gates.append(manifest_entry)

    return manifest_gates, failed


def materialize_from_config(
    config_path: Path,
    created_at: str,
    explicit_run_id: str | None,
    explicit_run_dir: Path | None,
    explicit_model_name: str | None,
    overwrite: bool,
) -> int:
    config = read_json(config_path)
    if config.get("schema_version") != SUPPORTED_SCHEMA:
        raise ValueError(f"{config_path}: unsupported schema_version")
    if config.get("weight_update") is not False:
        raise ValueError("no-weight config must set weight_update to false")

    config_dir = config_path.parent
    repo_root = Path.cwd().resolve()
    run_id = run_id_from_config(config, created_at, explicit_run_id)
    run_dir = run_dir_from_config(config, run_id, explicit_run_dir)
    manifest_file = run_dir / "manifest.json"
    if manifest_file.exists() and not overwrite:
        raise ValueError(f"{manifest_file} already exists; pass --overwrite to replace it")

    data_gates, data_gate_failed = materialize_data_gates(
        config=config,
        config_dir=config_dir,
        run_id=run_id,
        run_dir=run_dir,
        explicit_run_dir=explicit_run_dir is not None,
        repo_root=repo_root,
    )
    eval_quality_gates, eval_quality_gate_failed = materialize_eval_quality_gates(
        config=config,
        config_dir=config_dir,
        run_id=run_id,
        run_dir=run_dir,
        explicit_run_dir=explicit_run_dir is not None,
        repo_root=repo_root,
    )
    eval_taxonomy_gates, eval_taxonomy_gate_failed = materialize_eval_taxonomy_gates(
        config=config,
        config_dir=config_dir,
        run_id=run_id,
        run_dir=run_dir,
        explicit_run_dir=explicit_run_dir is not None,
        repo_root=repo_root,
    )
    if data_gate_failed:
        print("error: one or more required data gates failed")
        return 1
    if eval_quality_gate_failed:
        print("error: one or more required eval quality gates failed")
        return 1
    if eval_taxonomy_gate_failed:
        print("error: one or more required eval taxonomy gates failed")
        return 1

    eval_specs = eval_specs_from_config(config, config_dir)
    model_name = configured_model_name(config, explicit_model_name)

    manifest = materialize(
        run_dir=run_dir,
        run_id=run_id,
        created_at=created_at,
        model_name=model_name,
        model_provider=None,
        eval_specs=eval_specs,
        seed=0,
        overwrite=overwrite,
    )
    if data_gates:
        manifest["data_gates"] = data_gates
    if eval_quality_gates:
        manifest["eval_quality_gates"] = eval_quality_gates
    if eval_taxonomy_gates:
        manifest["eval_taxonomy_gates"] = eval_taxonomy_gates
    micro_study = config.get("micro_study")
    if isinstance(micro_study, dict):
        manifest["micro_study"] = micro_study
    promotion_rule = config.get("promotion_rule")
    if isinstance(promotion_rule, str) and promotion_rule:
        manifest["promotion_rule"] = promotion_rule
    manifest["run_config"] = {
        "config_file": display_path(config_path, repo_root),
        "schema_version": config.get("schema_version"),
        "purpose": config.get("purpose"),
    }
    write_json(run_dir / "manifest.json", manifest)

    print(f"wrote_manifest: {run_dir / 'manifest.json'}")
    print(f"run_dir: {run_dir}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--created-at", default=dt.date.today().isoformat())
    parser.add_argument("--run-id")
    parser.add_argument("--run-dir", type=Path)
    parser.add_argument("--model-name")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    try:
        return materialize_from_config(
            config_path=args.config,
            created_at=args.created_at,
            explicit_run_id=args.run_id,
            explicit_run_dir=args.run_dir,
            explicit_model_name=args.model_name,
            overwrite=args.overwrite,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

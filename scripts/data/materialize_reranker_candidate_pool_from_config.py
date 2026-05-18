#!/usr/bin/env python
"""Materialize a reranker candidate pool from a JSON config."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from build_reranker_candidate_pool import build_candidate_pool


SUPPORTED_SCHEMA = "reranker_candidate_pool_config_v0"


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root must be a JSON object")
    return value


def require_string(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string")
    return value


def resolve_path(path_value: Any, config_dir: Path) -> Path:
    path = Path(require_string(path_value, "eval_file"))
    if path.is_absolute():
        return path
    repo_path = Path.cwd() / path
    if repo_path.exists():
        return repo_path
    return config_dir / path


def eval_specs_from_config(config: dict[str, Any], config_dir: Path) -> list[str]:
    evals = config.get("evals")
    if not isinstance(evals, list) or not evals:
        raise ValueError("evals must be a non-empty list")
    specs: list[str] = []
    seen_names: set[str] = set()
    for index, entry in enumerate(evals, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"evals[{index}] must be an object")
        name = require_string(entry.get("name"), f"evals[{index}].name")
        if name in seen_names:
            raise ValueError(f"duplicate eval name {name}")
        seen_names.add(name)
        eval_file = resolve_path(entry.get("eval_file"), config_dir)
        if not eval_file.exists():
            raise ValueError(f"{eval_file}: eval file does not exist")
        specs.append(f"{name}={eval_file}")
    return specs


def materialize_from_config(
    config_path: Path,
    output_file: Path,
    audit_file: Path,
    allow_private: bool,
) -> int:
    config = read_json(config_path)
    if config.get("schema_version") != SUPPORTED_SCHEMA:
        raise ValueError(f"{config_path}: unsupported schema_version")
    if config.get("training_data") is not False:
        raise ValueError("candidate-pool config must set training_data to false")

    split = require_string(config.get("split"), "split")
    seed = config.get("candidate_order_seed", 0)
    if not isinstance(seed, int):
        raise ValueError("candidate_order_seed must be an integer")

    eval_specs = eval_specs_from_config(config, config_path.parent)
    return build_candidate_pool(
        eval_specs=eval_specs,
        output_file=output_file,
        audit_file=audit_file,
        seed=seed,
        split=split,
        allow_private=allow_private,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--audit-file", required=True, type=Path)
    parser.add_argument("--allow-private", action="store_true")
    args = parser.parse_args()

    try:
        return materialize_from_config(
            config_path=args.config,
            output_file=args.output_file,
            audit_file=args.audit_file,
            allow_private=args.allow_private,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

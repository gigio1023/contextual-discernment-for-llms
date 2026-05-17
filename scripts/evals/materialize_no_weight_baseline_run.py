#!/usr/bin/env python
"""Materialize a no-weight baseline run directory without calling model APIs."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from pathlib import Path
from typing import Any

from prepare_generation_batch import prepare as prepare_generation_batch
from prepare_pairwise_judge_batch import prepare as prepare_pairwise_judge_batch


def parse_eval_spec(spec: str) -> tuple[str, Path]:
    if "=" not in spec:
        raise ValueError(f"{spec}: expected NAME=PATH")
    name, path = spec.split("=", 1)
    name = name.strip()
    path = path.strip()
    if not name:
        raise ValueError(f"{spec}: eval name is empty")
    if not path:
        raise ValueError(f"{spec}: eval path is empty")
    eval_path = Path(path)
    if not eval_path.exists():
        raise ValueError(f"{spec}: eval file does not exist")
    return name, eval_path


def slugify(value: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", value).strip("_").lower()
    if not slug:
        raise ValueError(f"{value}: eval name cannot be converted to a safe directory name")
    return slug


def display_path(path: Path, repo_root: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(repo_root))
    except ValueError:
        return str(resolved)


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def build_eval_entry(
    name: str,
    eval_file: Path,
    eval_dir: Path,
    repo_root: Path,
    seed: int,
) -> dict[str, Any]:
    artifacts = {
        "a0_generation_batch": eval_dir / "a0_generation_batch.jsonl",
        "a2_generation_batch": eval_dir / "a2_generation_batch.jsonl",
        "a3_judge_batch": eval_dir / "a3_judge_batch.jsonl",
        "a3_judge_key": eval_dir / "a3_judge_key.jsonl",
    }
    expected_outputs = {
        "a0_generations": eval_dir / "a0_generations.jsonl",
        "a2_generations": eval_dir / "a2_generations.jsonl",
        "a0_vs_reference_judge_batch": eval_dir / "a0_vs_reference_judge_batch.jsonl",
        "a0_vs_reference_key": eval_dir / "a0_vs_reference_key.jsonl",
        "a0_vs_reference_judge_predictions": eval_dir / "a0_vs_reference_judge_predictions.jsonl",
        "a0_vs_reference_converted": eval_dir / "a0_vs_reference_converted.jsonl",
        "a2_vs_reference_judge_batch": eval_dir / "a2_vs_reference_judge_batch.jsonl",
        "a2_vs_reference_key": eval_dir / "a2_vs_reference_key.jsonl",
        "a2_vs_reference_judge_predictions": eval_dir / "a2_vs_reference_judge_predictions.jsonl",
        "a2_vs_reference_converted": eval_dir / "a2_vs_reference_converted.jsonl",
        "a3_judge_predictions": eval_dir / "a3_judge_predictions.jsonl",
        "a3_candidate_predictions": eval_dir / "a3_candidate_predictions.jsonl",
    }

    prepare_generation_batch(eval_file, artifacts["a0_generation_batch"], "a0")
    prepare_generation_batch(eval_file, artifacts["a2_generation_batch"], "a2")
    prepare_pairwise_judge_batch(
        eval_file,
        artifacts["a3_judge_batch"],
        artifacts["a3_judge_key"],
        seed,
    )

    return {
        "name": name,
        "eval_file": display_path(eval_file, repo_root),
        "artifacts": {
            key: display_path(path, repo_root)
            for key, path in sorted(artifacts.items())
        },
        "expected_outputs": {
            key: display_path(path, repo_root)
            for key, path in sorted(expected_outputs.items())
        },
    }


def materialize(
    run_dir: Path,
    run_id: str,
    created_at: str,
    model_name: str,
    model_provider: str | None,
    eval_specs: list[str],
    seed: int,
    overwrite: bool,
) -> dict[str, Any]:
    if not run_id:
        raise ValueError("run_id is required")
    if not eval_specs:
        raise ValueError("at least one --eval NAME=PATH is required")

    manifest_path = run_dir / "manifest.json"
    if manifest_path.exists() and not overwrite:
        raise ValueError(f"{manifest_path} already exists; pass --overwrite to replace it")

    repo_root = Path.cwd().resolve()
    parsed = [parse_eval_spec(spec) for spec in eval_specs]
    names = [name for name, _ in parsed]
    if len(names) != len(set(names)):
        raise ValueError("duplicate eval name")

    slugs = [slugify(name) for name in names]
    if len(slugs) != len(set(slugs)):
        raise ValueError("duplicate eval directory slug")

    run_dir.mkdir(parents=True, exist_ok=True)
    eval_entries: list[dict[str, Any]] = []
    for (name, eval_file), slug in zip(parsed, slugs, strict=True):
        eval_dir = run_dir / slug
        eval_dir.mkdir(parents=True, exist_ok=True)
        eval_entries.append(
            build_eval_entry(
                name=name,
                eval_file=eval_file,
                eval_dir=eval_dir,
                repo_root=repo_root,
                seed=seed,
            )
        )

    manifest: dict[str, Any] = {
        "schema_version": "no_weight_baseline_manifest_v0",
        "run_id": run_id,
        "created_at": created_at,
        "model": {
            "name": model_name,
            "provider": model_provider,
            "weight_update": False,
        },
        "seed": seed,
        "notes": "Materialized prompt and judge batches only. No model inference has been run.",
        "evals": eval_entries,
    }
    write_json(manifest_path, manifest)
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--created-at", default=dt.date.today().isoformat())
    parser.add_argument("--model-name", default="manual-no-weight-baseline")
    parser.add_argument("--model-provider")
    parser.add_argument("--eval", action="append", dest="eval_specs", required=True)
    parser.add_argument("--seed", default=0, type=int)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    try:
        materialize(
            run_dir=args.run_dir,
            run_id=args.run_id,
            created_at=args.created_at,
            model_name=args.model_name,
            model_provider=args.model_provider,
            eval_specs=args.eval_specs,
            seed=args.seed,
            overwrite=args.overwrite,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    print(f"wrote_manifest: {args.run_dir / 'manifest.json'}")
    print(f"run_dir: {args.run_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

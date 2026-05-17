#!/usr/bin/env python
"""Finalize reviewed no-weight micro-study artifacts into a decision package."""

from __future__ import annotations

import argparse
from pathlib import Path

from command_log_utils import append_command_log
from check_micro_study_evidence_package import blocker_summary_lines
from check_micro_study_evidence_package import build_package_report
from check_micro_study_evidence_package import write_json as write_package_json
from check_micro_study_record_readiness import build_readiness as build_record_readiness
from check_micro_study_record_readiness import write_json as write_readiness_json
from write_micro_study_miss_analysis import build_analysis as build_miss_analysis
from write_micro_study_miss_analysis import write_json as write_miss_analysis_json
from write_micro_study_miss_analysis import write_markdown as write_miss_analysis_markdown


def existing_run_file(run_dir: Path, name: str) -> Path:
    path = run_dir / name
    if not path.exists():
        raise ValueError(f"{path}: required file does not exist")
    return path


def check_output(path: Path, overwrite: bool) -> None:
    if path.exists() and not overwrite:
        raise ValueError(f"{path} already exists; pass --overwrite to replace it")


def finalize(
    *,
    run_dir: Path,
    config: Path,
    taxonomy: Path,
    require_real_model: bool,
    require_command_log: bool,
    require_gpu_runtime: bool,
    overwrite: bool,
) -> dict[str, object]:
    review_queue = existing_run_file(run_dir, "review-queue.jsonl")
    study_record = existing_run_file(run_dir, "study-record.md")

    miss_analysis_json = run_dir / "miss-analysis.json"
    miss_analysis_md = run_dir / "miss-analysis.md"
    study_readiness = run_dir / "study-readiness.json"
    evidence_package = run_dir / "evidence-package.json"
    for path in (miss_analysis_json, miss_analysis_md, study_readiness, evidence_package):
        check_output(path, overwrite)

    miss_analysis = build_miss_analysis(review_queue, taxonomy)
    write_miss_analysis_json(miss_analysis_json, miss_analysis)
    write_miss_analysis_markdown(miss_analysis_md, miss_analysis)

    readiness = build_record_readiness(study_record, config_path=config)
    write_readiness_json(study_readiness, readiness)

    package_report = build_package_report(
        run_dir=run_dir,
        require_real_model=require_real_model,
        require_command_log=require_command_log,
        require_gpu_runtime=require_gpu_runtime,
        config_path=config,
        taxonomy_path=taxonomy,
    )
    write_package_json(evidence_package, package_report)

    return {
        "miss_analysis_status": str(miss_analysis["status"]),
        "study_readiness_status": str(readiness["status"]),
        "evidence_package_status": str(package_report["status"]),
        "evidence_package_blockers": len(package_report["blockers"]),
        "evidence_package_warnings": len(package_report["warnings"]),
        "evidence_package_blocker_lines": blocker_summary_lines(package_report["blockers"]),
        "miss_analysis_json": str(miss_analysis_json),
        "miss_analysis_md": str(miss_analysis_md),
        "study_readiness": str(study_readiness),
        "evidence_package": str(evidence_package),
    }


def write_current_evidence_package(
    *,
    run_dir: Path,
    config: Path,
    taxonomy: Path,
    require_real_model: bool,
    require_command_log: bool,
    require_gpu_runtime: bool,
) -> None:
    package_report = build_package_report(
        run_dir=run_dir,
        require_real_model=require_real_model,
        require_command_log=require_command_log,
        require_gpu_runtime=require_gpu_runtime,
        config_path=config,
        taxonomy_path=taxonomy,
    )
    write_package_json(run_dir / "evidence-package.json", package_report)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--taxonomy", required=True, type=Path)
    parser.add_argument("--require-real-model", action="store_true")
    parser.add_argument("--require-command-log", action="store_true")
    parser.add_argument("--require-gpu-runtime", action="store_true")
    parser.add_argument("--command-log", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    returncode = 1
    try:
        result = finalize(
            run_dir=args.run_dir,
            config=args.config,
            taxonomy=args.taxonomy,
            require_real_model=args.require_real_model,
            require_command_log=args.require_command_log,
            require_gpu_runtime=args.require_gpu_runtime,
            overwrite=args.overwrite,
        )
    except ValueError as exc:
        print(f"error: {exc}")
    else:
        blocker_lines = result.pop("evidence_package_blocker_lines")
        for key, value in result.items():
            print(f"{key}: {value}")
        if isinstance(blocker_lines, list):
            for line in blocker_lines:
                print(line)
        returncode = 0 if result["evidence_package_status"] == "ready" else 1
    if args.command_log is not None:
        append_command_log(args.command_log, returncode=returncode, accepted_returncodes=(0, 1))
        write_current_evidence_package(
            run_dir=args.run_dir,
            config=args.config,
            taxonomy=args.taxonomy,
            require_real_model=args.require_real_model,
            require_command_log=args.require_command_log,
            require_gpu_runtime=args.require_gpu_runtime,
        )
    return returncode


if __name__ == "__main__":
    raise SystemExit(main())

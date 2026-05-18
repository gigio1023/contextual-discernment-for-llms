#!/usr/bin/env python
"""Classify a saved Colab runtime report for project training suitability."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


SUPPORTED_SCHEMA = "colab_runtime_report_v0"
CORE_PACKAGES = ("torch", "transformers", "datasets", "trl", "peft", "accelerate")
OPTIONAL_GPU_PACKAGES = ("bitsandbytes", "xformers", "unsloth")


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"{path}: cannot read file: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root must be a JSON object")
    return value


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def issue(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def package_missing(packages: dict[str, Any], name: str) -> bool:
    value = packages.get(name)
    if value is None:
        return True
    if isinstance(value, str) and value.lower() in {"not installed", "missing", "none"}:
        return True
    return False


def bool_value(value: Any) -> bool:
    return value is True


def float_value(value: Any, field: str) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    raise ValueError(f"{field} must be a number")


def classify_report(report: dict[str, Any]) -> dict[str, Any]:
    if report.get("schema_version") != SUPPORTED_SCHEMA:
        raise ValueError(f"expected schema_version {SUPPORTED_SCHEMA}")

    runtime = report.get("runtime", {})
    torch_report = report.get("torch", {})
    packages = report.get("packages", {})
    if not isinstance(runtime, dict):
        raise ValueError("runtime must be an object")
    if not isinstance(torch_report, dict):
        raise ValueError("torch must be an object")
    if not isinstance(packages, dict):
        raise ValueError("packages must be an object")

    blockers: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    recommendations: list[str] = []

    if package_missing(packages, "uv"):
        warnings.append(issue("uv_missing", "uv was not found in the runtime report."))

    missing_core = [name for name in CORE_PACKAGES if package_missing(packages, name)]
    if missing_core:
        warnings.append(
            issue(
                "core_packages_missing",
                "Core Hugging Face training packages are not all installed yet.",
                missing=missing_core,
            )
        )

    missing_optional = [name for name in OPTIONAL_GPU_PACKAGES if package_missing(packages, name)]
    if missing_optional:
        warnings.append(
            issue(
                "gpu_packages_missing",
                "GPU training helper packages are not all installed yet.",
                missing=missing_optional,
            )
        )

    tpu_present = bool(runtime.get("colab_tpu_addr") or runtime.get("tpu_name"))
    torch_installed = bool_value(torch_report.get("torch_installed"))
    cuda_available = bool_value(torch_report.get("cuda_available"))
    cuda_smoke = report.get("cuda_smoke")

    if not torch_installed:
        blockers.append(issue("torch_missing", "PyTorch is not installed in this runtime."))
        status = "diagnostics_only"
        recommendations.append("Install the project stack before running any GPU-backed workflow.")
    elif not cuda_available:
        if tpu_present:
            blockers.append(
                issue(
                    "tpu_not_default_path",
                    "A TPU runtime was detected, but the default project path is CUDA GPU plus PyTorch/TRL/PEFT/Unsloth.",
                )
            )
            status = "diagnostics_only"
            recommendations.append("Use a GPU runtime for the default Unsloth/QLoRA path.")
        else:
            blockers.append(issue("cuda_missing", "No CUDA GPU is available in this runtime."))
            status = "diagnostics_only"
            recommendations.append("Switch Colab to a GPU runtime before training or model inference.")
    else:
        memory_gb = float_value(torch_report.get("gpu_total_memory_gb"), "torch.gpu_total_memory_gb")
        gpu_name = torch_report.get("gpu_name", "unknown GPU")
        if memory_gb < 14:
            blockers.append(
                issue(
                    "gpu_memory_too_small",
                    "GPU memory is below the project minimum for even a reliable small QLoRA smoke run.",
                    gpu_name=gpu_name,
                    gpu_total_memory_gb=memory_gb,
                )
            )
            status = "diagnostics_only"
            recommendations.append("Use this runtime for diagnostics only.")
        elif memory_gb < 20:
            status = "smoke_capable"
            recommendations.append(
                "Use this runtime for diagnostics, data/eval smoke checks, and tiny public-synthetic QLoRA smoke runs."
            )
        elif memory_gb < 32:
            status = "limited_pilot_candidate"
            recommendations.append(
                "Use this runtime for a limited 7B QLoRA pilot only after no-weight and data gates pass."
            )
        else:
            status = "serious_pilot_candidate"
            recommendations.append(
                "This runtime is suitable for the first serious 7B/14B QLoRA adapter or reranker pilot after gates pass."
            )

        if isinstance(cuda_smoke, dict):
            smoke_status = cuda_smoke.get("status")
            if smoke_status != "pass":
                blockers.append(
                    issue(
                        "cuda_smoke_failed",
                        "CUDA is available, but the T4-class smoke check did not pass.",
                        smoke_status=smoke_status,
                    )
                )
                status = "diagnostics_only"
            else:
                recommendations.append("The CUDA smoke check passed and used the GPU.")
        else:
            warnings.append(
                issue(
                    "cuda_smoke_missing",
                    "The runtime report does not include a CUDA smoke result. Run the T4 CUDA smoke cell before relying on this GPU.",
                )
            )

    if status != "diagnostics_only" and missing_core:
        recommendations.append("Install missing core packages before running a training scaffold.")
    if status != "diagnostics_only" and missing_optional:
        recommendations.append("Install missing GPU helper packages before using Unsloth or 4-bit QLoRA.")

    return {
        "schema_version": "colab_runtime_check_report_v0",
        "input_schema_version": report.get("schema_version"),
        "status": status,
        "runtime_summary": {
            "gpu_name": torch_report.get("gpu_name"),
            "gpu_total_memory_gb": torch_report.get("gpu_total_memory_gb"),
            "cuda_available": cuda_available,
            "bf16_supported": torch_report.get("bf16_supported"),
            "tpu_present": tpu_present,
        },
        "blockers": blockers,
        "warnings": warnings,
        "recommendations": recommendations,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--output-file", type=Path)
    args = parser.parse_args()

    try:
        result = classify_report(read_json(args.report))
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    if args.output_file:
        write_json(args.output_file, result)

    print(f"status: {result['status']}")
    print(f"blockers: {len(result['blockers'])}")
    print(f"warnings: {len(result['warnings'])}")
    if args.output_file:
        print(f"wrote_report: {args.output_file}")
    return 2 if result["blockers"] else 0


if __name__ == "__main__":
    raise SystemExit(main())

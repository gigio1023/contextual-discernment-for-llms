#!/usr/bin/env python
"""Run a small CUDA smoke check for Colab T4-class runtimes."""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def run_smoke(matrix_size: int, iterations: int) -> dict[str, Any]:
    import torch

    if not torch.cuda.is_available():
        return {
            "schema_version": "colab_t4_cuda_smoke_v0",
            "status": "blocked",
            "blockers": ["CUDA is not available. Switch Colab to a GPU runtime."],
            "torch_version": torch.__version__,
        }

    device = torch.device("cuda:0")
    props = torch.cuda.get_device_properties(device)
    dtype = torch.float16

    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats(device)

    a = torch.randn((matrix_size, matrix_size), device=device, dtype=dtype)
    b = torch.randn((matrix_size, matrix_size), device=device, dtype=dtype)

    for _ in range(2):
        _ = a @ b
    torch.cuda.synchronize(device)

    started = time.perf_counter()
    checksum = 0.0
    for _ in range(iterations):
        c = a @ b
        checksum += float(c[0, 0].detach().cpu())
    torch.cuda.synchronize(device)
    elapsed_seconds = time.perf_counter() - started

    peak_memory_gb = torch.cuda.max_memory_allocated(device) / (1024**3)
    total_memory_gb = props.total_memory / (1024**3)
    flops = 2 * (matrix_size**3) * iterations
    tflops = flops / elapsed_seconds / 1e12 if elapsed_seconds else 0.0

    blockers: list[str] = []
    warnings: list[str] = []
    if total_memory_gb < 14:
        blockers.append("GPU memory is below the project minimum for a T4-class smoke path.")
    if "T4" not in props.name and total_memory_gb < 20:
        warnings.append("This is a T4-class memory profile, but the GPU name is not Tesla T4.")

    return {
        "schema_version": "colab_t4_cuda_smoke_v0",
        "status": "pass" if not blockers else "blocked",
        "gpu": {
            "name": props.name,
            "total_memory_gb": round(total_memory_gb, 2),
            "compute_capability": f"{props.major}.{props.minor}",
        },
        "torch": {
            "version": torch.__version__,
            "cuda_version": torch.version.cuda,
            "bf16_supported": bool(torch.cuda.is_bf16_supported()),
        },
        "smoke": {
            "matrix_size": matrix_size,
            "iterations": iterations,
            "dtype": str(dtype).replace("torch.", ""),
            "elapsed_seconds": round(elapsed_seconds, 4),
            "estimated_tflops": round(tflops, 3),
            "peak_memory_gb": round(peak_memory_gb, 3),
            "checksum": round(checksum, 6),
        },
        "blockers": blockers,
        "warnings": warnings,
        "decision": (
            "T4-class CUDA smoke is usable for diagnostics and tiny public-synthetic QLoRA checks."
            if not blockers
            else "Do not run GPU-backed training on this runtime."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix-size", default=4096, type=int)
    parser.add_argument("--iterations", default=8, type=int)
    parser.add_argument("--output-file", type=Path)
    args = parser.parse_args()

    if args.matrix_size < 1024:
        print("error: --matrix-size must be at least 1024")
        return 1
    if args.iterations < 1:
        print("error: --iterations must be at least 1")
        return 1

    try:
        report = run_smoke(args.matrix_size, args.iterations)
    except Exception as exc:
        report = {
            "schema_version": "colab_t4_cuda_smoke_v0",
            "status": "blocked",
            "blockers": [f"CUDA smoke failed: {exc}"],
            "warnings": [],
        }

    if args.output_file:
        write_json(args.output_file, report)

    print(f"status: {report['status']}")
    for blocker in report.get("blockers", []):
        print(f"blocker: {blocker}")
    for warning in report.get("warnings", []):
        print(f"warning: {warning}")
    smoke = report.get("smoke")
    if isinstance(smoke, dict):
        print(f"gpu: {report['gpu']['name']}")
        print(f"peak_memory_gb: {smoke['peak_memory_gb']}")
        print(f"estimated_tflops: {smoke['estimated_tflops']}")
    if args.output_file:
        print(f"wrote_report: {args.output_file}")
    return 0 if report["status"] == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())

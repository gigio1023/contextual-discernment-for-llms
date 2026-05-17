#!/usr/bin/env python
"""Run a recorded no-weight Transformers runtime plan while reusing one CUDA model load."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import run_transformers_chat_batch as transformers_batch


def utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")


def flag_value(command: list[str], flag: str, default: str | None = None) -> str | None:
    if flag not in command:
        return default
    index = command.index(flag)
    if index + 1 >= len(command):
        raise ValueError(f"{flag}: missing value")
    return command[index + 1]


def has_flag(command: list[str], flag: str) -> bool:
    return flag in command


def is_transformers_command(command: list[str]) -> bool:
    return len(command) >= 5 and command[:4] == ["uv", "run", "--no-sync", "python"] and (
        command[4] == "scripts/evals/run_transformers_chat_batch.py"
    )


def python_subprocess_command(command: list[str]) -> list[str]:
    if command[:4] == ["uv", "run", "--no-sync", "python"]:
        return [sys.executable, *command[4:]]
    return command


def parse_transformers_args(command: list[str]) -> SimpleNamespace:
    output_file = flag_value(command, "--output-file")
    if output_file is None:
        raise ValueError("transformers command missing --output-file")
    return SimpleNamespace(
        batch_file=Path(str(flag_value(command, "--batch-file"))),
        output_file=Path(output_file),
        mode=str(flag_value(command, "--mode")),
        model=str(flag_value(command, "--model", "Qwen/Qwen2.5-Coder-7B-Instruct")),
        max_new_tokens=int(str(flag_value(command, "--max-new-tokens", "256"))),
        temperature=float(str(flag_value(command, "--temperature", "0"))),
        torch_dtype=str(flag_value(command, "--torch-dtype", "float16")),
        load_in_4bit=has_flag(command, "--load-in-4bit"),
        trust_remote_code=has_flag(command, "--trust-remote-code"),
        batch_size=int(str(flag_value(command, "--batch-size", "4"))),
        limit=int(str(flag_value(command, "--limit"))) if flag_value(command, "--limit") else None,
        validate_only=has_flag(command, "--validate-only"),
        overwrite=has_flag(command, "--overwrite"),
        resume_existing=True,
    )


def run_transformers_command(
    command: list[str],
    model_cache: dict[tuple[str, str, bool, bool], tuple[Any, Any, Any]],
) -> dict[str, Any]:
    args = parse_transformers_args(command)
    rows = transformers_batch.read_jsonl(args.batch_file)
    transformers_batch.validate_rows(rows, args.batch_file, args.mode)
    if args.limit is not None:
        rows = rows[: args.limit]
    if args.output_file.exists() and not args.overwrite:
        raise ValueError(f"{args.output_file} already exists; pass --overwrite to replace it")

    expected_ids = {str(row["id"]) for row in rows}
    output_by_id = transformers_batch.existing_output_index(args.output_file, expected_ids)
    remaining_rows = [row for row in rows if str(row["id"]) not in output_by_id]
    if output_by_id:
        print(
            f"resume_existing: {args.output_file} {len(output_by_id)}/{len(rows)} rows already present",
            flush=True,
        )
    if not remaining_rows:
        transformers_batch.write_jsonl(
            args.output_file,
            transformers_batch.ordered_output_rows(rows, output_by_id),
        )
        print(f"resume_existing: {args.output_file} complete {len(output_by_id)}/{len(rows)} rows", flush=True)
        return {
            "mode": args.mode,
            "items": len(output_by_id),
            "backend": "transformers-cuda",
            "model": args.model,
            "output_file": str(args.output_file),
            "resumed_existing": len(output_by_id),
        }

    cache_key = (args.model, args.torch_dtype, bool(args.load_in_4bit), bool(args.trust_remote_code))
    if cache_key not in model_cache:
        torch, tokenizer, model = transformers_batch.load_model(args)
        model_cache[cache_key] = (torch, tokenizer, model)
    torch, tokenizer, model = model_cache[cache_key]

    for chunk in transformers_batch.chunk_rows(remaining_rows, args.batch_size):
        messages_batch = [transformers_batch.normalized_messages(row, args.batch_file) for row in chunk]
        try:
            texts = transformers_batch.generate_responses(
                torch=torch,
                tokenizer=tokenizer,
                model=model,
                messages_batch=messages_batch,
                max_new_tokens=args.max_new_tokens,
                temperature=args.temperature,
            )
        except RuntimeError as exc:
            if args.batch_size <= 1 or "out of memory" not in str(exc).lower():
                raise
            if hasattr(torch.cuda, "empty_cache"):
                torch.cuda.empty_cache()
            texts = [
                transformers_batch.generate_response(
                    torch=torch,
                    tokenizer=tokenizer,
                    model=model,
                    messages=messages,
                    max_new_tokens=args.max_new_tokens,
                    temperature=args.temperature,
                )
                for messages in messages_batch
            ]
        for row, text in zip(chunk, texts, strict=True):
            item_id = str(row["id"])
            if args.mode == "generation":
                output_by_id[item_id] = {
                    "id": item_id,
                    "arm": row["arm"],
                    "response": text,
                    "backend": "transformers-cuda",
                    "model": args.model,
                }
                continue

            from run_judge_batch import parse_judge_payload

            prediction = parse_judge_payload(text, item_id)
            output_by_id[item_id] = {
                "id": item_id,
                "winner": prediction["winner"],
                "raw_response": text,
                "backend": "transformers-cuda",
                "model": args.model,
            }
            for optional_field in ("confidence", "reason", "failure_type_if_any", "parse_warning"):
                if optional_field in prediction:
                    output_by_id[item_id][optional_field] = prediction[optional_field]
        transformers_batch.write_jsonl(
            args.output_file,
            transformers_batch.ordered_output_rows(rows, output_by_id),
        )
        print(
            f"progress: {args.output_file} {len(output_by_id)}/{len(rows)} rows",
            flush=True,
        )

    return {
        "mode": args.mode,
        "items": len(output_by_id),
        "backend": "transformers-cuda",
        "model": args.model,
        "output_file": str(args.output_file),
        "resumed_existing": len(output_by_id) - len(remaining_rows),
    }


def runtime_probe() -> dict[str, Any]:
    probe: dict[str, Any] = {"checked_at": utc_now()}
    nvidia_smi = shutil.which("nvidia-smi")
    if nvidia_smi:
        nvidia = subprocess.run([nvidia_smi], text=True, capture_output=True, check=False)
        probe["nvidia_smi"] = {
            "available": True,
            "returncode": nvidia.returncode,
            "stdout": nvidia.stdout[-4000:],
            "stderr": nvidia.stderr[-4000:],
        }
    else:
        probe["nvidia_smi"] = {"available": False}
    try:
        import torch

        probe["torch"] = {
            "version": torch.__version__,
            "cuda_available": bool(torch.cuda.is_available()),
            "device_count": int(torch.cuda.device_count()),
            "device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        }
    except Exception as exc:  # pragma: no cover - runtime diagnostic only.
        probe["torch"] = {"error": repr(exc)}
    return probe


def run_plan(runtime_limitation: Path, stop_after: int | None, start_at: int) -> int:
    if start_at < 1:
        raise ValueError("--start-at must be >= 1")
    repo_root = Path.cwd().resolve()
    limitation = read_json(runtime_limitation)
    commands = limitation.get("exact_next_commands")
    if not isinstance(commands, list):
        raise ValueError(f"{runtime_limitation}: missing exact_next_commands list")

    run_id = str(limitation["run_id"])
    run_dir = repo_root / "experiments" / "no_weight_baseline_v0" / run_id
    manifest_path = run_dir / "manifest.json"
    manifest = read_json(manifest_path)
    manifest.setdefault("artifacts", {})["runtime_report"] = str(
        Path("experiments") / "no_weight_baseline_v0" / run_id / "runtime-report.json"
    )
    manifest["status"] = "runtime_running"
    write_json(manifest_path, manifest)

    model_cache: dict[tuple[str, str, bool, bool], tuple[Any, Any, Any]] = {}
    command_log: list[dict[str, Any]] = []
    runtime_report: dict[str, Any] = {
        "schema_version": "transformers_runtime_plan_report_v0",
        "run_id": run_id,
        "started_at": utc_now(),
        "status": "running",
        "runtime_probe": runtime_probe(),
        "commands_total": len(commands),
        "commands_completed": start_at - 1,
        "commands_started_at": start_at,
    }
    write_json(run_dir / "runtime-report.json", runtime_report)

    for index, command in enumerate(commands, start=1):
        if index < start_at:
            continue
        if stop_after is not None and index > stop_after:
            break
        if not isinstance(command, list) or not all(isinstance(part, str) for part in command):
            raise ValueError(f"command {index}: expected list[str]")
        started = time.time()
        row: dict[str, Any] = {
            "schema_version": "runtime_command_log_v0",
            "index": index,
            "started_at": utc_now(),
            "command": command,
        }
        try:
            if is_transformers_command(command):
                summary = run_transformers_command(command, model_cache)
                row.update({"returncode": 0, "kind": "transformers-cuda", "summary": summary})
            else:
                proc = subprocess.run(
                    python_subprocess_command(command),
                    text=True,
                    capture_output=True,
                    check=False,
                )
                row.update(
                    {
                        "returncode": proc.returncode,
                        "kind": "subprocess",
                        "stdout_tail": proc.stdout[-4000:],
                        "stderr_tail": proc.stderr[-4000:],
                    }
                )
                if proc.returncode != 0:
                    raise RuntimeError(f"command {index} failed with return code {proc.returncode}")
        except Exception as exc:
            row.update({"returncode": row.get("returncode", 1), "error": repr(exc)})
            command_log.append(row)
            write_jsonl(run_dir / "run-command-log.jsonl", command_log)
            runtime_report.update(
                {
                    "status": "failed",
                    "failed_command_index": index,
                    "failed_at": utc_now(),
                    "commands_completed": index - 1,
                    "error": repr(exc),
                }
            )
            write_json(run_dir / "runtime-report.json", runtime_report)
            return int(row["returncode"]) or 1
        finally:
            row["finished_at"] = utc_now()
            row["duration_seconds"] = round(time.time() - started, 3)
        command_log.append(row)
        write_jsonl(run_dir / "run-command-log.jsonl", command_log)
        runtime_report["commands_completed"] = index
        write_json(run_dir / "runtime-report.json", runtime_report)

    manifest = read_json(manifest_path)
    manifest["status"] = "completed_real_model_runtime"
    write_json(manifest_path, manifest)
    runtime_report.update({"status": "complete", "finished_at": utc_now()})
    write_json(run_dir / "runtime-report.json", runtime_report)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-limitation", required=True, type=Path)
    parser.add_argument("--stop-after", type=int)
    parser.add_argument("--start-at", default=1, type=int)
    args = parser.parse_args()
    return run_plan(args.runtime_limitation, args.stop_after, args.start_at)


if __name__ == "__main__":
    raise SystemExit(main())

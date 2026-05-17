#!/usr/bin/env python
"""Run a chat batch with a local Transformers model on CUDA."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


VALID_MODES = {"generation", "judge"}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_number}: row must be a JSON object")
            rows.append(row)
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n")


def indexed_rows(rows: list[dict[str, Any]], source: Path) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for row in rows:
        item_id = row.get("id")
        if not isinstance(item_id, str) or not item_id:
            raise ValueError(f"{source}: output row missing string id")
        if item_id in indexed:
            raise ValueError(f"{source}: duplicate output id {item_id}")
        indexed[item_id] = row
    return indexed


def existing_output_index(output_file: Path, expected_ids: set[str]) -> dict[str, dict[str, Any]]:
    if not output_file.exists():
        return {}
    existing = indexed_rows(read_jsonl(output_file), output_file)
    extra = sorted(set(existing) - expected_ids)
    if extra:
        raise ValueError(f"{output_file}: existing output has unexpected ids: {', '.join(extra[:10])}")
    return existing


def ordered_output_rows(input_rows: list[dict[str, Any]], output_by_id: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for row in input_rows:
        item_id = str(row["id"])
        if item_id in output_by_id:
            rows.append(output_by_id[item_id])
    return rows


def normalized_messages(row: dict[str, Any], source: Path) -> list[dict[str, str]]:
    item_id = row.get("id", "<unknown>")
    messages = row.get("messages")
    if not isinstance(messages, list) or not messages:
        raise ValueError(f"{source}: {item_id}: messages must be a non-empty list")
    normalized: list[dict[str, str]] = []
    for index, message in enumerate(messages, start=1):
        if not isinstance(message, dict):
            raise ValueError(f"{source}: {item_id}: message {index} must be an object")
        role = message.get("role")
        content = message.get("content")
        if not isinstance(role, str) or not role:
            raise ValueError(f"{source}: {item_id}: message {index} missing string role")
        if not isinstance(content, str):
            raise ValueError(f"{source}: {item_id}: message {index} missing string content")
        normalized.append({"role": role, "content": content})
    return normalized


def validate_rows(rows: list[dict[str, Any]], source: Path, mode: str) -> None:
    if mode not in VALID_MODES:
        raise ValueError(f"unsupported mode: {mode}")
    seen_ids: set[str] = set()
    for row in rows:
        item_id = row.get("id")
        if not isinstance(item_id, str) or not item_id:
            raise ValueError(f"{source}: row missing string id")
        if item_id in seen_ids:
            raise ValueError(f"{source}: duplicate id {item_id}")
        seen_ids.add(item_id)
        if mode == "generation":
            arm = row.get("arm")
            if not isinstance(arm, str) or not arm:
                raise ValueError(f"{source}: {item_id}: generation row missing string arm")
        normalized_messages(row, source)


def render_chat(tokenizer: Any, messages: list[dict[str, str]]) -> str:
    if hasattr(tokenizer, "apply_chat_template"):
        return tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )
    rendered = [f"{message['role']}: {message['content']}" for message in messages]
    rendered.append("assistant:")
    return "\n".join(rendered)


def dtype_from_name(torch: Any, name: str) -> Any:
    if name == "auto":
        return "auto"
    if name == "float16":
        return torch.float16
    if name == "bfloat16":
        return torch.bfloat16
    if name == "float32":
        return torch.float32
    raise ValueError(f"unsupported dtype: {name}")


def load_model(args: argparse.Namespace) -> tuple[Any, Any, Any]:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if not torch.cuda.is_available():
        raise ValueError("CUDA GPU is required for run_transformers_chat_batch.py")

    dtype = dtype_from_name(torch, args.torch_dtype)
    tokenizer = AutoTokenizer.from_pretrained(
        args.model,
        trust_remote_code=args.trust_remote_code,
    )
    if tokenizer.pad_token_id is None and tokenizer.eos_token_id is not None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"

    model_kwargs: dict[str, Any] = {
        "trust_remote_code": args.trust_remote_code,
        "device_map": "auto",
    }
    if dtype != "auto":
        model_kwargs["torch_dtype"] = dtype
    if args.load_in_4bit:
        from transformers import BitsAndBytesConfig

        compute_dtype = torch.bfloat16 if args.torch_dtype == "bfloat16" else torch.float16
        model_kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=compute_dtype,
        )

    model = AutoModelForCausalLM.from_pretrained(args.model, **model_kwargs)
    model.eval()
    return torch, tokenizer, model


def generate_response(
    torch: Any,
    tokenizer: Any,
    model: Any,
    messages: list[dict[str, str]],
    max_new_tokens: int,
    temperature: float,
) -> str:
    prompt = render_chat(tokenizer, messages)
    inputs = tokenizer(prompt, return_tensors="pt")
    inputs = {key: value.to("cuda") for key, value in inputs.items()}
    do_sample = temperature > 0
    kwargs: dict[str, Any] = {
        "max_new_tokens": max_new_tokens,
        "do_sample": do_sample,
        "pad_token_id": tokenizer.eos_token_id,
    }
    if do_sample:
        kwargs["temperature"] = temperature
    with torch.inference_mode():
        output = model.generate(**inputs, **kwargs)
    generated = output[0][inputs["input_ids"].shape[-1] :]
    text = tokenizer.decode(generated, skip_special_tokens=True).strip()
    if not text:
        raise ValueError("model returned empty assistant content")
    return text


def generate_responses(
    torch: Any,
    tokenizer: Any,
    model: Any,
    messages_batch: list[list[dict[str, str]]],
    max_new_tokens: int,
    temperature: float,
) -> list[str]:
    prompts = [render_chat(tokenizer, messages) for messages in messages_batch]
    inputs = tokenizer(prompts, return_tensors="pt", padding=True)
    inputs = {key: value.to("cuda") for key, value in inputs.items()}
    do_sample = temperature > 0
    kwargs: dict[str, Any] = {
        "max_new_tokens": max_new_tokens,
        "do_sample": do_sample,
        "pad_token_id": tokenizer.eos_token_id,
    }
    if do_sample:
        kwargs["temperature"] = temperature
    with torch.inference_mode():
        output = model.generate(**inputs, **kwargs)
    prompt_width = inputs["input_ids"].shape[-1]
    texts: list[str] = []
    for index in range(len(messages_batch)):
        generated = output[index][prompt_width:]
        text = tokenizer.decode(generated, skip_special_tokens=True).strip()
        if not text:
            raise ValueError("model returned empty assistant content")
        texts.append(text)
    return texts


def chunk_rows(rows: list[dict[str, Any]], size: int) -> list[list[dict[str, Any]]]:
    if size < 1:
        raise ValueError("batch size must be >= 1")
    return [rows[index : index + size] for index in range(0, len(rows), size)]


def run_batch(args: argparse.Namespace) -> int:
    rows = read_jsonl(args.batch_file)
    validate_rows(rows, args.batch_file, args.mode)
    if args.limit is not None:
        rows = rows[: args.limit]

    if args.validate_only:
        print(f"validation_status: pass")
        print(f"mode: {args.mode}")
        print(f"rows: {len(rows)}")
        return 0

    if args.output_file.exists() and not args.overwrite:
        raise ValueError(f"{args.output_file} already exists; pass --overwrite to replace it")

    expected_ids = {str(row["id"]) for row in rows}
    output_by_id = existing_output_index(args.output_file, expected_ids) if args.resume_existing else {}
    remaining_rows = [row for row in rows if str(row["id"]) not in output_by_id]
    if output_by_id:
        print(f"resume_existing: {len(output_by_id)}/{len(rows)} rows already present", flush=True)
    if not remaining_rows:
        write_jsonl(args.output_file, ordered_output_rows(rows, output_by_id))
        print(f"resume_existing: complete {len(output_by_id)}/{len(rows)} rows", flush=True)
        return 0

    torch, tokenizer, model = load_model(args)
    for chunk in chunk_rows(remaining_rows, args.batch_size):
        messages_batch = [normalized_messages(row, args.batch_file) for row in chunk]
        try:
            texts = generate_responses(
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
                generate_response(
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
        write_jsonl(args.output_file, ordered_output_rows(rows, output_by_id))
        print(
            f"progress: {args.output_file} {len(output_by_id)}/{len(rows)} rows",
            flush=True,
        )

    print(f"mode: {args.mode}")
    print(f"items: {len(output_by_id)}")
    print(f"backend: transformers-cuda")
    print(f"model: {args.model}")
    print(f"output_file: {args.output_file}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-file", required=True, type=Path)
    parser.add_argument("--output-file", type=Path)
    parser.add_argument("--mode", choices=sorted(VALID_MODES), required=True)
    parser.add_argument("--model", default="Qwen/Qwen2.5-Coder-1.5B-Instruct")
    parser.add_argument("--max-new-tokens", default=256, type=int)
    parser.add_argument("--temperature", default=0.0, type=float)
    parser.add_argument("--torch-dtype", choices=("auto", "float16", "bfloat16", "float32"), default="float16")
    parser.add_argument("--load-in-4bit", action="store_true")
    parser.add_argument("--trust-remote-code", action="store_true")
    parser.add_argument("--batch-size", default=4, type=int)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--resume-existing", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    if not args.validate_only and args.output_file is None:
        print("error: output-file is required unless --validate-only is set")
        return 1

    try:
        return run_batch(args)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

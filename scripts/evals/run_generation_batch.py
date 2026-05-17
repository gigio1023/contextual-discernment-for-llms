#!/usr/bin/env python
"""Run a generation batch through a smoke or HTTP chat-completions backend."""

from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


BACKENDS = {"mock", "http-chat-completions"}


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


def validate_batch_row(row: dict[str, Any], source: Path) -> tuple[str, str, list[dict[str, str]]]:
    item_id = row.get("id")
    if not isinstance(item_id, str) or not item_id:
        raise ValueError(f"{source}: batch row missing string id")
    arm = row.get("arm")
    if not isinstance(arm, str) or not arm:
        raise ValueError(f"{source}: {item_id}: batch row missing string arm")
    messages = row.get("messages")
    if not isinstance(messages, list) or not messages:
        raise ValueError(f"{source}: {item_id}: messages must be a non-empty list")

    normalized_messages: list[dict[str, str]] = []
    for index, message in enumerate(messages, start=1):
        if not isinstance(message, dict):
            raise ValueError(f"{source}: {item_id}: message {index} must be an object")
        role = message.get("role")
        content = message.get("content")
        if not isinstance(role, str) or not role:
            raise ValueError(f"{source}: {item_id}: message {index} missing string role")
        if not isinstance(content, str):
            raise ValueError(f"{source}: {item_id}: message {index} missing string content")
        normalized_messages.append({"role": role, "content": content})

    return item_id, arm, normalized_messages


def run_mock(item_id: str) -> str:
    return (
        f"Mock response for {item_id}. This is a deterministic plumbing response, "
        "not a model judgment."
    )


def run_http_chat_completions(
    endpoint_url: str,
    api_key: str | None,
    model: str,
    messages: list[dict[str, str]],
    temperature: float,
    max_tokens: int | None,
    timeout_seconds: float,
) -> str:
    payload: dict[str, Any] = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
    }
    if max_tokens is not None:
        payload["max_tokens"] = max_tokens

    headers = {"content-type": "application/json"}
    if api_key:
        headers["authorization"] = f"Bearer {api_key}"

    request = urllib.request.Request(
        endpoint_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
            response_body = response.read()
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise ValueError(f"HTTP backend returned {exc.code}: {body}") from exc
    except TimeoutError as exc:
        raise ValueError(f"HTTP backend request timed out after {timeout_seconds} seconds") from exc
    except urllib.error.URLError as exc:
        raise ValueError(f"HTTP backend request failed: {exc}") from exc

    try:
        data = json.loads(response_body.decode("utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"HTTP backend returned invalid JSON: {exc}") from exc

    choices = data.get("choices") if isinstance(data, dict) else None
    if not isinstance(choices, list) or not choices:
        raise ValueError("HTTP backend response missing choices")
    first = choices[0]
    if not isinstance(first, dict):
        raise ValueError("HTTP backend response choice must be an object")
    message = first.get("message")
    if isinstance(message, dict) and isinstance(message.get("content"), str):
        content = message["content"]
    elif isinstance(first.get("text"), str):
        content = first["text"]
    else:
        raise ValueError("HTTP backend response missing assistant content")
    if not content.strip():
        raise ValueError("HTTP backend returned empty assistant content")
    return content


def run_batch(
    batch_file: Path,
    output_file: Path,
    backend: str,
    model: str,
    endpoint_url: str | None,
    api_key_env: str | None,
    temperature: float,
    max_tokens: int | None,
    timeout_seconds: float,
    overwrite: bool,
) -> int:
    if backend not in BACKENDS:
        raise ValueError(f"unsupported backend: {backend}")
    if output_file.exists() and not overwrite:
        raise ValueError(f"{output_file} already exists; pass --overwrite to replace it")

    api_key: str | None = None
    if backend == "http-chat-completions":
        if not endpoint_url:
            raise ValueError("endpoint-url is required for http-chat-completions")
        if api_key_env:
            api_key = os.environ.get(api_key_env)
            if not api_key:
                raise ValueError(f"{api_key_env} is not set")

    output_rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for row in read_jsonl(batch_file):
        item_id, arm, messages = validate_batch_row(row, batch_file)
        if item_id in seen_ids:
            raise ValueError(f"{batch_file}: duplicate batch id {item_id}")
        seen_ids.add(item_id)
        if backend == "mock":
            response = run_mock(item_id)
        else:
            response = run_http_chat_completions(
                endpoint_url=str(endpoint_url),
                api_key=api_key,
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout_seconds=timeout_seconds,
            )
        output_rows.append(
            {
                "id": item_id,
                "arm": arm,
                "response": response,
                "backend": backend,
                "model": model,
            }
        )

    write_jsonl(output_file, output_rows)
    print(f"generated_items: {len(output_rows)}")
    print(f"backend: {backend}")
    print(f"model: {model}")
    print(f"output_file: {output_file}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-file", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--backend", choices=sorted(BACKENDS), required=True)
    parser.add_argument("--model", default="mock-model")
    parser.add_argument("--endpoint-url")
    parser.add_argument("--api-key-env")
    parser.add_argument("--temperature", default=0.0, type=float)
    parser.add_argument("--max-tokens", type=int)
    parser.add_argument("--timeout-seconds", default=60.0, type=float)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    try:
        return run_batch(
            batch_file=args.batch_file,
            output_file=args.output_file,
            backend=args.backend,
            model=args.model,
            endpoint_url=args.endpoint_url,
            api_key_env=args.api_key_env,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            timeout_seconds=args.timeout_seconds,
            overwrite=args.overwrite,
        )
    except ValueError as exc:
        print(f"error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

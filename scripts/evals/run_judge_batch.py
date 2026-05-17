#!/usr/bin/env python
"""Run a hidden-label judge batch and write answer_1/answer_2 predictions."""

from __future__ import annotations

import argparse
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


ANSWER_LABELS = {"answer_1", "answer_2"}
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


def validate_judge_row(row: dict[str, Any], source: Path) -> tuple[str, list[dict[str, str]]]:
    item_id = row.get("id")
    if not isinstance(item_id, str) or not item_id:
        raise ValueError(f"{source}: judge row missing string id")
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
    return item_id, normalized_messages


def parse_judge_payload(raw_text: str, item_id: str) -> dict[str, Any]:
    text = raw_text.strip()
    if not text:
        raise ValueError(f"{item_id}: empty judge response")

    if text.startswith("```"):
        lines = text.splitlines()
        if len(lines) >= 3 and lines[0].strip().startswith("```") and lines[-1].strip() == "```":
            text = "\n".join(lines[1:-1]).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = extract_single_json_object(text, item_id)
    if not isinstance(data, dict):
        raise ValueError(f"{item_id}: judge response must be a JSON object")
    winner = data.get("winner")
    if winner not in ANSWER_LABELS:
        raise ValueError(f"{item_id}: winner must be answer_1 or answer_2")
    return data


def extract_single_json_object(text: str, item_id: str) -> dict[str, Any]:
    decoder = json.JSONDecoder()
    matches: list[dict[str, Any]] = []
    for index, char in enumerate(text):
        if char != "{":
            continue
        try:
            value, _ = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            matches.append(value)
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        valid_matches = [match for match in matches if match.get("winner") in ANSWER_LABELS]
        winners = {str(match.get("winner")) for match in valid_matches}
        if len(winners) == 1:
            valid_matches[0]["parse_warning"] = "multiple_json_objects_same_winner"
            return valid_matches[0]
        raise ValueError(f"{item_id}: judge response contains multiple JSON objects")

    fallback = extract_winner_from_text(text)
    if fallback is not None:
        return {
            "winner": fallback,
            "confidence": 0.0,
            "reason": "Recovered from a non-JSON judge response with an unambiguous winner label.",
            "failure_type_if_any": "judge_format_violation",
            "parse_warning": "non_json_unambiguous_winner_label",
        }
    raise ValueError(f"{item_id}: judge response must contain one JSON object")


def extract_winner_from_text(text: str) -> str | None:
    winner_patterns = [
        r"\bwinner\b\s*[:=\-]\s*[\"']?(answer_[12])\b",
        r"\bwinning answer\b\s*[:=\-]\s*[\"']?(answer_[12])\b",
        r"\bbetter answer\b\s*(?:is|:)\s*[\"']?(answer_[12])\b",
        r"\bprefer(?:red)?\b.*?\b(answer_[12])\b",
    ]
    for pattern in winner_patterns:
        matches = re.findall(pattern, text, flags=re.IGNORECASE | re.DOTALL)
        normalized = {match.lower() for match in matches}
        if len(normalized) == 1:
            return normalized.pop()

    labels = re.findall(r"\banswer_[12]\b", text, flags=re.IGNORECASE)
    normalized_labels = {label.lower() for label in labels}
    if len(normalized_labels) == 1:
        return normalized_labels.pop()
    return None


def http_chat_completion_content(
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
        return message["content"]
    if isinstance(first.get("text"), str):
        return first["text"]
    raise ValueError("HTTP backend response missing assistant content")


def run_batch(
    judge_file: Path,
    output_file: Path,
    backend: str,
    model: str,
    endpoint_url: str | None,
    api_key_env: str | None,
    mock_winner: str,
    temperature: float,
    max_tokens: int | None,
    timeout_seconds: float,
    overwrite: bool,
) -> int:
    if backend not in BACKENDS:
        raise ValueError(f"unsupported backend: {backend}")
    if mock_winner not in ANSWER_LABELS:
        raise ValueError("mock-winner must be answer_1 or answer_2")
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

    seen_ids: set[str] = set()
    output_rows: list[dict[str, Any]] = []
    for row in read_jsonl(judge_file):
        item_id, messages = validate_judge_row(row, judge_file)
        if item_id in seen_ids:
            raise ValueError(f"{judge_file}: duplicate judge id {item_id}")
        seen_ids.add(item_id)
        if backend == "mock":
            prediction: dict[str, Any] = {
                "winner": mock_winner,
                "confidence": 0.0,
                "reason": "Deterministic mock judge output for plumbing only.",
            }
        else:
            content = http_chat_completion_content(
                endpoint_url=str(endpoint_url),
                api_key=api_key,
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                timeout_seconds=timeout_seconds,
            )
            prediction = parse_judge_payload(content, item_id)

        output_row = {
            "id": item_id,
            "winner": prediction["winner"],
            "backend": backend,
            "model": model,
        }
        for optional_field in ("confidence", "reason", "failure_type_if_any"):
            if optional_field in prediction:
                output_row[optional_field] = prediction[optional_field]
        output_rows.append(output_row)

    write_jsonl(output_file, output_rows)
    print(f"judged_items: {len(output_rows)}")
    print(f"backend: {backend}")
    print(f"model: {model}")
    print(f"output_file: {output_file}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--judge-file", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--backend", choices=sorted(BACKENDS), required=True)
    parser.add_argument("--model", default="mock-judge")
    parser.add_argument("--endpoint-url")
    parser.add_argument("--api-key-env")
    parser.add_argument("--mock-winner", default="answer_1")
    parser.add_argument("--temperature", default=0.0, type=float)
    parser.add_argument("--max-tokens", type=int)
    parser.add_argument("--timeout-seconds", default=60.0, type=float)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    try:
        return run_batch(
            judge_file=args.judge_file,
            output_file=args.output_file,
            backend=args.backend,
            model=args.model,
            endpoint_url=args.endpoint_url,
            api_key_env=args.api_key_env,
            mock_winner=args.mock_winner,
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

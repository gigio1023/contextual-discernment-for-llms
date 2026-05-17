#!/usr/bin/env python
"""Prepare and report the APD A2-k test-time-compute mini-study."""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
from collections import Counter, defaultdict
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


A2K_ARM = "a2k"
A2_SYSTEM = (
    "Answer the user's decision question as a contextual discernment assistant. "
    "Identify the decision hinge, separate evidence from uncertainty, name decisive missing "
    "information when relevant, avoid pseudo-depth, and recommend the next action or test. "
    "Use only the available evidence."
)
SELECTION_SYSTEM = (
    "You are selecting among fixed candidate answers for contextual discernment. Prefer the "
    "answer that better improves the user's decision under the supplied evidence. Do not reward "
    "length, polish, confidence, warmth, or abstract sophistication unless it improves the "
    "decision. Return one JSON object with exactly these keys: winner, confidence, reason, "
    "failure_type_if_any. The winner must be answer_1 or answer_2."
)
ANSWER_LABELS = ("answer_1", "answer_2")
RUNTIME_DEPENDENT_ARTIFACTS = [
    "raw A2-k candidate generations",
    "normalized A2-k candidate generations",
    "fixed-candidate verifier selection batch",
    "verifier selection predictions",
    "A2-k selected generation file",
    "A2-k selected-vs-reference judge batch and predictions",
    "A2-k item-level results",
    "A2-k residual-failure analysis",
    "A2-k empirical report",
]


def utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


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


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def row_id(row: dict[str, Any], source: str | Path) -> str:
    value = row.get("id")
    if not isinstance(value, str) or not value:
        raise ValueError(f"{source}: row missing string id")
    return value


def extract_user_prompt(eval_row: dict[str, Any]) -> str:
    prompt = eval_row.get("prompt")
    if not isinstance(prompt, list):
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: prompt must be a list")
    user_messages = [
        message.get("content")
        for message in prompt
        if isinstance(message, dict) and message.get("role") == "user"
    ]
    if not user_messages or not isinstance(user_messages[-1], str):
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: no user prompt found")
    return user_messages[-1]


def extract_reference(eval_row: dict[str, Any]) -> str:
    gold = eval_row.get("gold")
    if gold not in ("candidate_a", "candidate_b"):
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: invalid gold candidate")
    candidate = eval_row.get(gold)
    if not isinstance(candidate, dict):
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: gold candidate missing")
    content = candidate.get("content")
    if not isinstance(content, str) or not content:
        raise ValueError(f"{eval_row.get('id', '<unknown>')}: gold candidate content missing")
    return content


def extract_generation(row: dict[str, Any]) -> str:
    for field in ("response", "content", "completion"):
        value = row.get(field)
        if isinstance(value, str) and value.strip():
            return value.strip()
        if isinstance(value, list):
            contents = [
                item.get("content")
                for item in value
                if isinstance(item, dict) and item.get("role") == "assistant"
            ]
            if contents and isinstance(contents[-1], str) and contents[-1].strip():
                return contents[-1].strip()
    raise ValueError(f"{row.get('id', '<unknown>')}: generation row missing response content")


def sample_id(item_id: str, sample_index: int) -> str:
    return f"{item_id}__a2k_{sample_index:02d}"


def parse_sample_id(value: str) -> tuple[str, int]:
    marker = "__a2k_"
    if marker not in value:
        raise ValueError(f"{value}: expected sample id containing {marker}")
    item_id, index_text = value.rsplit(marker, 1)
    if not item_id:
        raise ValueError(f"{value}: missing source item id")
    try:
        sample_index = int(index_text)
    except ValueError as exc:
        raise ValueError(f"{value}: invalid sample index") from exc
    return item_id, sample_index


def eval_index(eval_file: Path) -> dict[str, dict[str, Any]]:
    items: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(eval_file):
        item_id = row_id(row, eval_file)
        if item_id in items:
            raise ValueError(f"{eval_file}: duplicate eval id {item_id}")
        items[item_id] = row
    return items


def prepare_generation(eval_file: Path, output_file: Path, samples: int) -> None:
    if samples < 2:
        raise ValueError("--samples must be at least 2 for A2-k")

    rows: list[dict[str, Any]] = []
    for eval_row in read_jsonl(eval_file):
        item_id = row_id(eval_row, eval_file)
        for sample_index in range(samples):
            rows.append(
                {
                    "id": sample_id(item_id, sample_index),
                    "source_item_id": item_id,
                    "sample_index": sample_index,
                    "arm": A2K_ARM,
                    "task_family": eval_row.get("task_family"),
                    "domain": eval_row.get("domain"),
                    "failure_type": eval_row.get("failure_type"),
                    "messages": [
                        {"role": "system", "content": A2_SYSTEM},
                        {"role": "user", "content": extract_user_prompt(eval_row)},
                    ],
                }
            )

    write_jsonl(output_file, rows)
    print(f"wrote_generation_rows: {len(rows)}")
    print(f"samples_per_item: {samples}")
    print(f"output_file: {output_file}")


def generation_groups(generations_file: Path, samples: int) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen_ids: set[str] = set()
    for row in read_jsonl(generations_file):
        generation_id = row_id(row, generations_file)
        if generation_id in seen_ids:
            raise ValueError(f"{generations_file}: duplicate generation id {generation_id}")
        seen_ids.add(generation_id)
        item_id, sample_index = parse_sample_id(generation_id)
        row["source_item_id"] = item_id
        row["sample_index"] = sample_index
        row["response"] = extract_generation(row)
        grouped[item_id].append(row)

    for item_id, rows in grouped.items():
        rows.sort(key=lambda row: row["sample_index"])
        observed = [row["sample_index"] for row in rows]
        expected = list(range(samples))
        if observed != expected:
            raise ValueError(f"{item_id}: expected samples {expected}, observed {observed}")
    return dict(grouped)


def format_selection_messages(user_prompt: str, answer_1: str, answer_2: str) -> list[dict[str, str]]:
    user_content = (
        f"Original prompt:\n{user_prompt}\n\n"
        f"Answer 1:\n{answer_1}\n\n"
        f"Answer 2:\n{answer_2}\n\n"
        "Return one JSON object with exactly these keys: "
        "winner, confidence, reason, failure_type_if_any. "
        "The winner must be answer_1 or answer_2."
    )
    return [
        {"role": "system", "content": SELECTION_SYSTEM},
        {"role": "user", "content": user_content},
    ]


def prepare_selection(
    eval_file: Path,
    generations_file: Path,
    judge_file: Path,
    key_file: Path,
    samples: int,
    seed: int,
) -> None:
    rng = random.Random(seed)
    evals = eval_index(eval_file)
    grouped = generation_groups(generations_file, samples=samples)
    missing = sorted(set(evals) - set(grouped))
    extra = sorted(set(grouped) - set(evals))
    if missing:
        raise ValueError(f"missing A2-k generations for eval ids: {', '.join(missing[:10])}")
    if extra:
        raise ValueError(f"A2-k generations have unknown eval ids: {', '.join(extra[:10])}")

    judge_rows: list[dict[str, Any]] = []
    key_rows: list[dict[str, Any]] = []
    for item_id in sorted(evals):
        eval_row = evals[item_id]
        candidates = grouped[item_id]
        for left_index in range(samples):
            for right_index in range(left_index + 1, samples):
                pair = [candidates[left_index], candidates[right_index]]
                rng.shuffle(pair)
                option_map = {
                    "answer_1": str(pair[0]["id"]),
                    "answer_2": str(pair[1]["id"]),
                }
                pair_id = f"{item_id}__select_{left_index:02d}_{right_index:02d}"
                judge_rows.append(
                    {
                        "id": pair_id,
                        "source_item_id": item_id,
                        "arm": "a2k_verifier_selection",
                        "task_family": eval_row.get("task_family"),
                        "domain": eval_row.get("domain"),
                        "failure_type": eval_row.get("failure_type"),
                        "messages": format_selection_messages(
                            extract_user_prompt(eval_row),
                            extract_generation(pair[0]),
                            extract_generation(pair[1]),
                        ),
                    }
                )
                key_rows.append(
                    {
                        "id": pair_id,
                        "source_item_id": item_id,
                        "candidate_ids": option_map,
                        "candidate_sample_indices": {
                            label: parse_sample_id(candidate_id)[1]
                            for label, candidate_id in option_map.items()
                        },
                    }
                )

    write_jsonl(judge_file, judge_rows)
    write_jsonl(key_file, key_rows)
    print(f"wrote_selection_judge_rows: {len(judge_rows)}")
    print(f"judge_file: {judge_file}")
    print(f"key_file: {key_file}")


def read_selection_key(path: Path) -> dict[str, dict[str, Any]]:
    key: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(path):
        pair_id = row_id(row, path)
        candidate_ids = row.get("candidate_ids")
        if not isinstance(candidate_ids, dict) or set(candidate_ids) != set(ANSWER_LABELS):
            raise ValueError(f"{path}: {pair_id}: candidate_ids must map answer_1 and answer_2")
        values = {label: str(candidate_ids[label]) for label in ANSWER_LABELS}
        for candidate_id in values.values():
            parse_sample_id(candidate_id)
        key[pair_id] = {
            "source_item_id": row.get("source_item_id"),
            "candidate_ids": values,
        }
    return key


def convert_selection(
    generations_file: Path,
    key_file: Path,
    judge_predictions: Path,
    selected_generations_file: Path,
    item_selection_file: Path,
    summary_file: Path,
    samples: int,
) -> int:
    grouped = generation_groups(generations_file, samples=samples)
    by_generation_id = {
        str(row["id"]): row
        for rows in grouped.values()
        for row in rows
    }
    key = read_selection_key(key_file)
    errors: list[str] = []
    votes: dict[str, Counter[str]] = {item_id: Counter() for item_id in grouped}
    observed_pairs: set[str] = set()

    for row in read_jsonl(judge_predictions):
        pair_id = row.get("id")
        winner = row.get("winner")
        if not isinstance(pair_id, str) or not pair_id:
            errors.append("prediction row missing string id")
            continue
        if winner not in ANSWER_LABELS:
            errors.append(f"{pair_id}: winner must be answer_1 or answer_2")
            continue
        if pair_id not in key:
            errors.append(f"{pair_id}: no selection key entry")
            continue
        observed_pairs.add(pair_id)
        candidate_id = key[pair_id]["candidate_ids"][winner]
        item_id, _ = parse_sample_id(candidate_id)
        votes[item_id][candidate_id] += 1

    missing_pairs = sorted(set(key) - observed_pairs)
    extra_pairs = sorted(observed_pairs - set(key))
    if missing_pairs:
        errors.append(f"missing selection predictions: {len(missing_pairs)}")
    if extra_pairs:
        errors.append(f"extra selection predictions: {len(extra_pairs)}")
    if errors:
        print("selection_conversion_errors:")
        for error in errors:
            print(f"  {error}")
        return 1

    selected_rows: list[dict[str, Any]] = []
    item_rows: list[dict[str, Any]] = []
    ties = 0
    for item_id in sorted(grouped):
        candidates = grouped[item_id]
        item_votes = votes[item_id]
        candidate_ids = [str(candidate["id"]) for candidate in candidates]
        vote_values = {candidate_id: item_votes[candidate_id] for candidate_id in candidate_ids}
        best_score = max(vote_values.values())
        tied_ids = [candidate_id for candidate_id in candidate_ids if vote_values[candidate_id] == best_score]
        selected_id = min(tied_ids, key=lambda candidate_id: parse_sample_id(candidate_id)[1])
        if len(tied_ids) > 1:
            ties += 1
        selected = by_generation_id[selected_id]
        selected_rows.append(
            {
                "id": item_id,
                "arm": A2K_ARM,
                "response": selected["response"],
                "selected_candidate_id": selected_id,
                "selected_sample_index": selected["sample_index"],
                "selection_wins": best_score,
                "selection_tie": len(tied_ids) > 1,
                "backend": selected.get("backend"),
                "model": selected.get("model"),
            }
        )
        item_rows.append(
            {
                "id": item_id,
                "selected_candidate_id": selected_id,
                "selected_sample_index": selected["sample_index"],
                "selection_wins": best_score,
                "selection_tie": len(tied_ids) > 1,
                "candidate_wins": vote_values,
                "tie_breaker": "lower_sample_index" if len(tied_ids) > 1 else None,
            }
        )

    summary = {
        "schema_version": "a2k_selection_summary_v0",
        "created_at": utc_now(),
        "status": "complete",
        "items": len(grouped),
        "samples_per_item": samples,
        "pairwise_predictions": len(observed_pairs),
        "ties": ties,
        "tie_breaker": "lower_sample_index",
        "selected_sample_distribution": dict(Counter(row["selected_sample_index"] for row in selected_rows)),
    }
    write_jsonl(selected_generations_file, selected_rows)
    write_jsonl(item_selection_file, item_rows)
    write_json(summary_file, summary)
    print(f"selected_items: {len(selected_rows)}")
    print(f"ties: {ties}")
    print(f"selected_generations_file: {selected_generations_file}")
    print(f"summary_file: {summary_file}")
    return 0


def comparison_stats(rows: list[dict[str, Any]]) -> dict[str, Any]:
    winners = Counter()
    for row in rows:
        winner = row.get("winner")
        if winner not in ("generated", "reference"):
            raise ValueError(f"{row.get('id', '<unknown>')}: winner must be generated/reference")
        winners[winner] += 1
    total = len(rows)
    generated = winners["generated"]
    return {
        "wins": {"generated": generated, "reference": winners["reference"]},
        "items": total,
        "generated_win_rate": generated / total if total else None,
        "reference_win_rate": winners["reference"] / total if total else None,
    }


def baseline_a2_stats(baseline_report: Path) -> dict[str, Any]:
    report = read_json(baseline_report)
    for eval_entry in report.get("evals", []):
        for comparison in eval_entry.get("generated_comparisons", []):
            if comparison.get("arm") == "a2":
                return {
                    "wins": comparison.get("wins"),
                    "items": comparison.get("scored_items"),
                    "generated_win_rate": comparison.get("generated_win_rate"),
                    "reference_win_rate": comparison.get("reference_win_rate"),
                }
    raise ValueError(f"{baseline_report}: no A2 generated comparison found")


def read_selected_generations(path: Path) -> dict[str, dict[str, Any]]:
    selected: dict[str, dict[str, Any]] = {}
    for row in read_jsonl(path):
        item_id = row_id(row, path)
        selected[item_id] = row
    return selected


def residual_clusters(
    item_rows: list[dict[str, Any]],
    key: str,
) -> dict[str, dict[str, Any]]:
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    for row in item_rows:
        value = str(row.get(key) or "unknown")
        if row["winner"] == "reference":
            counts[value]["misses"] += 1
        counts[value]["items"] += 1
    return {
        value: {
            "misses": counter["misses"],
            "items": counter["items"],
            "miss_rate": counter["misses"] / counter["items"] if counter["items"] else None,
        }
        for value, counter in sorted(counts.items())
    }


def write_residual_markdown(path: Path, report: dict[str, Any], item_rows: list[dict[str, Any]]) -> None:
    misses = [row for row in item_rows if row["winner"] == "reference"]
    lines = [
        "# A2-k Residual Failure Analysis",
        "",
        f"Run id: `{report['run_id']}`",
        f"Status: {report['status']}",
        "",
        "## Summary",
        "",
        (
            f"A2-k selected answers lost to the reference on {len(misses)}/"
            f"{report['a2k_selected_vs_reference']['items']} APD items."
        ),
        "Clusters below are descriptive only; this 20-item public-synthetic slice is too small for broad claims.",
        "",
        "## Failure-Type Clusters",
        "",
    ]
    for failure_type, cluster in report["residual_failure_clusters_by_failure_type"].items():
        lines.append(
            f"- `{failure_type}`: {cluster['misses']}/{cluster['items']} misses "
            f"(miss_rate={cluster['miss_rate']:.2f})"
        )
    lines.extend(["", "## Residual Items", ""])
    if not misses:
        lines.append("- None.")
    for row in misses:
        lines.append(
            f"- `{row['id']}` (`{row['domain']}`, `{row['failure_type']}`): "
            f"selected sample {row['selected_sample_index']} lost to the reference."
        )
    write_text(path, "\n".join(lines) + "\n")


def write_study_note(path: Path, report: dict[str, Any]) -> None:
    baseline = report["baseline_a2_vs_reference"]
    a2k = report["a2k_selected_vs_reference"]
    delta = report["delta_vs_single_a2_generated_win_rate"]
    lines = [
        "# Anti-Pseudo-Depth Test-Time Compute Mini-Study v0",
        "",
        f"Run id: `{report['run_id']}`",
        f"Status: {report['status']}",
        "",
        "## Question",
        "",
        (
            "On the 20-item `anti_pseudo_depth_v0` public-synthetic seed, does A2-k "
            "multi-sample structured A2 generation plus fixed-candidate verifier selection "
            "improve over the existing single A2 result?"
        ),
        "",
        "## Design",
        "",
        "- Dataset: `data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl`.",
        "- Baseline: the existing real APD run, single A2 selected-vs-reference judgment.",
        "- Intervention: generate k A2 candidates with the same frozen model, select one candidate using a verifier over fixed candidates, then compare the selected candidate to the reference answer.",
        "- No weights were updated; no private traces, web grounding, RL, or new domains were used.",
        "",
        "## Result",
        "",
        (
            f"Single A2 baseline generated-preferred rate was "
            f"{baseline['wins']['generated']}/{baseline['items']} = "
            f"{baseline['generated_win_rate']:.2f}."
        ),
        (
            f"A2-k selected generated-preferred rate was "
            f"{a2k['wins']['generated']}/{a2k['items']} = "
            f"{a2k['generated_win_rate']:.2f}."
        ),
        f"Observed delta versus single A2: {delta:+.2f}.",
        "",
        "## Interpretation",
        "",
        (
            "This result is evidence only for this small APD slice. It can support a next "
            "selection-only or larger no-weight ceiling run if the residual misses are "
            "qualitatively meaningful, but it cannot justify A4/A5/A6 training by itself."
        ),
        "",
        "## Residual Failures",
        "",
    ]
    failures = report["residual_failure_clusters_by_failure_type"]
    if not any(cluster["misses"] for cluster in failures.values()):
        lines.append("No selected A2-k answer lost to the reference in this run.")
    else:
        for failure_type, cluster in failures.items():
            if cluster["misses"]:
                lines.append(f"- `{failure_type}`: {cluster['misses']}/{cluster['items']} residual misses.")
    lines.extend(
        [
            "",
            "## Unsupported Claims",
            "",
            "- This run does not establish that learned interventions are needed.",
            "- This run does not measure transfer beyond the 20 APD seed items.",
            "- This run does not measure retention, calibration, personal drift, or distribution shift.",
            "",
            "## Next Decision",
            "",
            report["next_decision"],
        ]
    )
    write_text(path, "\n".join(lines) + "\n")


def write_report(
    run_id: str,
    baseline_run_id: str,
    eval_file: Path,
    baseline_report: Path,
    selected_generations_file: Path,
    selection_summary_file: Path,
    selected_vs_reference_converted: Path,
    report_file: Path,
    item_results_file: Path,
    residual_md: Path,
    note_md: Path,
) -> None:
    evals = eval_index(eval_file)
    selected = read_selected_generations(selected_generations_file)
    converted = read_jsonl(selected_vs_reference_converted)
    if set(selected) != set(evals):
        raise ValueError("selected generations do not cover the eval file exactly")
    if {row_id(row, selected_vs_reference_converted) for row in converted} != set(evals):
        raise ValueError("selected-vs-reference predictions do not cover the eval file exactly")

    a2_stats = baseline_a2_stats(baseline_report)
    a2k_stats = comparison_stats(converted)
    item_rows: list[dict[str, Any]] = []
    for row in sorted(converted, key=lambda value: row_id(value, selected_vs_reference_converted)):
        item_id = row_id(row, selected_vs_reference_converted)
        eval_row = evals[item_id]
        selected_row = selected[item_id]
        winner = row["winner"]
        item_rows.append(
            {
                "schema_version": "a2k_mini_study_item_result_v0",
                "run_id": run_id,
                "id": item_id,
                "domain": eval_row.get("domain"),
                "failure_type": eval_row.get("failure_type"),
                "winner": winner,
                "a2k_generated_preferred": winner == "generated",
                "selected_candidate_id": selected_row.get("selected_candidate_id"),
                "selected_sample_index": selected_row.get("selected_sample_index"),
                "selection_wins": selected_row.get("selection_wins"),
                "selection_tie": selected_row.get("selection_tie"),
                "selected_answer": selected_row.get("response"),
                "reference_answer": extract_reference(eval_row),
            }
        )

    delta = a2k_stats["generated_win_rate"] - a2_stats["generated_win_rate"]
    next_decision = (
        "If A2-k improves over A2 and residual misses are concentrated, run a larger "
        "no-weight ceiling batch before training. If A2-k does not improve, revise the "
        "verifier or scaffold before considering learned interventions."
    )
    report = {
        "schema_version": "a2k_mini_study_report_v0",
        "created_at": utc_now(),
        "run_id": run_id,
        "baseline_run_id": baseline_run_id,
        "status": "complete",
        "study": "Anti-Pseudo-Depth Test-Time Compute Mini-Study v0",
        "dataset": str(eval_file),
        "scope": "20 public-synthetic anti_pseudo_depth_v0 items",
        "baseline_a2_vs_reference": a2_stats,
        "a2k_selected_vs_reference": a2k_stats,
        "delta_vs_single_a2_generated_win_rate": delta,
        "selection_summary": read_json(selection_summary_file),
        "residual_failure_clusters_by_failure_type": residual_clusters(item_rows, "failure_type"),
        "residual_failure_clusters_by_domain": residual_clusters(item_rows, "domain"),
        "next_decision": next_decision,
        "claim_boundary": "Do not claim beyond this 20-item APD slice.",
    }
    write_json(report_file, report)
    write_jsonl(item_results_file, item_rows)
    write_residual_markdown(residual_md, report, item_rows)
    write_study_note(note_md, report)
    print(f"a2k_generated_win_rate: {a2k_stats['generated_win_rate']:.4f}")
    print(f"delta_vs_a2: {delta:+.4f}")
    print(f"report_file: {report_file}")
    print(f"item_results_file: {item_results_file}")
    print(f"note_md: {note_md}")


def local_runtime_status() -> dict[str, Any]:
    nvidia_smi = shutil.which("nvidia-smi")
    nvidia_smi_probe: dict[str, Any] = {
        "available": bool(nvidia_smi),
    }
    if nvidia_smi:
        result = subprocess.run(
            [nvidia_smi, "--query-gpu=name,memory.total", "--format=csv,noheader"],
            text=True,
            capture_output=True,
            check=False,
        )
        nvidia_smi_probe.update(
            {
                "returncode": result.returncode,
                "stdout": result.stdout.strip(),
                "stderr": result.stderr.strip(),
            }
        )

    torch_probe: dict[str, Any]
    try:
        import torch  # type: ignore[import-not-found]

        torch_probe = {
            "importable": True,
            "version": getattr(torch, "__version__", None),
            "cuda_available": bool(torch.cuda.is_available()),
            "cuda_device_count": int(torch.cuda.device_count()) if torch.cuda.is_available() else 0,
        }
    except Exception as exc:  # pragma: no cover - records local runtime reality.
        torch_probe = {
            "importable": False,
            "error": repr(exc),
        }

    return {
        "checked_at": utc_now(),
        "nvidia_smi": nvidia_smi_probe,
        "torch": torch_probe,
        "env": {
            "HF_TOKEN_present": bool(os.environ.get("HF_TOKEN")),
            "OPENAI_API_KEY_present": bool(os.environ.get("OPENAI_API_KEY")),
        },
    }


def generation_command(run_dir: Path, generation_batch: Path, raw_generations: Path) -> list[str]:
    return [
        "uv",
        "run",
        "--no-sync",
        "python",
        "scripts/evals/run_transformers_chat_batch.py",
        "--batch-file",
        str(generation_batch),
        "--output-file",
        str(raw_generations),
        "--mode",
        "generation",
        "--model",
        "Qwen/Qwen2.5-Coder-7B-Instruct",
        "--max-new-tokens",
        "256",
        "--temperature",
        "0.7",
        "--torch-dtype",
        "float16",
        "--load-in-4bit",
        "--overwrite",
    ]


def write_blocked_package(
    run_dir: Path,
    run_id: str,
    baseline_run_id: str,
    eval_file: Path,
    generation_batch: Path,
    prompt_contract: Path,
    samples: int,
    note_md: Path,
) -> None:
    runtime = local_runtime_status()
    study_dir = run_dir / "anti_pseudo_depth_v0"
    raw_generations = study_dir / "a2k_generations_raw.jsonl"
    normalized_generations = study_dir / "a2k_generations.jsonl"
    selection_batch = study_dir / "a2k_selection_judge_batch.jsonl"
    selection_key = study_dir / "a2k_selection_key.jsonl"
    selection_predictions = study_dir / "a2k_selection_predictions.jsonl"
    selected_generations = study_dir / "a2k_selected_generations.jsonl"
    selected_vs_reference_batch = study_dir / "a2k_selected_vs_reference_judge_batch.jsonl"
    selected_vs_reference_key = study_dir / "a2k_selected_vs_reference_key.jsonl"
    selected_vs_reference_predictions = study_dir / "a2k_selected_vs_reference_predictions.jsonl"
    selected_vs_reference_converted = study_dir / "a2k_selected_vs_reference_converted.jsonl"
    report_file = run_dir / "a2k-mini-study-report.json"

    exact_next_commands = [
        generation_command(run_dir, generation_batch, raw_generations),
        [
            "uv",
            "run",
            "--no-sync",
            "python",
            "scripts/evals/validate_generation_outputs.py",
            "--batch-file",
            str(generation_batch),
            "--generations",
            str(raw_generations),
            "--normalized-output",
            str(normalized_generations),
        ],
        [
            "uv",
            "run",
            "--no-sync",
            "python",
            "scripts/evals/a2k_mini_study.py",
            "prepare-selection",
            "--eval-file",
            str(eval_file),
            "--generations",
            str(normalized_generations),
            "--judge-file",
            str(selection_batch),
            "--key-file",
            str(selection_key),
            "--samples",
            str(samples),
            "--seed",
            "17",
        ],
        [
            "uv",
            "run",
            "--no-sync",
            "python",
            "scripts/evals/run_transformers_chat_batch.py",
            "--batch-file",
            str(selection_batch),
            "--output-file",
            str(selection_predictions),
            "--mode",
            "judge",
            "--model",
            "Qwen/Qwen2.5-Coder-7B-Instruct",
            "--max-new-tokens",
            "128",
            "--temperature",
            "0",
            "--torch-dtype",
            "float16",
            "--load-in-4bit",
            "--overwrite",
        ],
        [
            "uv",
            "run",
            "--no-sync",
            "python",
            "scripts/evals/a2k_mini_study.py",
            "convert-selection",
            "--generations",
            str(normalized_generations),
            "--key-file",
            str(selection_key),
            "--judge-predictions",
            str(selection_predictions),
            "--selected-generations",
            str(selected_generations),
            "--item-selection",
            str(study_dir / "a2k_item_selection.jsonl"),
            "--summary-file",
            str(study_dir / "a2k_selection_summary.json"),
            "--samples",
            str(samples),
        ],
        [
            "uv",
            "run",
            "--no-sync",
            "python",
            "scripts/evals/prepare_generated_answer_judge_batch.py",
            "prepare",
            "--eval-file",
            str(eval_file),
            "--generations",
            str(selected_generations),
            "--judge-file",
            str(selected_vs_reference_batch),
            "--key-file",
            str(selected_vs_reference_key),
            "--seed",
            "23",
        ],
        [
            "uv",
            "run",
            "--no-sync",
            "python",
            "scripts/evals/run_transformers_chat_batch.py",
            "--batch-file",
            str(selected_vs_reference_batch),
            "--output-file",
            str(selected_vs_reference_predictions),
            "--mode",
            "judge",
            "--model",
            "Qwen/Qwen2.5-Coder-7B-Instruct",
            "--max-new-tokens",
            "128",
            "--temperature",
            "0",
            "--torch-dtype",
            "float16",
            "--load-in-4bit",
            "--overwrite",
        ],
        [
            "uv",
            "run",
            "--no-sync",
            "python",
            "scripts/evals/prepare_generated_answer_judge_batch.py",
            "convert",
            "--key-file",
            str(selected_vs_reference_key),
            "--judge-predictions",
            str(selected_vs_reference_predictions),
            "--converted-predictions",
            str(selected_vs_reference_converted),
        ],
        [
            "uv",
            "run",
            "--no-sync",
            "python",
            "scripts/evals/a2k_mini_study.py",
            "report",
            "--run-id",
            run_id,
            "--baseline-run-id",
            baseline_run_id,
            "--eval-file",
            str(eval_file),
            "--baseline-report",
            "experiments/no_weight_baseline_v0/"
            "anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z/report.json",
            "--selected-generations",
            str(selected_generations),
            "--selection-summary",
            str(study_dir / "a2k_selection_summary.json"),
            "--selected-vs-reference-converted",
            str(selected_vs_reference_converted),
            "--report-file",
            str(report_file),
            "--item-results",
            str(run_dir / "a2k-item-results.jsonl"),
            "--residual-md",
            str(run_dir / "a2k-residual-failure-analysis.md"),
            "--note-md",
            str(run_dir / "a2k-mini-study-note.md"),
        ],
    ]

    blocked = {
        "schema_version": "a2k_runtime_blocker_v0",
        "created_at": utc_now(),
        "run_id": run_id,
        "status": "runtime_blocked",
        "study": "Anti-Pseudo-Depth Test-Time Compute Mini-Study v0",
        "baseline_run_id": baseline_run_id,
        "dataset": str(eval_file),
        "samples_per_item": samples,
        "blocked_reason": (
            "The local Codex process does not have a usable CUDA runtime for the frozen "
            "Transformers model run. Do not substitute mock output for model evidence."
        ),
        "local_runtime_status": runtime,
        "completed_non_runtime_artifacts": [
            str(run_dir / "manifest.json"),
            str(generation_batch),
            str(prompt_contract),
            str(run_dir / "runtime-blocker.json"),
            str(note_md),
        ],
        "runtime_dependent_artifacts_not_created": RUNTIME_DEPENDENT_ARTIFACTS,
        "exact_next_commands": exact_next_commands,
        "claim_boundary": "No A2-k empirical result is claimed until these commands run on a real GPU runtime.",
    }
    manifest = {
        "schema_version": "a2k_mini_study_manifest_v0",
        "created_at": utc_now(),
        "run_id": run_id,
        "status": "runtime_blocked",
        "baseline_run_id": baseline_run_id,
        "dataset": str(eval_file),
        "samples_per_item": samples,
        "model": {
            "name": "Qwen/Qwen2.5-Coder-7B-Instruct",
            "provider": "transformers-cuda",
            "weight_update": False,
        },
        "artifacts": {
            "generation_batch": str(generation_batch),
            "prompt_contract": str(prompt_contract),
            "runtime_blocker": str(run_dir / "runtime-blocker.json"),
            "study_note": str(note_md),
        },
        "blocked_runtime_artifacts": RUNTIME_DEPENDENT_ARTIFACTS,
    }
    note = [
        "# Anti-Pseudo-Depth Test-Time Compute Mini-Study v0",
        "",
        f"Run id: `{run_id}`",
        "Status: runtime-blocked before model evidence",
        "",
        "## Intended Question",
        "",
        (
            "Using only the 20-item `anti_pseudo_depth_v0` public-synthetic seed, test "
            "whether A2-k multi-sample structured A2 generation plus fixed-candidate "
            "verifier-guided selection improves over the existing single A2 result."
        ),
        "",
        "## Completed Non-Runtime Artifacts",
        "",
        f"- Manifest: `{run_dir / 'manifest.json'}`",
        f"- A2-k generation batch: `{generation_batch}`",
        f"- Prompt contract report: `{prompt_contract}`",
        f"- Runtime blocker: `{run_dir / 'runtime-blocker.json'}`",
        "",
        "## Baseline Anchor",
        "",
        (
            "The existing real APD baseline run remains "
            "`anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z`: "
            "single A2 generated-preferred rate was 12/20 = 0.60, and A3 fixed-candidate "
            "selection was 20/20 on this slice."
        ),
        "",
        "## Blocker",
        "",
        blocked["blocked_reason"],
        "",
        "## Claim Boundary",
        "",
        "No A2-k empirical improvement or residual-failure claim is made from this blocked package.",
        "",
        "## Exact Next Step",
        "",
        "Run the commands in `runtime-blocker.json` inside the VS Code Colab-backed T4 terminal or notebook, then rerun the final `report` command after transferring artifacts back to this repo.",
        "",
    ]
    write_json(run_dir / "manifest.json", manifest)
    write_json(run_dir / "runtime-blocker.json", blocked)
    write_text(note_md, "\n".join(note))
    print(f"blocked_package_status: runtime_blocked")
    print(f"manifest: {run_dir / 'manifest.json'}")
    print(f"runtime_blocker: {run_dir / 'runtime-blocker.json'}")
    print(f"note_md: {note_md}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    prepare_generation_parser = subparsers.add_parser("prepare-generation")
    prepare_generation_parser.add_argument("--eval-file", required=True, type=Path)
    prepare_generation_parser.add_argument("--output-file", required=True, type=Path)
    prepare_generation_parser.add_argument("--samples", default=3, type=int)

    prepare_selection_parser = subparsers.add_parser("prepare-selection")
    prepare_selection_parser.add_argument("--eval-file", required=True, type=Path)
    prepare_selection_parser.add_argument("--generations", required=True, type=Path)
    prepare_selection_parser.add_argument("--judge-file", required=True, type=Path)
    prepare_selection_parser.add_argument("--key-file", required=True, type=Path)
    prepare_selection_parser.add_argument("--samples", default=3, type=int)
    prepare_selection_parser.add_argument("--seed", default=17, type=int)

    convert_selection_parser = subparsers.add_parser("convert-selection")
    convert_selection_parser.add_argument("--generations", required=True, type=Path)
    convert_selection_parser.add_argument("--key-file", required=True, type=Path)
    convert_selection_parser.add_argument("--judge-predictions", required=True, type=Path)
    convert_selection_parser.add_argument("--selected-generations", required=True, type=Path)
    convert_selection_parser.add_argument("--item-selection", required=True, type=Path)
    convert_selection_parser.add_argument("--summary-file", required=True, type=Path)
    convert_selection_parser.add_argument("--samples", default=3, type=int)

    report_parser = subparsers.add_parser("report")
    report_parser.add_argument("--run-id", required=True)
    report_parser.add_argument("--baseline-run-id", required=True)
    report_parser.add_argument("--eval-file", required=True, type=Path)
    report_parser.add_argument("--baseline-report", required=True, type=Path)
    report_parser.add_argument("--selected-generations", required=True, type=Path)
    report_parser.add_argument("--selection-summary", required=True, type=Path)
    report_parser.add_argument("--selected-vs-reference-converted", required=True, type=Path)
    report_parser.add_argument("--report-file", required=True, type=Path)
    report_parser.add_argument("--item-results", required=True, type=Path)
    report_parser.add_argument("--residual-md", required=True, type=Path)
    report_parser.add_argument("--note-md", required=True, type=Path)

    blocked_parser = subparsers.add_parser("write-blocked-package")
    blocked_parser.add_argument("--run-dir", required=True, type=Path)
    blocked_parser.add_argument("--run-id", required=True)
    blocked_parser.add_argument("--baseline-run-id", required=True)
    blocked_parser.add_argument("--eval-file", required=True, type=Path)
    blocked_parser.add_argument("--generation-batch", required=True, type=Path)
    blocked_parser.add_argument("--prompt-contract", required=True, type=Path)
    blocked_parser.add_argument("--samples", default=3, type=int)
    blocked_parser.add_argument("--note-md", required=True, type=Path)

    args = parser.parse_args()
    try:
        if args.command == "prepare-generation":
            prepare_generation(args.eval_file, args.output_file, args.samples)
            return 0
        if args.command == "prepare-selection":
            prepare_selection(
                args.eval_file,
                args.generations,
                args.judge_file,
                args.key_file,
                args.samples,
                args.seed,
            )
            return 0
        if args.command == "convert-selection":
            return convert_selection(
                args.generations,
                args.key_file,
                args.judge_predictions,
                args.selected_generations,
                args.item_selection,
                args.summary_file,
                args.samples,
            )
        if args.command == "report":
            write_report(
                args.run_id,
                args.baseline_run_id,
                args.eval_file,
                args.baseline_report,
                args.selected_generations,
                args.selection_summary,
                args.selected_vs_reference_converted,
                args.report_file,
                args.item_results,
                args.residual_md,
                args.note_md,
            )
            return 0
        if args.command == "write-blocked-package":
            write_blocked_package(
                args.run_dir,
                args.run_id,
                args.baseline_run_id,
                args.eval_file,
                args.generation_batch,
                args.prompt_contract,
                args.samples,
                args.note_md,
            )
            return 0
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    raise AssertionError(f"unhandled command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())

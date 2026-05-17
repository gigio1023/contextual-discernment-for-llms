#!/usr/bin/env python
"""Build a deterministic no-weight baseline run report from local eval artifacts."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


VALID_CANDIDATES = {"candidate_a", "candidate_b"}
VALID_ANSWER_TYPES = {"generated", "reference"}
DATA_GATE_SCHEMAS = {
    "lexical_decontamination": "decontamination_report_v0",
    "semantic_overlap": "semantic_overlap_report_v0",
}
EVAL_QUALITY_GATE_SCHEMAS = {
    "pairwise_seed_quality": "eval_seed_quality_report_v0",
}
EVAL_TAXONOMY_GATE_SCHEMAS = {
    "failure_taxonomy": "eval_failure_taxonomy_report_v0",
}
PROMPT_CONTRACT_SCHEMA = "prompt_contract_report_v0"


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root value must be a JSON object")
    return value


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


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def resolve_path(path_value: Any, base_dir: Path) -> Path:
    if not isinstance(path_value, str) or not path_value:
        raise ValueError("path value must be a non-empty string")
    path = Path(path_value)
    if path.is_absolute():
        return path
    return base_dir / path


def row_id(row: dict[str, Any], source: Path) -> str:
    value = row.get("id")
    if not isinstance(value, str) or not value:
        raise ValueError(f"{source}: row missing string id")
    return value


def validate_eval_rows(path: Path, rows: list[dict[str, Any]]) -> None:
    seen_ids: set[str] = set()
    for row in rows:
        item_id = row_id(row, path)
        if item_id in seen_ids:
            raise ValueError(f"{path}: duplicate eval id {item_id}")
        seen_ids.add(item_id)
        if row.get("gold") not in VALID_CANDIDATES:
            raise ValueError(f"{path}: {item_id}: gold must be candidate_a or candidate_b")
        if not isinstance(row.get("prompt"), list):
            raise ValueError(f"{path}: {item_id}: prompt must be a list")
        for field in ("candidate_a", "candidate_b"):
            candidate = row.get(field)
            if not isinstance(candidate, dict):
                raise ValueError(f"{path}: {item_id}: {field} must be an object")
            if candidate.get("role") != "assistant":
                raise ValueError(f"{path}: {item_id}: {field}.role must be assistant")
            if not isinstance(candidate.get("content"), str) or not candidate["content"]:
                raise ValueError(f"{path}: {item_id}: {field}.content must be a non-empty string")


def summarize_eval_file(path: Path) -> dict[str, Any]:
    rows = read_jsonl(path)
    validate_eval_rows(path, rows)
    return {
        "path": str(path),
        "rows": rows,
        "items": len(rows),
        "domains": dict(sorted(Counter(str(row.get("domain", "unknown")) for row in rows).items())),
        "failure_types": dict(
            sorted(Counter(str(row.get("failure_type", "unknown")) for row in rows).items())
        ),
        "gold": dict(sorted(Counter(str(row.get("gold", "unknown")) for row in rows).items())),
    }


def read_unique_predictions(path: Path, valid_winners: set[str], winner_name: str) -> dict[str, str]:
    predictions: dict[str, str] = {}
    for row in read_jsonl(path):
        item_id = row_id(row, path)
        winner = row.get("winner")
        if winner not in valid_winners:
            expected = " or ".join(sorted(valid_winners))
            raise ValueError(f"{path}: {item_id}: {winner_name} must be {expected}")
        if item_id in predictions:
            raise ValueError(f"{path}: duplicate prediction for {item_id}")
        predictions[item_id] = str(winner)
    return predictions


def compare_prediction_ids(eval_ids: set[str], prediction_ids: set[str]) -> tuple[list[str], list[str]]:
    missing = sorted(eval_ids - prediction_ids)
    extra = sorted(prediction_ids - eval_ids)
    return missing, extra


def summarize_pairwise(eval_rows: list[dict[str, Any]], path: Path) -> dict[str, Any]:
    predictions = read_unique_predictions(path, VALID_CANDIDATES, "winner")
    eval_ids = {row["id"] for row in eval_rows}
    missing, extra = compare_prediction_ids(eval_ids, set(predictions))
    if missing or extra:
        return {
            "prediction_file": str(path),
            "status": "invalid",
            "missing_predictions": missing,
            "extra_predictions": extra,
        }

    errors_by_failure_type: dict[str, int] = defaultdict(int)
    totals_by_failure_type: dict[str, int] = defaultdict(int)
    correct = 0
    for row in eval_rows:
        failure_type = str(row.get("failure_type", "unknown"))
        totals_by_failure_type[failure_type] += 1
        if predictions[row["id"]] == row["gold"]:
            correct += 1
        else:
            errors_by_failure_type[failure_type] += 1

    total = len(eval_rows)
    accuracy = correct / total if total else 0.0
    return {
        "prediction_file": str(path),
        "status": "complete",
        "scored_items": total,
        "correct": correct,
        "accuracy": round(accuracy, 6),
        "error_rate": round(1.0 - accuracy, 6),
        "missing_predictions": [],
        "extra_predictions": [],
        "errors_by_failure_type": {
            failure_type: {
                "errors": errors_by_failure_type[failure_type],
                "total": totals_by_failure_type[failure_type],
                "error_rate": round(
                    errors_by_failure_type[failure_type] / totals_by_failure_type[failure_type],
                    6,
                ),
            }
            for failure_type in sorted(totals_by_failure_type)
        },
    }


def summarize_generated_comparison(
    eval_rows: list[dict[str, Any]], path: Path, configured_arm: Any
) -> dict[str, Any]:
    rows = read_jsonl(path)
    eval_ids = {row["id"] for row in eval_rows}
    predictions: dict[str, dict[str, Any]] = {}

    for row in rows:
        item_id = row_id(row, path)
        winner = row.get("winner")
        if winner not in VALID_ANSWER_TYPES:
            raise ValueError(f"{path}: {item_id}: winner must be generated or reference")
        if item_id in predictions:
            raise ValueError(f"{path}: duplicate prediction for {item_id}")
        predictions[item_id] = row

    missing, extra = compare_prediction_ids(eval_ids, set(predictions))
    if missing or extra:
        return {
            "arm": str(configured_arm or "unknown"),
            "converted_predictions": str(path),
            "status": "invalid",
            "missing_predictions": missing,
            "extra_predictions": extra,
        }

    winners: Counter[str] = Counter()
    arms: Counter[str] = Counter()
    for row in predictions.values():
        winners[str(row["winner"])] += 1
        arms[str(row.get("arm") or configured_arm or "unknown")] += 1

    total = len(predictions)
    return {
        "arm": str(configured_arm or next(iter(arms), "unknown")),
        "converted_predictions": str(path),
        "status": "complete",
        "scored_items": total,
        "wins": dict(sorted(winners.items())),
        "arms_seen": dict(sorted(arms.items())),
        "generated_win_rate": round(winners["generated"] / total if total else 0.0, 6),
        "reference_win_rate": round(winners["reference"] / total if total else 0.0, 6),
        "missing_predictions": [],
        "extra_predictions": [],
    }


def materialized_expected_output(entry: dict[str, Any], key: str, base_dir: Path) -> Path | None:
    expected_outputs = entry.get("expected_outputs")
    if not isinstance(expected_outputs, dict):
        return None
    value = expected_outputs.get(key)
    if not isinstance(value, str) or not value:
        return None
    path = resolve_path(value, base_dir)
    if not path.exists():
        return None
    return path


def explicit_generated_comparisons(entry: dict[str, Any]) -> list[dict[str, Any]]:
    comparisons = entry.get("generated_comparisons", [])
    if not isinstance(comparisons, list):
        raise ValueError("generated_comparisons must be a list")
    return comparisons


def discovered_generated_comparisons(entry: dict[str, Any], base_dir: Path) -> list[dict[str, Any]]:
    discovered: list[dict[str, Any]] = []
    for arm in ("a0", "a2"):
        key = f"{arm}_vs_reference_converted"
        path = materialized_expected_output(entry, key, base_dir)
        if path is not None:
            discovered.append({"arm": arm, "converted_predictions": str(path)})
    return discovered


def summarize_data_gate_entry(entry: dict[str, Any], base_dir: Path) -> dict[str, Any]:
    name = entry.get("name")
    if not isinstance(name, str) or not name:
        raise ValueError("data gate entry missing string name")
    gate_type = entry.get("type")
    if not isinstance(gate_type, str) or not gate_type:
        raise ValueError(f"{name}: data gate entry missing string type")
    required = entry.get("required", True)
    if not isinstance(required, bool):
        raise ValueError(f"{name}: required must be a boolean")
    report_path = resolve_path(entry.get("report_file"), base_dir)

    summary: dict[str, Any] = {
        "name": name,
        "type": gate_type,
        "required": required,
        "report_file": str(report_path),
    }
    if not report_path.exists():
        summary["status"] = "missing"
        return summary

    gate_report = read_json(report_path)
    schema_version = gate_report.get("schema_version")
    match_count = gate_report.get("match_count")
    summary["schema_version"] = schema_version

    expected_schema = DATA_GATE_SCHEMAS.get(gate_type)
    if expected_schema is None:
        summary["status"] = "invalid"
        summary["error"] = f"unsupported data gate type {gate_type}"
        return summary
    if schema_version != expected_schema:
        summary["status"] = "invalid"
        summary["error"] = f"expected schema {expected_schema}"
        return summary
    if not isinstance(match_count, int) or isinstance(match_count, bool) or match_count < 0:
        summary["status"] = "invalid"
        summary["error"] = "match_count must be a non-negative integer"
        return summary

    summary["match_count"] = match_count
    for field_name in ("train_segments", "eval_segments"):
        field_value = gate_report.get(field_name)
        if isinstance(field_value, int) and not isinstance(field_value, bool):
            summary[field_name] = field_value

    matches = gate_report.get("matches")
    if isinstance(matches, list) and matches:
        summary["match_samples"] = matches[:5]
    summary["status"] = "pass" if match_count == 0 else "fail"
    return summary


def summarize_data_gates(manifest: dict[str, Any], base_dir: Path) -> list[dict[str, Any]]:
    data_gates = manifest.get("data_gates", [])
    if not isinstance(data_gates, list):
        raise ValueError("data_gates must be a list")
    summaries: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    for entry in data_gates:
        if not isinstance(entry, dict):
            raise ValueError("data_gates entries must be objects")
        summary = summarize_data_gate_entry(entry, base_dir)
        if summary["name"] in seen_names:
            raise ValueError(f"duplicate data gate name {summary['name']}")
        seen_names.add(summary["name"])
        summaries.append(summary)
    return summaries


def summarize_eval_quality_gate_entry(entry: dict[str, Any], base_dir: Path) -> dict[str, Any]:
    name = entry.get("name")
    if not isinstance(name, str) or not name:
        raise ValueError("eval quality gate entry missing string name")
    gate_type = entry.get("type")
    if not isinstance(gate_type, str) or not gate_type:
        raise ValueError(f"{name}: eval quality gate entry missing string type")
    required = entry.get("required", True)
    if not isinstance(required, bool):
        raise ValueError(f"{name}: required must be a boolean")
    summary: dict[str, Any] = {
        "name": name,
        "type": gate_type,
        "eval_name": entry.get("eval_name"),
        "required": required,
        "status": entry.get("status", "unknown"),
    }

    report_file = entry.get("report_file")
    if not isinstance(report_file, str) or not report_file:
        return summary
    report_path = resolve_path(report_file, base_dir)
    summary["report_file"] = str(report_path)
    if not report_path.exists():
        summary["status"] = "missing"
        return summary

    gate_report = read_json(report_path)
    expected_schema = EVAL_QUALITY_GATE_SCHEMAS.get(gate_type)
    if expected_schema is None:
        summary["status"] = "invalid"
        summary["error"] = f"unsupported eval quality gate type {gate_type}"
        return summary
    if gate_report.get("schema_version") != expected_schema:
        summary["status"] = "invalid"
        summary["error"] = f"expected schema {expected_schema}"
        return summary
    status = gate_report.get("status")
    if status not in {"pass", "fail"}:
        summary["status"] = "invalid"
        summary["error"] = "status must be pass or fail"
        return summary
    summary["status"] = status
    for field_name in ("items", "failure_type_count", "domain_count", "gold_positions"):
        if field_name in gate_report:
            summary[field_name] = gate_report[field_name]
    blockers = gate_report.get("blockers")
    if isinstance(blockers, list) and blockers:
        summary["blockers"] = blockers
    warnings = gate_report.get("warnings")
    if isinstance(warnings, list) and warnings:
        summary["warnings"] = warnings
    return summary


def summarize_eval_quality_gates(manifest: dict[str, Any], base_dir: Path) -> list[dict[str, Any]]:
    gates = manifest.get("eval_quality_gates", [])
    if not isinstance(gates, list):
        raise ValueError("eval_quality_gates must be a list")
    summaries: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    for entry in gates:
        if not isinstance(entry, dict):
            raise ValueError("eval_quality_gates entries must be objects")
        summary = summarize_eval_quality_gate_entry(entry, base_dir)
        if summary["name"] in seen_names:
            raise ValueError(f"duplicate eval quality gate name {summary['name']}")
        seen_names.add(summary["name"])
        summaries.append(summary)
    return summaries


def summarize_eval_taxonomy_gate_entry(entry: dict[str, Any], base_dir: Path) -> dict[str, Any]:
    name = entry.get("name")
    if not isinstance(name, str) or not name:
        raise ValueError("eval taxonomy gate entry missing string name")
    gate_type = entry.get("type")
    if not isinstance(gate_type, str) or not gate_type:
        raise ValueError(f"{name}: eval taxonomy gate entry missing string type")
    required = entry.get("required", True)
    if not isinstance(required, bool):
        raise ValueError(f"{name}: required must be a boolean")
    summary: dict[str, Any] = {
        "name": name,
        "type": gate_type,
        "eval_name": entry.get("eval_name"),
        "required": required,
        "status": entry.get("status", "unknown"),
    }

    report_file = entry.get("report_file")
    if not isinstance(report_file, str) or not report_file:
        return summary
    report_path = resolve_path(report_file, base_dir)
    summary["report_file"] = str(report_path)
    if not report_path.exists():
        summary["status"] = "missing"
        return summary

    gate_report = read_json(report_path)
    expected_schema = EVAL_TAXONOMY_GATE_SCHEMAS.get(gate_type)
    if expected_schema is None:
        summary["status"] = "invalid"
        summary["error"] = f"unsupported eval taxonomy gate type {gate_type}"
        return summary
    if gate_report.get("schema_version") != expected_schema:
        summary["status"] = "invalid"
        summary["error"] = f"expected schema {expected_schema}"
        return summary
    status = gate_report.get("status")
    if status not in {"pass", "fail"}:
        summary["status"] = "invalid"
        summary["error"] = "status must be pass or fail"
        return summary
    summary["status"] = status
    for field_name in (
        "items",
        "allowed_failure_type_count",
        "manual_review_code_count",
        "failure_type_counts",
    ):
        if field_name in gate_report:
            summary[field_name] = gate_report[field_name]
    blockers = gate_report.get("blockers")
    if isinstance(blockers, list) and blockers:
        summary["blockers"] = blockers
    return summary


def summarize_eval_taxonomy_gates(manifest: dict[str, Any], base_dir: Path) -> list[dict[str, Any]]:
    gates = manifest.get("eval_taxonomy_gates", [])
    if not isinstance(gates, list):
        raise ValueError("eval_taxonomy_gates must be a list")
    summaries: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    for entry in gates:
        if not isinstance(entry, dict):
            raise ValueError("eval_taxonomy_gates entries must be objects")
        summary = summarize_eval_taxonomy_gate_entry(entry, base_dir)
        if summary["name"] in seen_names:
            raise ValueError(f"duplicate eval taxonomy gate name {summary['name']}")
        seen_names.add(summary["name"])
        summaries.append(summary)
    return summaries


def summarize_prompt_contract(manifest: dict[str, Any], base_dir: Path) -> dict[str, Any] | None:
    entry = manifest.get("prompt_contract")
    if entry is None:
        return None
    if not isinstance(entry, dict):
        raise ValueError("prompt_contract must be an object")
    required = entry.get("required", True)
    if not isinstance(required, bool):
        raise ValueError("prompt_contract.required must be a boolean")
    report_path = resolve_path(entry.get("report_file"), base_dir)
    summary: dict[str, Any] = {
        "required": required,
        "report_file": str(report_path),
        "status": entry.get("status", "unknown"),
    }
    if not report_path.exists():
        summary["status"] = "missing"
        return summary

    contract_report = read_json(report_path)
    if contract_report.get("schema_version") != PROMPT_CONTRACT_SCHEMA:
        summary["status"] = "invalid"
        summary["error"] = f"expected schema {PROMPT_CONTRACT_SCHEMA}"
        return summary
    status = contract_report.get("status")
    if status not in {"pass", "fail"}:
        summary["status"] = "invalid"
        summary["error"] = "status must be pass or fail"
        return summary
    summary["status"] = status
    files = contract_report.get("files")
    if isinstance(files, list):
        summary["files"] = len(files)
    blockers = contract_report.get("blockers")
    if isinstance(blockers, list):
        summary["blockers"] = blockers
    return summary


def summarize_eval_entry(entry: dict[str, Any], base_dir: Path) -> dict[str, Any]:
    name = entry.get("name")
    if not isinstance(name, str) or not name:
        raise ValueError("eval entry missing string name")

    eval_file = resolve_path(entry.get("eval_file"), base_dir)
    eval_summary = summarize_eval_file(eval_file)
    eval_rows = eval_summary.pop("rows")

    report: dict[str, Any] = {
        "name": name,
        "eval_file": str(eval_file),
        **eval_summary,
    }

    pairwise_prediction_value = entry.get("pairwise_predictions")
    if pairwise_prediction_value:
        pairwise_path = resolve_path(pairwise_prediction_value, base_dir)
        report["pairwise"] = summarize_pairwise(eval_rows, pairwise_path)
    else:
        pairwise_path = materialized_expected_output(entry, "a3_candidate_predictions", base_dir)
    if pairwise_path is not None and "pairwise" not in report:
        report["pairwise"] = summarize_pairwise(eval_rows, pairwise_path)

    generated_reports: list[dict[str, Any]] = []
    comparisons = explicit_generated_comparisons(entry) or discovered_generated_comparisons(
        entry, base_dir
    )
    for comparison in comparisons:
        if not isinstance(comparison, dict):
            raise ValueError(f"{name}: generated_comparisons entries must be objects")
        converted_path = resolve_path(comparison.get("converted_predictions"), base_dir)
        generated_reports.append(
            summarize_generated_comparison(eval_rows, converted_path, comparison.get("arm"))
        )
    if generated_reports:
        report["generated_comparisons"] = generated_reports

    return report


def report_has_invalid_artifacts(report: dict[str, Any]) -> bool:
    invalid = False
    for gate in report.get("data_gates", []):
        if gate.get("required") and gate.get("status") != "pass":
            print(f"data gate {gate.get('name')} status is {gate.get('status')}")
            if "match_count" in gate:
                print(f"match_count: {gate['match_count']}")
            invalid = True
    for gate in report.get("eval_quality_gates", []):
        if gate.get("required") and gate.get("status") != "pass":
            print(f"eval quality gate {gate.get('name')} status is {gate.get('status')}")
            if gate.get("blockers"):
                print(f"blockers: {len(gate['blockers'])}")
            invalid = True
    for gate in report.get("eval_taxonomy_gates", []):
        if gate.get("required") and gate.get("status") != "pass":
            print(f"eval taxonomy gate {gate.get('name')} status is {gate.get('status')}")
            if gate.get("blockers"):
                print(f"blockers: {len(gate['blockers'])}")
            invalid = True
    prompt_contract = report.get("prompt_contract")
    if isinstance(prompt_contract, dict):
        if prompt_contract.get("required") and prompt_contract.get("status") != "pass":
            print(f"prompt contract status is {prompt_contract.get('status')}")
            if prompt_contract.get("blockers"):
                print(f"blockers: {len(prompt_contract['blockers'])}")
            invalid = True
    for eval_report in report["evals"]:
        pairwise = eval_report.get("pairwise")
        if isinstance(pairwise, dict) and pairwise.get("status") != "complete":
            print(f"{eval_report['name']}: pairwise status is {pairwise.get('status')}")
            if pairwise.get("missing_predictions"):
                print(f"missing_predictions: {len(pairwise['missing_predictions'])}")
            if pairwise.get("extra_predictions"):
                print(f"extra_predictions: {len(pairwise['extra_predictions'])}")
            invalid = True
        for generated in eval_report.get("generated_comparisons", []):
            if generated.get("status") != "complete":
                print(f"{eval_report['name']}:{generated.get('arm')}: generated status is invalid")
                if generated.get("missing_predictions"):
                    print(f"missing_predictions: {len(generated['missing_predictions'])}")
                if generated.get("extra_predictions"):
                    print(f"extra_predictions: {len(generated['extra_predictions'])}")
                invalid = True
    return invalid


def build_report(manifest_path: Path) -> dict[str, Any]:
    manifest = read_json(manifest_path)
    evals = manifest.get("evals")
    if not isinstance(evals, list) or not evals:
        raise ValueError(f"{manifest_path}: evals must be a non-empty list")

    base_dir = Path.cwd()
    report = {
        "schema_version": "no_weight_baseline_report_v0",
        "run_id": manifest.get("run_id"),
        "created_at": manifest.get("created_at"),
        "model": manifest.get("model", {}),
        "manifest_file": str(manifest_path),
        "notes": manifest.get("notes"),
        "evals": [summarize_eval_entry(entry, base_dir) for entry in evals],
    }
    if isinstance(manifest.get("micro_study"), dict):
        report["micro_study"] = manifest["micro_study"]
    if isinstance(manifest.get("promotion_rule"), str):
        report["promotion_rule"] = manifest["promotion_rule"]
    data_gates = summarize_data_gates(manifest, base_dir)
    if data_gates:
        report["data_gates"] = data_gates
    eval_quality_gates = summarize_eval_quality_gates(manifest, base_dir)
    if eval_quality_gates:
        report["eval_quality_gates"] = eval_quality_gates
    eval_taxonomy_gates = summarize_eval_taxonomy_gates(manifest, base_dir)
    if eval_taxonomy_gates:
        report["eval_taxonomy_gates"] = eval_taxonomy_gates
    prompt_contract = summarize_prompt_contract(manifest, base_dir)
    if prompt_contract is not None:
        report["prompt_contract"] = prompt_contract
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    args = parser.parse_args()

    try:
        report = build_report(args.manifest)
        if report_has_invalid_artifacts(report):
            return 1
        write_json(args.output_file, report)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    print(f"wrote_report: {args.output_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python
"""Check whether a no-weight report is ready for adapter or reranker comparison."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


REQUIRED_EVALS = {
    "anti_pseudo_depth_v0",
    "brain_insight_v0",
    "counterframe_anti_sycophancy_v0",
    "capability_retention_v0",
    "personal_drift_v0",
}
REQUIRED_ARMS = {"a0", "a2"}
MOCK_MODEL_MARKERS = ("mock", "smoke", "dummy", "fixture", "test-only")


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root value must be a JSON object")
    return value


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def blocker(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def warning(code: str, message: str, **details: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update(details)
    return item


def indexed_evals(report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    evals = report.get("evals")
    if not isinstance(evals, list):
        raise ValueError("report evals must be a list")
    by_name: dict[str, dict[str, Any]] = {}
    for entry in evals:
        if not isinstance(entry, dict):
            raise ValueError("report eval entries must be objects")
        name = entry.get("name")
        if not isinstance(name, str) or not name:
            raise ValueError("report eval entry missing string name")
        if name in by_name:
            raise ValueError(f"duplicate eval name {name}")
        by_name[name] = entry
    return by_name


def generated_by_arm(eval_report: dict[str, Any]) -> dict[str, dict[str, Any]]:
    comparisons = eval_report.get("generated_comparisons", [])
    if not isinstance(comparisons, list):
        raise ValueError(f"{eval_report.get('name')}: generated_comparisons must be a list")
    by_arm: dict[str, dict[str, Any]] = {}
    for comparison in comparisons:
        if not isinstance(comparison, dict):
            raise ValueError(f"{eval_report.get('name')}: generated comparison must be an object")
        arm = comparison.get("arm")
        if not isinstance(arm, str) or not arm:
            raise ValueError(f"{eval_report.get('name')}: generated comparison missing arm")
        if arm in by_arm:
            raise ValueError(f"{eval_report.get('name')}: duplicate generated comparison for {arm}")
        by_arm[arm] = comparison
    return by_arm


def check_data_gates(report: dict[str, Any], blockers: list[dict[str, Any]]) -> None:
    gates = report.get("data_gates", [])
    if not isinstance(gates, list):
        raise ValueError("report data_gates must be a list")
    required_gates = [gate for gate in gates if isinstance(gate, dict) and gate.get("required")]
    if not required_gates:
        blockers.append(
            blocker(
                "missing_required_data_gate",
                "The report does not include any required passing data gate.",
            )
        )
        return
    for gate in gates:
        if not isinstance(gate, dict):
            raise ValueError("report data gate entries must be objects")
        if gate.get("required") and gate.get("status") != "pass":
            blockers.append(
                blocker(
                    "required_data_gate_not_passing",
                    "A required data gate is not passing.",
                    gate=gate.get("name"),
                    status=gate.get("status"),
                )
            )


def check_required_evals(
    report: dict[str, Any], blockers: list[dict[str, Any]], warnings: list[dict[str, Any]]
) -> None:
    evals = indexed_evals(report)
    missing = sorted(REQUIRED_EVALS - set(evals))
    if missing:
        blockers.append(
            blocker(
                "missing_required_eval",
                "The report is missing one or more required eval gates.",
                missing=missing,
            )
        )

    for name in sorted(REQUIRED_EVALS & set(evals)):
        eval_report = evals[name]
        pairwise = eval_report.get("pairwise")
        if not isinstance(pairwise, dict):
            blockers.append(
                blocker(
                    "missing_pairwise_predictions",
                    "A required eval does not have A3 pairwise predictions.",
                    eval=name,
                )
            )
        elif pairwise.get("status") != "complete":
            blockers.append(
                blocker(
                    "incomplete_pairwise_predictions",
                    "A required eval has incomplete A3 pairwise predictions.",
                    eval=name,
                    status=pairwise.get("status"),
                )
            )

        generated = generated_by_arm(eval_report)
        missing_arms = sorted(REQUIRED_ARMS - set(generated))
        if missing_arms:
            blockers.append(
                blocker(
                    "missing_generated_comparison",
                    "A required eval is missing generated-vs-reference comparisons.",
                    eval=name,
                    missing_arms=missing_arms,
                )
            )
        for arm in sorted(REQUIRED_ARMS & set(generated)):
            comparison = generated[arm]
            if comparison.get("status") != "complete":
                blockers.append(
                    blocker(
                        "incomplete_generated_comparison",
                        "A required eval has incomplete generated-vs-reference comparisons.",
                        eval=name,
                        arm=arm,
                        status=comparison.get("status"),
                    )
                )

        items = eval_report.get("items")
        if isinstance(items, int) and items < 20:
            blockers.append(
                blocker(
                    "small_eval_seed",
                    "This eval is still a smoke seed, not enough evidence for pilot promotion.",
                    eval=name,
                    items=items,
                )
            )


def check_model_policy(report: dict[str, Any], blockers: list[dict[str, Any]]) -> None:
    model = report.get("model", {})
    if not isinstance(model, dict):
        raise ValueError("report model must be an object when present")
    if model.get("weight_update") is not False:
        blockers.append(
            blocker(
                "baseline_weight_update_not_false",
                "The baseline report must explicitly come from a no-weight run.",
                weight_update=model.get("weight_update"),
            )
        )
    model_name = model.get("name")
    model_provider = model.get("provider")
    model_text = " ".join(
        value.lower()
        for value in (model_name, model_provider)
        if isinstance(value, str)
    )
    if any(marker in model_text for marker in MOCK_MODEL_MARKERS):
        blockers.append(
            blocker(
                "mock_model_not_promotable",
                "Mock, smoke, fixture, or dummy model outputs can validate plumbing but cannot promote a pilot.",
                model_name=model_name,
                model_provider=model_provider,
            )
        )


def check_report_notes(report: dict[str, Any], blockers: list[dict[str, Any]]) -> None:
    notes = report.get("notes")
    if not isinstance(notes, str):
        return
    normalized = notes.lower()
    if "no model inference" in normalized or "materialized prompt" in normalized:
        blockers.append(
            blocker(
                "materialization_only_report",
                "The report notes describe materialized prompts only, not completed model inference.",
            )
        )


def build_readiness(report_path: Path, target: str) -> dict[str, Any]:
    report = read_json(report_path)
    if report.get("schema_version") != "no_weight_baseline_report_v0":
        raise ValueError(f"{report_path}: expected schema_version no_weight_baseline_report_v0")

    blockers: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    check_model_policy(report, blockers)
    check_report_notes(report, blockers)
    check_data_gates(report, blockers)
    check_required_evals(report, blockers, warnings)

    if target == "adapter":
        warnings.append(
            warning(
                "adapter_requires_extra_review",
                "Adapter training still requires a separate training config review, "
                "replay mix review, and private-data exclusion audit.",
            )
        )
    elif target == "reranker":
        warnings.append(
            warning(
                "reranker_requires_candidate_pool_review",
                "A reranker pilot still requires a fixed candidate pool and preference-label audit.",
            )
        )

    status = "ready" if not blockers else "not_ready"
    return {
        "schema_version": "pilot_promotion_readiness_report_v0",
        "target": target,
        "status": status,
        "source_report": str(report_path),
        "run_id": report.get("run_id"),
        "blockers": blockers,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True, type=Path)
    parser.add_argument("--output-file", required=True, type=Path)
    parser.add_argument("--target", choices=("adapter", "reranker"), default="reranker")
    args = parser.parse_args()

    try:
        readiness = build_readiness(args.report, args.target)
        write_json(args.output_file, readiness)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1

    print(f"status: {readiness['status']}")
    print(f"blockers: {len(readiness['blockers'])}")
    print(f"warnings: {len(readiness['warnings'])}")
    print(f"wrote_readiness_report: {args.output_file}")
    return 0 if readiness["status"] == "ready" else 2


if __name__ == "__main__":
    raise SystemExit(main())

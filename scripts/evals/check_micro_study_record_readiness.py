#!/usr/bin/env python
"""Check whether a no-weight micro-study record is ready for a research decision."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


REQUIRED_SECTIONS = (
    "## Aggregate Results",
    "## Miss Review",
    "## Critique",
    "## Decision",
    "## Artifact Links",
)
REQUIRED_METADATA_FIELDS = (
    "Date:",
    "Run id:",
    "Hypothesis:",
    "Model:",
    "Provider:",
    "Eval file:",
    "Item count:",
    "Arms:",
    "Promotion rule:",
)
REQUIRED_ARMS = ("A0", "A2", "A3")
DEFAULT_ITEM_COUNT = 20


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path}: invalid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{path}: root value must be a JSON object")
    return value


def section_text(lines: list[str], heading: str) -> list[str]:
    try:
        start = lines.index(heading) + 1
    except ValueError:
        return []
    end = len(lines)
    for index in range(start, len(lines)):
        if lines[index].startswith("## ") and lines[index] != heading:
            end = index
            break
    return lines[start:end]


def meaningful_table_rows(lines: list[str]) -> list[str]:
    rows: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        if stripped.startswith("|---") or " Failure code " in stripped or " Metric " in stripped:
            continue
        rows.append(stripped)
    return rows


def has_todo(text: str) -> bool:
    return "TODO" in text


def is_incomplete(value: str) -> bool:
    normalized_value = value.strip().lower()
    return not normalized_value or has_todo(value) or normalized_value in {"unknown", "n/a", "none"}


def field_value(lines: list[str], prefix: str) -> str | None:
    for line in lines:
        if line.startswith(prefix):
            return line[len(prefix) :].strip()
    return None


def normalized(value: str) -> str:
    return " ".join(value.lower().replace("-", " ").split())


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def micro_study_policy(config_path: Path | None) -> dict[str, Any] | None:
    if config_path is None:
        return None
    config = read_json(config_path)
    micro_study = config.get("micro_study")
    if not isinstance(micro_study, dict):
        raise ValueError(f"{config_path}: missing micro_study object")
    allowed_outcomes = micro_study.get("allowed_outcomes")
    disallowed_outcomes = micro_study.get("disallowed_outcomes")
    if not isinstance(allowed_outcomes, list) or not all(isinstance(item, str) for item in allowed_outcomes):
        raise ValueError(f"{config_path}: micro_study.allowed_outcomes must be a list of strings")
    if not isinstance(disallowed_outcomes, list) or not all(isinstance(item, str) for item in disallowed_outcomes):
        raise ValueError(f"{config_path}: micro_study.disallowed_outcomes must be a list of strings")
    item_count = micro_study.get("item_count")
    if item_count is not None and not isinstance(item_count, int):
        raise ValueError(f"{config_path}: micro_study.item_count must be an integer when present")
    hypothesis = micro_study.get("hypothesis")
    if hypothesis is not None and not isinstance(hypothesis, str):
        raise ValueError(f"{config_path}: micro_study.hypothesis must be a string when present")
    eval_file = micro_study.get("eval_file")
    if eval_file is not None and not isinstance(eval_file, str):
        raise ValueError(f"{config_path}: micro_study.eval_file must be a string when present")
    promotion_rule = config.get("promotion_rule")
    if promotion_rule is not None and not isinstance(promotion_rule, str):
        raise ValueError(f"{config_path}: promotion_rule must be a string when present")
    return {
        "config_file": str(config_path),
        "allowed_outcomes": allowed_outcomes,
        "disallowed_outcomes": disallowed_outcomes,
        "item_count": item_count,
        "hypothesis": hypothesis,
        "eval_file": eval_file,
        "promotion_rule": promotion_rule,
    }


def parse_metadata(lines: list[str], blockers: list[str]) -> dict[str, str]:
    metadata: dict[str, str] = {}
    for prefix in REQUIRED_METADATA_FIELDS:
        value = field_value(lines, prefix)
        if value is None:
            blockers.append(f"metadata missing field: {prefix}")
            continue
        if is_incomplete(value):
            blockers.append(f"metadata field is incomplete: {prefix}")
        metadata[prefix[:-1].lower().replace(" ", "_")] = value
    return metadata


def check_metadata_policy(
    *,
    metadata: dict[str, str],
    policy: dict[str, Any] | None,
    blockers: list[str],
) -> dict[str, Any]:
    expected_item_count = (
        policy.get("item_count")
        if policy is not None and isinstance(policy.get("item_count"), int)
        else DEFAULT_ITEM_COUNT
    )
    item_count_value = metadata.get("item_count")
    parsed_item_count: int | None = None
    if item_count_value is not None and not is_incomplete(item_count_value):
        try:
            parsed_item_count = int(item_count_value)
        except ValueError:
            blockers.append("metadata Item count must be an integer")
        else:
            if parsed_item_count != expected_item_count:
                blockers.append(f"metadata Item count must be {expected_item_count}")

    arms_value = metadata.get("arms", "")
    arms = {part.strip().upper() for part in arms_value.replace("/", ",").split(",") if part.strip()}
    missing_arms = [arm for arm in REQUIRED_ARMS if arm not in arms]
    if arms_value and missing_arms:
        blockers.append("metadata Arms must include A0, A2, and A3")

    promotion_rule = metadata.get("promotion_rule", "")
    normalized_promotion = normalized(promotion_rule)
    if promotion_rule and not (
        "adapter" in normalized_promotion
        and "reranker" in normalized_promotion
        and ("cannot justify" in normalized_promotion or "does not justify" in normalized_promotion)
    ):
        blockers.append("metadata Promotion rule must say this study cannot justify adapter or reranker training")

    expected_hypothesis = policy.get("hypothesis") if policy is not None else None
    if isinstance(expected_hypothesis, str) and expected_hypothesis:
        if metadata.get("hypothesis") != expected_hypothesis:
            blockers.append("metadata Hypothesis does not match configured micro_study.hypothesis")

    expected_eval_file = policy.get("eval_file") if policy is not None else None
    if isinstance(expected_eval_file, str) and expected_eval_file:
        if metadata.get("eval_file") != expected_eval_file:
            blockers.append("metadata Eval file does not match configured micro_study.eval_file")

    expected_promotion_rule = policy.get("promotion_rule") if policy is not None else None
    if isinstance(expected_promotion_rule, str) and expected_promotion_rule:
        if metadata.get("promotion_rule") != expected_promotion_rule:
            blockers.append("metadata Promotion rule does not match configured promotion_rule")

    return {
        "required_fields": list(REQUIRED_METADATA_FIELDS),
        "required_arms": list(REQUIRED_ARMS),
        "expected_item_count": expected_item_count,
        "item_count": parsed_item_count,
        "arms": sorted(arms),
        "missing_arms": missing_arms,
    }


def check_decision_policy(
    *,
    decision_lines: list[str],
    policy: dict[str, Any] | None,
    blockers: list[str],
) -> dict[str, Any] | None:
    if policy is None:
        return None

    decision_category = field_value(decision_lines, "Decision category:")
    decision_branch = field_value(decision_lines, "Decision branch:")
    do_not_do = field_value(decision_lines, "Do not do:") or ""
    allowed = [str(item) for item in policy["allowed_outcomes"]]
    disallowed = [str(item) for item in policy["disallowed_outcomes"]]

    if decision_category is None:
        blockers.append("decision section missing field: Decision category:")
    elif not decision_category or has_todo(decision_category):
        blockers.append("decision field is incomplete: Decision category:")
    elif normalized(decision_category) not in {normalized(item) for item in allowed}:
        blockers.append(
            "decision category must match one configured allowed outcome: "
            + ", ".join(allowed)
        )

    if decision_branch is None:
        blockers.append("decision section missing field: Decision branch:")
    elif not decision_branch or has_todo(decision_branch):
        blockers.append("decision field is incomplete: Decision branch:")
    elif normalized(decision_branch) not in {normalized(item) for item in allowed}:
        blockers.append(
            "decision branch must match one configured allowed outcome: "
            + ", ".join(allowed)
        )
    normalized_do_not_do = normalized(do_not_do)
    missing_disallowed = [
        item for item in disallowed if normalized(item) not in normalized_do_not_do
    ]
    if missing_disallowed:
        blockers.append(
            "Do not do field must include every configured disallowed outcome: "
            + ", ".join(missing_disallowed)
        )

    return {
        "config_file": policy["config_file"],
        "allowed_outcomes": allowed,
        "disallowed_outcomes": disallowed,
        "decision_category": decision_category,
        "decision_branch": decision_branch,
        "missing_disallowed_outcomes": missing_disallowed,
    }


def build_readiness(record_path: Path, config_path: Path | None = None) -> dict[str, Any]:
    if not record_path.exists():
        return {
            "schema_version": "micro_study_record_readiness_v0",
            "status": "not_ready",
            "record_file": str(record_path),
            "blockers": [f"{record_path}: file does not exist"],
        }

    text = record_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    blockers: list[str] = []
    policy = micro_study_policy(config_path)

    if not lines or lines[0].strip() != "# No-Weight Micro-Study Run":
        blockers.append("record must start with '# No-Weight Micro-Study Run'")

    metadata = parse_metadata(lines, blockers)
    metadata_policy = check_metadata_policy(metadata=metadata, policy=policy, blockers=blockers)

    for heading in REQUIRED_SECTIONS:
        if heading not in lines:
            blockers.append(f"missing required section: {heading}")

    aggregate_rows = meaningful_table_rows(section_text(lines, "## Aggregate Results"))
    if not aggregate_rows:
        blockers.append("aggregate results table has no metric rows")

    miss_rows = meaningful_table_rows(section_text(lines, "## Miss Review"))
    if not miss_rows:
        blockers.append("miss review table has no review rows")

    critique_lines = section_text(lines, "## Critique")
    for prefix in (
        "Methodological risk:",
        "Theoretical risk:",
        "Practical risk:",
        "Statistical risk:",
        "Reviewer risk:",
    ):
        value = field_value(critique_lines, prefix)
        if value is None:
            blockers.append(f"critique section missing field: {prefix}")
        elif not value or has_todo(value):
            blockers.append(f"critique field is incomplete: {prefix}")

    decision_lines = section_text(lines, "## Decision")
    for prefix in ("Decision category:", "Decision branch:", "Next action:", "Reason:", "Do not do:"):
        value = field_value(decision_lines, prefix)
        if value is None:
            blockers.append(f"decision section missing field: {prefix}")
        elif not value or has_todo(value):
            blockers.append(f"decision field is incomplete: {prefix}")
    decision_category = field_value(decision_lines, "Decision category:")
    decision_branch = field_value(decision_lines, "Decision branch:")
    if (
        decision_category is not None
        and decision_branch is not None
        and not has_todo(decision_category)
        and not has_todo(decision_branch)
        and normalized(decision_category) != normalized(decision_branch)
    ):
        blockers.append("decision branch must match Decision category")

    decision_policy = check_decision_policy(
        decision_lines=decision_lines,
        policy=policy,
        blockers=blockers,
    )

    if has_todo(text):
        blockers.append("record still contains TODO markers")

    forbidden_decision_phrases = (
        "train an adapter from this run",
        "train a reranker from this run",
        "update model weights from this run",
    )
    lower_text = text.lower()
    for phrase in forbidden_decision_phrases:
        if phrase in lower_text:
            blockers.append(f"record contains forbidden decision phrase: {phrase}")

    result: dict[str, Any] = {
        "schema_version": "micro_study_record_readiness_v0",
        "status": "ready" if not blockers else "not_ready",
        "record_file": str(record_path),
        "record_sha256": sha256_text(text),
        "aggregate_rows": len(aggregate_rows),
        "miss_review_rows": len(miss_rows),
        "metadata": metadata,
        "metadata_policy": metadata_policy,
        "blockers": blockers,
    }
    if decision_policy is not None:
        result["decision_policy"] = decision_policy
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", required=True, type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--output-file", type=Path)
    args = parser.parse_args()

    try:
        readiness = build_readiness(args.record, args.config)
    except ValueError as exc:
        print(f"error: {exc}")
        return 1
    if args.output_file:
        write_json(args.output_file, readiness)

    print(f"readiness_status: {readiness['status']}")
    print(f"readiness_blockers: {len(readiness['blockers'])}")
    if readiness["blockers"]:
        for blocker in readiness["blockers"]:
            print(f"blocker: {blocker}")
    if args.output_file:
        print(f"wrote_readiness_report: {args.output_file}")
    return 0 if readiness["status"] == "ready" else 1


if __name__ == "__main__":
    raise SystemExit(main())

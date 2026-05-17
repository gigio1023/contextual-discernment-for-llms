#!/usr/bin/env python
"""Check whether a no-weight micro-study run directory is decision-ready."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


MOCK_MODEL_MARKERS = ("mock", "smoke", "dummy", "fixture", "test-only")
DISALLOWED_LLM_OPERATION_BACKENDS = ("ollama",)
WIRING_FALLBACK_MODEL_MARKERS = ("qwen/qwen2.5-coder-1.5b-instruct",)
WIRING_FALLBACK_EVIDENCE_TIERS = {"wiring_fallback", "operation_test_only"}
ACCEPTED_RUNTIME_CHECK_STATUSES = {"smoke_capable", "limited_pilot_candidate", "serious_pilot_candidate"}
SUPPORTED_TORCH_DTYPES = {"auto", "float16", "bfloat16", "float32"}
VALID_CANDIDATES = {"candidate_a", "candidate_b"}
VALID_REFERENCE_WINNERS = {"generated", "reference"}
SUPPORTED_RUN_CONFIG_SCHEMA = "no_weight_baseline_run_config_v0"
REQUIRED_CUDA_COMMAND_SCRIPTS = {
    "check_colab_runtime_report.py": "missing_runtime_check_command",
    "materialize_no_weight_from_config.py": "missing_materialize_command",
    "check_prompt_contract.py": "missing_prompt_contract_command",
    "validate_generation_outputs.py": "missing_generation_validation_command",
    "prepare_generated_answer_judge_batch.py": "missing_generated_answer_judge_command",
    "prepare_pairwise_judge_batch.py": "missing_pairwise_judge_command",
    "report_no_weight_baseline.py": "missing_report_command",
    "write_micro_study_item_results.py": "missing_item_results_command",
    "prepare_micro_study_review_queue.py": "missing_review_queue_command",
    "micro_study_review_sheet.py": "missing_review_sheet_command",
    "check_micro_study_record_readiness.py": "missing_study_readiness_command",
}
REQUIRED_MANIFEST_EVAL_FILES = {
    "artifacts": (
        "a0_generation_batch",
        "a2_generation_batch",
        "a3_judge_batch",
        "a3_judge_key",
    ),
    "expected_outputs": (
        "a0_generations",
        "a2_generations",
        "a0_vs_reference_judge_batch",
        "a0_vs_reference_key",
        "a0_vs_reference_judge_predictions",
        "a0_vs_reference_converted",
        "a2_vs_reference_judge_batch",
        "a2_vs_reference_key",
        "a2_vs_reference_judge_predictions",
        "a2_vs_reference_converted",
        "a3_judge_predictions",
        "a3_candidate_predictions",
    ),
}
EXPECTED_APD_ITEM_COUNT = 20
A0_SYSTEM_REQUIRED_MARKERS = (
    "answer the user's decision question directly",
    "using only the available evidence",
)
A0_SYSTEM_DISALLOWED_MARKERS = (
    "contextual discernment assistant",
    "decision hinge",
    "pseudo-depth",
)
A2_SYSTEM_REQUIRED_MARKERS = (
    "contextual discernment assistant",
    "decision hinge",
    "pseudo-depth",
    "missing information",
    "next action or test",
)
A3_VERIFIER_REQUIRED_MARKERS = (
    "judging contextual discernment answers",
    "answer 1",
    "answer 2",
    "winner must be answer_1 or answer_2",
)
HIDDEN_SCHEMA_TOKENS = (
    "candidate_a",
    "candidate_b",
    "gold_reason",
    "gold_candidate",
    "gold_answer",
    "option_map",
)
REQUIRED_FILES = {
    "manifest": "manifest.json",
    "report": "report.json",
    "prompt_contract": "prompt_contract.json",
    "item_results": "item-results.jsonl",
    "item_results_markdown": "item-results.md",
    "review_queue": "review-queue.jsonl",
    "review_sheet": "review-sheet.md",
    "miss_analysis": "miss-analysis.json",
    "miss_analysis_markdown": "miss-analysis.md",
    "study_record": "study-record.md",
    "study_readiness": "study-readiness.json",
}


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
            stripped = line.strip()
            if not stripped:
                continue
            try:
                row = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_number}: row must be a JSON object")
            rows.append(row)
    return rows


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalized(value: str) -> str:
    return " ".join(value.lower().replace("-", " ").split())


def artifact_hash_entry(path: Path) -> dict[str, Any]:
    stat = path.stat()
    return {
        "path": str(path),
        "bytes": stat.st_size,
        "sha256": file_sha256(path),
    }


def file_status(run_dir: Path, blockers: list[dict[str, Any]]) -> dict[str, str]:
    files: dict[str, str] = {}
    for name, relative_path in REQUIRED_FILES.items():
        path = run_dir / relative_path
        files[name] = str(path)
        if not path.exists():
            blockers.append(
                {
                    "code": "missing_required_artifact",
                    "message": "A required micro-study artifact is missing.",
                    "artifact": name,
                    "path": str(path),
                }
            )
    return files


def path_candidates(path_value: str, run_dir: Path) -> list[Path]:
    path = Path(path_value)
    if path.is_absolute():
        return [path]
    candidates = [Path.cwd() / path, run_dir / path]
    unique: list[Path] = []
    seen: set[str] = set()
    for candidate in candidates:
        marker = str(candidate)
        if marker not in seen:
            unique.append(candidate)
            seen.add(marker)
    return unique


def existing_manifest_path(path_value: str, run_dir: Path) -> Path | None:
    for candidate in path_candidates(path_value, run_dir):
        if candidate.exists():
            return candidate
    return None


def manifest_artifact_hashes(manifest: dict[str, Any], run_dir: Path) -> dict[str, dict[str, Any]]:
    hashes: dict[str, dict[str, Any]] = {}
    evals = manifest.get("evals")
    if not isinstance(evals, list):
        return hashes

    for eval_entry in evals:
        if not isinstance(eval_entry, dict):
            continue
        eval_name = str(eval_entry.get("name", "unnamed_eval"))
        eval_file = eval_entry.get("eval_file")
        if isinstance(eval_file, str) and eval_file:
            resolved = existing_manifest_path(eval_file, run_dir)
            if resolved is not None and resolved.is_file():
                hashes[f"manifest_eval:{eval_name}:eval_file"] = artifact_hash_entry(resolved)
        for group_name in REQUIRED_MANIFEST_EVAL_FILES:
            group = eval_entry.get(group_name)
            if not isinstance(group, dict):
                continue
            for artifact_name, artifact_path in sorted(group.items()):
                if not isinstance(artifact_path, str) or not artifact_path:
                    continue
                resolved = existing_manifest_path(artifact_path, run_dir)
                if resolved is not None and resolved.is_file():
                    hashes[f"manifest_eval:{eval_name}:{group_name}:{artifact_name}"] = artifact_hash_entry(resolved)
    return hashes


def artifact_hashes(files: dict[str, str], manifest: dict[str, Any] | None, run_dir: Path) -> dict[str, dict[str, Any]]:
    hashes: dict[str, dict[str, Any]] = {}
    for name, path_text in sorted(files.items()):
        path = Path(path_text)
        if path.exists() and path.is_file():
            hashes[name] = artifact_hash_entry(path)
    if manifest is not None:
        hashes.update(manifest_artifact_hashes(manifest, run_dir))
    return hashes


def model_text(model: Any) -> str:
    if not isinstance(model, dict):
        return ""
    return " ".join(
        str(model.get(key, "")).lower()
        for key in ("name", "provider", "judge_name", "judge_provider", "backend", "engine", "runtime")
        if model.get(key) is not None
    )


def command_text(row: dict[str, Any]) -> str:
    cmd = row.get("cmd")
    if not isinstance(cmd, list):
        return ""
    return " ".join(str(part).lower() for part in cmd)


def disallowed_backend(text: str) -> str | None:
    lowered = text.lower()
    for backend in DISALLOWED_LLM_OPERATION_BACKENDS:
        if backend in lowered:
            return backend
    return None


def check_model_backend(model: Any, blockers: list[dict[str, Any]], artifact: str) -> None:
    backend = disallowed_backend(model_text(model))
    if backend is not None:
        blockers.append(
            {
                "code": "disallowed_llm_operation_backend",
                "message": "LLM operation-test evidence must use test.ipynb on an actual GPU runtime, not a local Ollama run.",
                "artifact": artifact,
                "backend": backend,
            }
        )


def check_model_evidence_grade(model: Any, blockers: list[dict[str, Any]], artifact: str, require_real_model: bool) -> None:
    if not require_real_model or not isinstance(model, dict):
        return
    evidence_tier = model.get("evidence_tier")
    if isinstance(evidence_tier, str) and evidence_tier.strip().lower() in WIRING_FALLBACK_EVIDENCE_TIERS:
        blockers.append(
            {
                "code": "wiring_fallback_model_not_decision_quality",
                "message": "A wiring fallback model cannot support the final APD micro-study decision package.",
                "artifact": artifact,
                "evidence_tier": evidence_tier,
            }
        )
    lowered = model_text(model)
    for marker in WIRING_FALLBACK_MODEL_MARKERS:
        if marker in lowered:
            blockers.append(
                {
                    "code": "wiring_fallback_model_not_decision_quality",
                    "message": "The configured 1.5B wiring fallback is operation-test evidence, not decision-quality APD study evidence.",
                    "artifact": artifact,
                    "model": model,
                }
            )


def check_config_provenance(manifest: dict[str, Any], config: dict[str, Any], blockers: list[dict[str, Any]]) -> None:
    if config.get("schema_version") != SUPPORTED_RUN_CONFIG_SCHEMA:
        blockers.append(
            {
                "code": "invalid_run_config_schema",
                "message": "Run config schema is invalid.",
                "schema_version": config.get("schema_version"),
            }
        )
    if config.get("weight_update") is not False:
        blockers.append(
            {
                "code": "config_weight_update_not_false",
                "message": "Micro-study config must preserve weight_update=false.",
                "weight_update": config.get("weight_update"),
            }
        )

    run_config = manifest.get("run_config")
    if not isinstance(run_config, dict):
        blockers.append({"code": "missing_run_config", "message": "Manifest is missing run_config provenance."})
        return
    if run_config.get("schema_version") != config.get("schema_version"):
        blockers.append(
            {
                "code": "run_config_schema_mismatch",
                "message": "Manifest run_config schema does not match the supplied config.",
                "manifest": run_config.get("schema_version"),
                "config": config.get("schema_version"),
            }
        )
    if run_config.get("purpose") != config.get("purpose"):
        blockers.append(
            {
                "code": "run_config_purpose_mismatch",
                "message": "Manifest run_config purpose does not match the supplied config.",
            }
        )
    config_file = run_config.get("config_file")
    if not isinstance(config_file, str) or not config_file:
        blockers.append({"code": "missing_run_config_file", "message": "Manifest run_config is missing config_file."})

    if manifest.get("micro_study") != config.get("micro_study"):
        blockers.append(
            {
                "code": "micro_study_config_mismatch",
                "message": "Manifest micro_study block does not match the supplied config.",
            }
        )
    if manifest.get("promotion_rule") != config.get("promotion_rule"):
        blockers.append(
            {
                "code": "promotion_rule_mismatch",
                "message": "Manifest promotion_rule does not match the supplied config.",
            }
        )


def check_config_file_path(manifest: dict[str, Any], config_path: Path, blockers: list[dict[str, Any]]) -> None:
    run_config = manifest.get("run_config")
    if not isinstance(run_config, dict):
        return
    config_file = run_config.get("config_file")
    if not isinstance(config_file, str) or not config_file:
        return
    manifest_config_path = Path(config_file)
    if not manifest_config_path.is_absolute():
        manifest_config_path = Path.cwd() / manifest_config_path
    try:
        same_file = manifest_config_path.resolve() == config_path.resolve()
    except OSError:
        same_file = False
    if not same_file:
        blockers.append(
            {
                "code": "run_config_file_mismatch",
                "message": "Manifest run_config.config_file does not match the supplied config path.",
                "manifest_config_file": config_file,
                "supplied_config": str(config_path),
            }
        )


def apd_manifest_eval_entry(manifest: dict[str, Any], blockers: list[dict[str, Any]]) -> dict[str, Any] | None:
    evals = manifest.get("evals")
    if not isinstance(evals, list):
        blockers.append({"code": "invalid_manifest_evals", "message": "Manifest evals must be a list."})
        return None
    matching = [entry for entry in evals if isinstance(entry, dict) and entry.get("name") == "anti_pseudo_depth_v0"]
    if len(matching) != 1:
        blockers.append(
            {
                "code": "missing_apd_manifest_eval",
                "message": "Manifest must contain exactly one Anti-Pseudo-Depth eval entry.",
                "matches": len(matching),
            }
        )
        return None
    return matching[0]


def find_apd_manifest_eval_entry(manifest: dict[str, Any]) -> dict[str, Any] | None:
    evals = manifest.get("evals")
    if not isinstance(evals, list):
        return None
    matching = [entry for entry in evals if isinstance(entry, dict) and entry.get("name") == "anti_pseudo_depth_v0"]
    if len(matching) != 1:
        return None
    return matching[0]


def check_manifest_eval_files(manifest: dict[str, Any], run_dir: Path, blockers: list[dict[str, Any]]) -> None:
    eval_entry = apd_manifest_eval_entry(manifest, blockers)
    if eval_entry is None:
        return

    eval_file = eval_entry.get("eval_file")
    if not isinstance(eval_file, str) or not eval_file:
        blockers.append(
            {
                "code": "missing_manifest_eval_file",
                "message": "Manifest Anti-Pseudo-Depth eval entry is missing eval_file.",
            }
        )
    elif existing_manifest_path(eval_file, run_dir) is None:
        blockers.append(
            {
                "code": "missing_manifest_eval_file",
                "message": "Manifest Anti-Pseudo-Depth eval_file does not exist.",
                "path": eval_file,
                "checked_paths": [str(candidate) for candidate in path_candidates(eval_file, run_dir)],
            }
        )

    for group_name, required_keys in REQUIRED_MANIFEST_EVAL_FILES.items():
        group = eval_entry.get(group_name)
        if not isinstance(group, dict):
            blockers.append(
                {
                    "code": "missing_manifest_artifact_group",
                    "message": "Manifest eval entry is missing an artifact path group.",
                    "eval_name": "anti_pseudo_depth_v0",
                    "group": group_name,
                }
            )
            continue
        for key in required_keys:
            value = group.get(key)
            if not isinstance(value, str) or not value:
                blockers.append(
                    {
                        "code": "missing_manifest_artifact_reference",
                        "message": "Manifest eval entry is missing a required artifact path.",
                        "eval_name": "anti_pseudo_depth_v0",
                        "group": group_name,
                        "artifact": key,
                    }
                )
                continue
            if existing_manifest_path(value, run_dir) is None:
                blockers.append(
                    {
                        "code": "missing_manifest_artifact_file",
                        "message": "A manifest-referenced APD artifact file is missing.",
                        "eval_name": "anti_pseudo_depth_v0",
                        "group": group_name,
                        "artifact": key,
                        "path": value,
                        "checked_paths": [str(candidate) for candidate in path_candidates(value, run_dir)],
                    }
                )


def message_content(row: dict[str, Any], role: str) -> str:
    messages = row.get("messages")
    if not isinstance(messages, list):
        return ""
    for message in messages:
        if isinstance(message, dict) and message.get("role") == role and isinstance(message.get("content"), str):
            return message["content"]
    return ""


def missing_markers(text: str, markers: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [marker for marker in markers if marker not in lowered]


def present_markers(text: str, markers: tuple[str, ...]) -> list[str]:
    lowered = text.lower()
    return [marker for marker in markers if marker in lowered]


def check_hidden_schema_tokens(rows: list[dict[str, Any]], artifact: str, blockers: list[dict[str, Any]]) -> None:
    for index, row in enumerate(rows, start=1):
        row_id = row.get("id", f"row_{index}")
        messages = row.get("messages")
        if not isinstance(messages, list):
            blockers.append(
                {
                    "code": "prompt_contract_invalid_messages",
                    "message": "Provider-bound prompt batch row must include messages.",
                    "artifact": artifact,
                    "id": row_id,
                }
            )
            continue
        for message_index, message in enumerate(messages, start=1):
            if not isinstance(message, dict):
                blockers.append(
                    {
                        "code": "prompt_contract_invalid_message",
                        "message": "Provider-bound prompt message must be an object.",
                        "artifact": artifact,
                        "id": row_id,
                        "message_index": message_index,
                    }
                )
                continue
            content = message.get("content")
            if not isinstance(content, str):
                blockers.append(
                    {
                        "code": "prompt_contract_invalid_message_content",
                        "message": "Provider-bound prompt message must include string content.",
                        "artifact": artifact,
                        "id": row_id,
                        "message_index": message_index,
                    }
                )
                continue
            hits = [token for token in HIDDEN_SCHEMA_TOKENS if token in content]
            if hits:
                blockers.append(
                    {
                        "code": "prompt_contract_hidden_schema_token",
                        "message": "Current provider-bound prompt messages must not expose hidden eval schema tokens.",
                        "artifact": artifact,
                        "id": row_id,
                        "message_index": message_index,
                        "tokens": hits,
                    }
                )


def check_generation_prompt_contract(
    *,
    rows: list[dict[str, Any]],
    artifact: str,
    expected_arm: str,
    required_markers: tuple[str, ...],
    disallowed_markers: tuple[str, ...],
    blockers: list[dict[str, Any]],
) -> None:
    check_hidden_schema_tokens(rows, artifact, blockers)
    if len(rows) != EXPECTED_APD_ITEM_COUNT:
        blockers.append(
            {
                "code": "arm_prompt_contract_wrong_count",
                "message": "A0/A2 generation prompt batches must contain exactly 20 APD rows.",
                "arm": expected_arm,
                "rows": len(rows),
            }
        )
    for index, row in enumerate(rows, start=1):
        row_id = row.get("id", f"row_{index}")
        if row.get("arm") != expected_arm:
            blockers.append(
                {
                    "code": "arm_prompt_contract_wrong_arm",
                    "message": "Generation prompt row has the wrong arm label.",
                    "expected_arm": expected_arm,
                    "actual_arm": row.get("arm"),
                    "id": row_id,
                }
            )
        system = message_content(row, "system")
        missing = missing_markers(system, required_markers)
        if missing:
            blockers.append(
                {
                    "code": "arm_prompt_contract_missing_marker",
                    "message": "Generation prompt is missing required arm-definition language.",
                    "arm": expected_arm,
                    "id": row_id,
                    "missing_markers": missing,
                }
            )
        present = present_markers(system, disallowed_markers)
        if present:
            blockers.append(
                {
                    "code": "arm_prompt_contract_disallowed_marker",
                    "message": "A0 prompt includes scaffold-specific language.",
                    "arm": expected_arm,
                    "id": row_id,
                    "disallowed_markers": present,
                }
            )


def check_a3_verifier_contract(rows: list[dict[str, Any]], blockers: list[dict[str, Any]]) -> None:
    check_hidden_schema_tokens(rows, "a3_judge_batch", blockers)
    if len(rows) != EXPECTED_APD_ITEM_COUNT:
        blockers.append(
            {
                "code": "a3_verifier_contract_wrong_count",
                "message": "A3 verifier prompt batch must contain exactly 20 APD rows.",
                "rows": len(rows),
            }
        )
    for index, row in enumerate(rows, start=1):
        row_id = row.get("id", f"row_{index}")
        combined = f"{message_content(row, 'system')}\n{message_content(row, 'user')}"
        missing = missing_markers(combined, A3_VERIFIER_REQUIRED_MARKERS)
        if missing:
            blockers.append(
                {
                    "code": "a3_verifier_contract_missing_marker",
                    "message": "A3 prompt is missing required verifier-selection language.",
                    "id": row_id,
                    "missing_markers": missing,
                }
            )


def check_a3_key_contract(rows: list[dict[str, Any]], blockers: list[dict[str, Any]]) -> None:
    if len(rows) != EXPECTED_APD_ITEM_COUNT:
        blockers.append(
            {
                "code": "a3_key_contract_wrong_count",
                "message": "A3 key must contain exactly 20 APD rows.",
                "rows": len(rows),
            }
        )
    for index, row in enumerate(rows, start=1):
        row_id = row.get("id", f"row_{index}")
        option_map = row.get("option_map")
        if not isinstance(option_map, dict) or set(option_map) != {"answer_1", "answer_2"}:
            blockers.append(
                {
                    "code": "a3_key_contract_invalid_option_map",
                    "message": "A3 key option_map must contain answer_1 and answer_2.",
                    "id": row_id,
                }
            )
            continue
        if set(option_map.values()) != VALID_CANDIDATES:
            blockers.append(
                {
                    "code": "a3_key_contract_invalid_candidates",
                    "message": "A3 key option_map values must be candidate_a and candidate_b.",
                    "id": row_id,
                    "option_map": option_map,
                }
            )
        if row.get("gold_answer") not in {"answer_1", "answer_2"} or row.get("gold_candidate") not in VALID_CANDIDATES:
            blockers.append(
                {
                    "code": "a3_key_contract_invalid_gold",
                    "message": "A3 key must preserve gold answer and gold candidate labels.",
                    "id": row_id,
                }
            )


def check_apd_arm_prompt_contracts(manifest: dict[str, Any], run_dir: Path, blockers: list[dict[str, Any]]) -> None:
    eval_entry = find_apd_manifest_eval_entry(manifest)
    if eval_entry is None:
        return
    artifacts = eval_entry.get("artifacts")
    if not isinstance(artifacts, dict):
        return
    artifact_specs = (
        ("a0_generation_batch", "a0", A0_SYSTEM_REQUIRED_MARKERS, A0_SYSTEM_DISALLOWED_MARKERS),
        ("a2_generation_batch", "a2", A2_SYSTEM_REQUIRED_MARKERS, ()),
    )
    for key, arm, required_markers, disallowed_markers in artifact_specs:
        value = artifacts.get(key)
        if not isinstance(value, str) or not value:
            continue
        path = existing_manifest_path(value, run_dir)
        if path is None:
            continue
        check_generation_prompt_contract(
            rows=read_jsonl(path),
            artifact=key,
            expected_arm=arm,
            required_markers=required_markers,
            disallowed_markers=disallowed_markers,
            blockers=blockers,
        )
    a3_batch_value = artifacts.get("a3_judge_batch")
    if isinstance(a3_batch_value, str) and a3_batch_value:
        a3_batch_path = existing_manifest_path(a3_batch_value, run_dir)
        if a3_batch_path is not None:
            check_a3_verifier_contract(read_jsonl(a3_batch_path), blockers)
    a3_key_value = artifacts.get("a3_judge_key")
    if isinstance(a3_key_value, str) and a3_key_value:
        a3_key_path = existing_manifest_path(a3_key_value, run_dir)
        if a3_key_path is not None:
            check_a3_key_contract(read_jsonl(a3_key_path), blockers)


def expected_command_files_from_manifest(manifest: dict[str, Any], run_dir: Path) -> dict[str, Path]:
    eval_entry = find_apd_manifest_eval_entry(manifest)
    if eval_entry is None:
        return {}
    result: dict[str, Path] = {}
    groups = {
        "artifacts": ("a0_generation_batch", "a2_generation_batch", "a3_judge_batch"),
        "expected_outputs": ("a0_vs_reference_judge_batch", "a2_vs_reference_judge_batch"),
    }
    for group_name, keys in groups.items():
        group = eval_entry.get(group_name)
        if not isinstance(group, dict):
            continue
        for key in keys:
            value = group.get(key)
            if not isinstance(value, str) or not value:
                continue
            resolved = existing_manifest_path(value, run_dir)
            if resolved is not None:
                result[key] = resolved
    return result


def manifest_eval_item_ids(manifest: dict[str, Any], run_dir: Path, blockers: list[dict[str, Any]]) -> set[str] | None:
    eval_entry = apd_manifest_eval_entry(manifest, blockers)
    if eval_entry is None:
        return None
    eval_file = eval_entry.get("eval_file")
    if not isinstance(eval_file, str) or not eval_file:
        return None
    eval_path = existing_manifest_path(eval_file, run_dir)
    if eval_path is None:
        return None
    seen_ids: set[str] = set()
    for index, row in enumerate(read_jsonl(eval_path), start=1):
        item_id = row.get("id")
        if not isinstance(item_id, str) or not item_id:
            blockers.append(
                {
                    "code": "eval_seed_missing_id",
                    "message": "Manifest eval seed row is missing a string id.",
                    "row": index,
                }
            )
            continue
        if item_id in seen_ids:
            blockers.append(
                {
                    "code": "duplicate_eval_seed_id",
                    "message": "Manifest eval seed contains duplicate ids.",
                    "item_id": item_id,
                }
            )
        seen_ids.add(item_id)
    if len(seen_ids) != 20:
        blockers.append(
            {
                "code": "eval_seed_wrong_count",
                "message": "Manifest eval seed must contain exactly 20 unique item ids.",
                "items": len(seen_ids),
            }
        )
    return seen_ids


def check_manifest(
    manifest: dict[str, Any],
    blockers: list[dict[str, Any]],
    require_real_model: bool,
    run_dir: Path,
) -> None:
    if manifest.get("schema_version") != "no_weight_baseline_manifest_v0":
        blockers.append({"code": "invalid_manifest_schema", "message": "Manifest schema is invalid."})
    model = manifest.get("model")
    if not isinstance(model, dict):
        blockers.append({"code": "missing_model_metadata", "message": "Manifest model metadata is missing."})
        return
    if model.get("weight_update") is not False:
        blockers.append(
            {
                "code": "weight_update_not_false",
                "message": "The micro-study must be a no-weight run.",
                "weight_update": model.get("weight_update"),
            }
        )
    check_model_backend(model, blockers, artifact="manifest")
    check_model_evidence_grade(model, blockers, artifact="manifest", require_real_model=require_real_model)
    if require_real_model and any(marker in model_text(model) for marker in MOCK_MODEL_MARKERS):
        blockers.append(
            {
                "code": "mock_model_not_evidence",
                "message": "Mock, smoke, fixture, dummy, or test-only model outputs are not evidence.",
                "model": model,
            }
        )
    check_manifest_eval_files(manifest, run_dir, blockers)
    check_apd_arm_prompt_contracts(manifest, run_dir, blockers)


def complete_eval_reports(report: dict[str, Any], blockers: list[dict[str, Any]]) -> None:
    evals = report.get("evals")
    if not isinstance(evals, list) or len(evals) != 1 or not isinstance(evals[0], dict):
        blockers.append(
            {
                "code": "invalid_eval_count",
                "message": "The first micro-study package must contain exactly one eval report.",
            }
        )
        return

    eval_report = evals[0]
    if eval_report.get("name") != "anti_pseudo_depth_v0":
        blockers.append(
            {
                "code": "wrong_eval_name",
                "message": "The first micro-study package must be Anti-Pseudo-Depth v0.",
                "eval_name": eval_report.get("name"),
            }
        )
    if eval_report.get("items") != 20:
        blockers.append(
            {
                "code": "wrong_item_count",
                "message": "The first micro-study package must contain 20 items.",
                "items": eval_report.get("items"),
            }
        )

    pairwise = eval_report.get("pairwise")
    if not isinstance(pairwise, dict) or pairwise.get("status") != "complete":
        blockers.append(
            {
                "code": "incomplete_a3_pairwise",
                "message": "A3 fixed-candidate predictions must be complete.",
            }
        )

    comparisons = eval_report.get("generated_comparisons")
    if not isinstance(comparisons, list):
        blockers.append(
            {
                "code": "missing_generated_comparisons",
                "message": "A0/A2 generated-vs-reference comparisons are missing.",
            }
        )
        return
    by_arm = {entry.get("arm"): entry for entry in comparisons if isinstance(entry, dict)}
    for arm in ("a0", "a2"):
        entry = by_arm.get(arm)
        if not isinstance(entry, dict) or entry.get("status") != "complete":
            blockers.append(
                {
                    "code": "incomplete_generated_comparison",
                    "message": "Generated-vs-reference comparison is incomplete.",
                    "arm": arm,
                }
            )


def require_metric(
    entry: dict[str, Any],
    field: str,
    blockers: list[dict[str, Any]],
    *,
    arm: str,
) -> Any:
    value = entry.get(field)
    if isinstance(value, bool) or not isinstance(value, int | float):
        blockers.append(
            {
                "code": "missing_comparison_metric",
                "message": "Comparison summary requires numeric A0/A2/A3 metrics.",
                "arm": arm,
                "field": field,
                "value": value,
            }
        )
        return None
    return value


def summarize_comparison(report: dict[str, Any] | None, blockers: list[dict[str, Any]]) -> dict[str, Any] | None:
    if report is None:
        return None
    evals = report.get("evals")
    if not isinstance(evals, list) or len(evals) != 1 or not isinstance(evals[0], dict):
        return None
    eval_report = evals[0]
    if eval_report.get("name") != "anti_pseudo_depth_v0":
        return None

    summary: dict[str, Any] = {
        "eval_name": "anti_pseudo_depth_v0",
        "items": eval_report.get("items"),
        "arms": {},
    }

    comparisons = eval_report.get("generated_comparisons")
    if isinstance(comparisons, list):
        by_arm = {entry.get("arm"): entry for entry in comparisons if isinstance(entry, dict)}
        for arm in ("a0", "a2"):
            entry = by_arm.get(arm)
            if not isinstance(entry, dict):
                continue
            wins = entry.get("wins") if isinstance(entry.get("wins"), dict) else {}
            if not wins:
                blockers.append(
                    {
                        "code": "missing_comparison_metric",
                        "message": "Comparison summary requires A0/A2 generated-vs-reference win counts.",
                        "arm": arm.upper(),
                        "field": "wins",
                    }
                )
            summary["arms"][arm.upper()] = {
                "comparison": "generated_vs_reference",
                "status": entry.get("status"),
                "scored_items": require_metric(entry, "scored_items", blockers, arm=arm.upper()),
                "generated_wins": int(wins.get("generated", 0)) if isinstance(wins.get("generated", 0), int) else wins.get("generated"),
                "reference_wins": int(wins.get("reference", 0)) if isinstance(wins.get("reference", 0), int) else wins.get("reference"),
                "generated_win_rate": require_metric(entry, "generated_win_rate", blockers, arm=arm.upper()),
                "reference_win_rate": require_metric(entry, "reference_win_rate", blockers, arm=arm.upper()),
            }

    pairwise = eval_report.get("pairwise")
    if isinstance(pairwise, dict):
        summary["arms"]["A3"] = {
            "comparison": "fixed_candidate_selection",
            "status": pairwise.get("status"),
            "scored_items": require_metric(pairwise, "scored_items", blockers, arm="A3"),
            "correct": require_metric(pairwise, "correct", blockers, arm="A3"),
            "accuracy": require_metric(pairwise, "accuracy", blockers, arm="A3"),
            "error_rate": require_metric(pairwise, "error_rate", blockers, arm="A3"),
        }

    return summary


def check_report(report: dict[str, Any], blockers: list[dict[str, Any]], require_real_model: bool) -> None:
    if report.get("schema_version") != "no_weight_baseline_report_v0":
        blockers.append({"code": "invalid_report_schema", "message": "Report schema is invalid."})
    model = report.get("model")
    if isinstance(model, dict) and model.get("weight_update") is not False:
        blockers.append({"code": "report_weight_update_not_false", "message": "Report is not no-weight."})
    check_model_backend(model, blockers, artifact="report")
    check_model_evidence_grade(model, blockers, artifact="report", require_real_model=require_real_model)
    if require_real_model and any(marker in model_text(model) for marker in MOCK_MODEL_MARKERS):
        blockers.append(
            {
                "code": "mock_report_not_evidence",
                "message": "Report model metadata still describes a mock or smoke run.",
                "model": model,
            }
        )
    notes = report.get("notes")
    if require_real_model and isinstance(notes, str) and "no model inference" in notes.lower():
        blockers.append(
            {
                "code": "materialization_only_report",
                "message": "Report notes say model inference has not been run.",
            }
        )
    complete_eval_reports(report, blockers)


def check_prompt_contract(report: dict[str, Any], blockers: list[dict[str, Any]]) -> None:
    if report.get("schema_version") != "prompt_contract_report_v0" or report.get("status") != "pass":
        blockers.append(
            {
                "code": "prompt_contract_not_passing",
                "message": "Prompt contract report must exist and pass.",
                "status": report.get("status"),
            }
        )


def markdown_field(lines: list[str], prefix: str) -> str | None:
    for line in lines:
        if line.startswith(prefix):
            return line[len(prefix) :].strip()
    return None


def unquote_markdown_code(value: str) -> str:
    value = value.strip()
    if value.startswith("`") and value.endswith("`") and len(value) >= 2:
        return value[1:-1]
    return value


def path_points_to(value: str, expected: Path, run_dir: Path) -> bool:
    value_path = unquote_markdown_code(value)
    for candidate in path_candidates(value_path, run_dir):
        try:
            if candidate.resolve() == expected.resolve():
                return True
        except OSError:
            continue
    return False


def check_study_record_links(
    record_path: Path,
    report: dict[str, Any],
    report_path: Path,
    manifest_path: Path,
    run_dir: Path,
    blockers: list[dict[str, Any]],
) -> None:
    lines = record_path.read_text(encoding="utf-8").splitlines()
    run_id = report.get("run_id")
    record_run_id = markdown_field(lines, "Run id:")
    if isinstance(run_id, str) and run_id:
        if record_run_id != run_id:
            blockers.append(
                {
                    "code": "stale_study_record_run_id",
                    "message": "Study record run id does not match report.json.",
                    "study_record": record_run_id,
                    "report": run_id,
                }
            )

    evals = report.get("evals")
    if isinstance(evals, list) and len(evals) == 1 and isinstance(evals[0], dict):
        items = evals[0].get("items")
        record_item_count = markdown_field(lines, "Item count:")
        if isinstance(items, int) and record_item_count != str(items):
            blockers.append(
                {
                    "code": "stale_study_record_item_count",
                    "message": "Study record item count does not match report.json.",
                    "study_record": record_item_count,
                    "report": items,
                }
            )

    record_report = markdown_field(lines, "- Report:")
    if record_report is None or not path_points_to(record_report, report_path, run_dir):
        blockers.append(
            {
                "code": "stale_study_record_report_link",
                "message": "Study record Report link does not point to this run's report.json.",
                "study_record": record_report,
                "report": str(report_path),
            }
        )
    record_manifest = markdown_field(lines, "- Manifest:")
    if record_manifest is None or not path_points_to(record_manifest, manifest_path, run_dir):
        blockers.append(
            {
                "code": "stale_study_record_manifest_link",
                "message": "Study record Manifest link does not point to this run's manifest.json.",
                "study_record": record_manifest,
                "manifest": str(manifest_path),
            }
        )


def check_item_results(
    rows: list[dict[str, Any]],
    blockers: list[dict[str, Any]],
    expected_item_ids: set[str] | None = None,
) -> None:
    if len(rows) != 20:
        blockers.append(
            {
                "code": "item_results_wrong_count",
                "message": "Item-level results must contain exactly 20 rows.",
                "rows": len(rows),
            }
        )
    seen_ids: set[str] = set()
    for index, row in enumerate(rows, start=1):
        item_id = row.get("item_id")
        if not isinstance(item_id, str) or not item_id:
            blockers.append({"code": "item_result_missing_id", "message": "Item result row is missing item_id.", "row": index})
            continue
        if item_id in seen_ids:
            blockers.append({"code": "duplicate_item_result", "message": "Duplicate item result row.", "item_id": item_id})
        seen_ids.add(item_id)
        if row.get("schema_version") != "micro_study_item_result_v0":
            blockers.append({"code": "invalid_item_result_schema", "message": "Item result schema is invalid.", "item_id": item_id})
        arms = row.get("arms")
        if not isinstance(arms, dict):
            blockers.append({"code": "item_result_missing_arms", "message": "Item result row has no arms object.", "item_id": item_id})
            continue
        for arm in ("A0", "A2", "A3"):
            if arm not in arms:
                blockers.append({"code": "item_result_missing_arm", "message": "Item result row is missing an arm.", "item_id": item_id, "arm": arm})
        for arm in ("A0", "A2"):
            check_generated_item_arm(arms.get(arm), blockers, item_id, arm)
        check_a3_item_arm(arms.get("A3"), blockers, item_id)
    if expected_item_ids is not None and seen_ids != expected_item_ids:
        missing_ids = sorted(expected_item_ids - seen_ids)
        extra_ids = sorted(seen_ids - expected_item_ids)
        blockers.append(
            {
                "code": "item_results_eval_seed_mismatch",
                "message": "Item-level results must match the manifest eval seed ids.",
                "missing_ids": missing_ids[:10],
                "extra_ids": extra_ids[:10],
            }
        )


def check_generated_item_arm(arm_result: Any, blockers: list[dict[str, Any]], item_id: str, arm: str) -> None:
    if not isinstance(arm_result, dict):
        return
    if arm_result.get("comparison") != "generated_vs_reference":
        blockers.append(
            {
                "code": "invalid_item_result_arm",
                "message": "A0/A2 item arm must be a generated-vs-reference comparison.",
                "item_id": item_id,
                "arm": arm,
            }
        )
    if arm_result.get("winner") not in VALID_REFERENCE_WINNERS:
        blockers.append(
            {
                "code": "invalid_item_result_winner",
                "message": "A0/A2 item arm winner must be generated or reference.",
                "item_id": item_id,
                "arm": arm,
                "winner": arm_result.get("winner"),
            }
        )
    if not isinstance(arm_result.get("generated_preferred"), bool):
        blockers.append(
            {
                "code": "invalid_item_result_boolean",
                "message": "A0/A2 item arm must include generated_preferred as a boolean.",
                "item_id": item_id,
                "arm": arm,
            }
        )
    if not isinstance(arm_result.get("needs_review"), bool):
        blockers.append(
            {
                "code": "invalid_item_result_boolean",
                "message": "A0/A2 item arm must include needs_review as a boolean.",
                "item_id": item_id,
                "arm": arm,
            }
        )
    if not isinstance(arm_result.get("generated_answer"), str) or not arm_result["generated_answer"]:
        blockers.append(
            {
                "code": "missing_item_result_answer",
                "message": "A0/A2 item arm must include the generated answer text.",
                "item_id": item_id,
                "arm": arm,
            }
        )


def check_a3_item_arm(arm_result: Any, blockers: list[dict[str, Any]], item_id: str) -> None:
    if not isinstance(arm_result, dict):
        return
    if arm_result.get("comparison") != "fixed_candidate_selection":
        blockers.append(
            {
                "code": "invalid_item_result_arm",
                "message": "A3 item arm must be a fixed-candidate selection comparison.",
                "item_id": item_id,
                "arm": "A3",
            }
        )
    if arm_result.get("predicted_candidate") not in VALID_CANDIDATES:
        blockers.append(
            {
                "code": "invalid_item_result_candidate",
                "message": "A3 item arm predicted candidate must be candidate_a or candidate_b.",
                "item_id": item_id,
                "arm": "A3",
                "predicted_candidate": arm_result.get("predicted_candidate"),
            }
        )
    if not isinstance(arm_result.get("correct"), bool):
        blockers.append(
            {
                "code": "invalid_item_result_boolean",
                "message": "A3 item arm must include correct as a boolean.",
                "item_id": item_id,
                "arm": "A3",
            }
        )
    if not isinstance(arm_result.get("needs_review"), bool):
        blockers.append(
            {
                "code": "invalid_item_result_boolean",
                "message": "A3 item arm must include needs_review as a boolean.",
                "item_id": item_id,
                "arm": "A3",
            }
        )
    if not isinstance(arm_result.get("selected_answer"), str) or not arm_result["selected_answer"]:
        blockers.append(
            {
                "code": "missing_item_result_answer",
                "message": "A3 item arm must include the selected answer text.",
                "item_id": item_id,
                "arm": "A3",
            }
        )


def incomplete_review_value(value: Any) -> bool:
    return not isinstance(value, str) or value.strip() in {"", "TODO", "TBD"}


def parse_review_sheet(path: Path) -> dict[str, dict[str, str]]:
    sections: dict[str, list[str]] = {}
    current_id: str | None = None
    current_lines: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            if current_id is not None:
                sections[current_id] = current_lines
            current_id = line[3:].strip()
            current_lines = []
        elif current_id is not None:
            current_lines.append(line)
    if current_id is not None:
        sections[current_id] = current_lines

    reviews: dict[str, dict[str, str]] = {}
    field_prefixes = {
        "failure_code": "Failure code:",
        "rationale": "Rationale:",
        "next_edit": "Next edit:",
    }
    for review_id, lines in sections.items():
        review: dict[str, str] = {}
        for field, prefix in field_prefixes.items():
            for line in lines:
                if line.startswith(prefix):
                    review[field] = line[len(prefix) :].strip()
                    break
            if field not in review:
                raise ValueError(f"{path}: {review_id}: missing {prefix}")
        reviews[review_id] = review
    return reviews


def check_review_queue(rows: list[dict[str, Any]], blockers: list[dict[str, Any]]) -> dict[str, Any]:
    seen_ids: set[str] = set()
    failure_code_counts: Counter[str] = Counter()
    arm_counts: Counter[str] = Counter()
    for index, row in enumerate(rows, start=1):
        row_id = row.get("id")
        if not isinstance(row_id, str) or not row_id:
            blockers.append({"code": "review_queue_missing_id", "message": "Review queue row is missing id.", "row": index})
            row_id = f"<missing:{index}>"
        if row_id in seen_ids:
            blockers.append({"code": "duplicate_review_queue_id", "message": "Review queue row id is duplicated.", "id": row_id})
        seen_ids.add(row_id)
        if row.get("schema_version") != "micro_study_review_item_v0":
            blockers.append(
                {
                    "code": "invalid_review_queue_schema",
                    "message": "Review queue row schema is invalid.",
                    "id": row_id,
                }
            )
        arm = row.get("arm")
        if not isinstance(arm, str) or not arm:
            blockers.append({"code": "review_queue_missing_arm", "message": "Review queue row is missing arm.", "id": row_id})
            arm = "unknown"
        arm_counts[arm] += 1
        review = row.get("review")
        if not isinstance(review, dict):
            blockers.append({"code": "review_queue_missing_review", "message": "Review queue row is missing review object.", "id": row_id})
            continue
        failure_code = review.get("failure_code")
        if incomplete_review_value(failure_code):
            blockers.append({"code": "review_queue_incomplete_review", "message": "Review queue failure code is incomplete.", "id": row_id})
            failure_code = "TODO"
        if incomplete_review_value(review.get("rationale")):
            blockers.append({"code": "review_queue_incomplete_review", "message": "Review queue rationale is incomplete.", "id": row_id})
        if incomplete_review_value(review.get("next_edit")):
            blockers.append({"code": "review_queue_incomplete_review", "message": "Review queue next edit is incomplete.", "id": row_id})
        failure_code_counts[str(failure_code)] += 1
    return {
        "reviewed_misses": len(rows),
        "failure_code_counts": dict(sorted(failure_code_counts.items())),
        "arm_counts": dict(sorted(arm_counts.items())),
    }


def check_review_sheet(path: Path, review_rows: list[dict[str, Any]], blockers: list[dict[str, Any]]) -> None:
    reviews = parse_review_sheet(path)
    queue_ids = {
        row["id"]
        for row in review_rows
        if isinstance(row.get("id"), str) and row.get("id")
    }
    sheet_ids = set(reviews)
    missing_ids = sorted(queue_ids - sheet_ids)
    extra_ids = sorted(sheet_ids - queue_ids)
    if missing_ids:
        blockers.append(
            {
                "code": "review_sheet_missing_rows",
                "message": "Review sheet is missing review rows from the review queue.",
                "ids": missing_ids[:10],
            }
        )
    if extra_ids:
        blockers.append(
            {
                "code": "review_sheet_extra_rows",
                "message": "Review sheet contains rows that are not in the review queue.",
                "ids": extra_ids[:10],
            }
        )

    for row in review_rows:
        row_id = row.get("id")
        if not isinstance(row_id, str) or row_id not in reviews:
            continue
        queue_review = row.get("review")
        if not isinstance(queue_review, dict):
            continue
        sheet_review = reviews[row_id]
        for field in ("failure_code", "rationale", "next_edit"):
            sheet_value = sheet_review.get(field)
            if incomplete_review_value(sheet_value):
                blockers.append(
                    {
                        "code": "review_sheet_incomplete_review",
                        "message": "Review sheet contains an incomplete manual review field.",
                        "id": row_id,
                        "field": field,
                    }
                )
                continue
            queue_value = queue_review.get(field)
            if not isinstance(queue_value, str) or sheet_value.strip() != queue_value.strip():
                blockers.append(
                    {
                        "code": "stale_review_sheet",
                        "message": "Review sheet manual review field does not match the current review queue.",
                        "id": row_id,
                        "field": field,
                    }
                )


def check_miss_analysis(
    report: dict[str, Any],
    blockers: list[dict[str, Any]],
    review_summary: dict[str, Any] | None,
    taxonomy_path: Path | None,
    run_dir: Path,
) -> None:
    if report.get("schema_version") != "micro_study_miss_analysis_v0" or report.get("status") != "pass":
        blockers.append(
            {
                "code": "miss_analysis_not_passing",
                "message": "Miss analysis must exist and pass after manual review.",
                "status": report.get("status"),
                "blockers": report.get("blockers", []),
            }
        )
    if not isinstance(report.get("reviewed_misses"), int) or report.get("reviewed_misses", 0) <= 0:
        blockers.append(
            {
                "code": "miss_analysis_empty",
                "message": "Miss analysis must include reviewed miss rows.",
            }
        )
    if taxonomy_path is not None:
        if not taxonomy_path.exists():
            blockers.append(
                {
                    "code": "missing_taxonomy_file",
                    "message": "The supplied manual failure taxonomy file does not exist.",
                    "path": str(taxonomy_path),
                }
            )
        else:
            taxonomy_value = report.get("taxonomy")
            if not isinstance(taxonomy_value, str) or not taxonomy_value:
                blockers.append(
                    {
                        "code": "miss_analysis_missing_taxonomy",
                        "message": "Miss analysis must record the manual failure taxonomy file used for review.",
                    }
                )
            elif not path_points_to(taxonomy_value, taxonomy_path, run_dir):
                blockers.append(
                    {
                        "code": "miss_analysis_taxonomy_mismatch",
                        "message": "Miss analysis taxonomy does not match the supplied manual failure taxonomy.",
                        "miss_analysis_taxonomy": taxonomy_value,
                        "supplied_taxonomy": str(taxonomy_path),
                    }
                )
    if review_summary is None:
        return
    for field in ("reviewed_misses", "failure_code_counts", "arm_counts"):
        if report.get(field) != review_summary.get(field):
            blockers.append(
                {
                    "code": "stale_miss_analysis",
                    "message": "Miss analysis does not match the current review queue.",
                    "field": field,
                    "miss_analysis": report.get(field),
                    "review_queue": review_summary.get(field),
                }
            )


def check_study_readiness(
    readiness: dict[str, Any],
    blockers: list[dict[str, Any]],
    record_path: Path,
    config_path: Path | None = None,
) -> None:
    if readiness.get("schema_version") != "micro_study_record_readiness_v0" or readiness.get("status") != "ready":
        blockers.append(
            {
                "code": "study_record_not_ready",
                "message": "Study record readiness must be ready.",
                "status": readiness.get("status"),
                "blockers": readiness.get("blockers", []),
            }
        )
    record_sha256 = readiness.get("record_sha256")
    if not isinstance(record_sha256, str) or not record_sha256:
        blockers.append(
            {
                "code": "missing_study_record_hash",
                "message": "Study readiness must record the study-record.md SHA-256 hash.",
            }
        )
    elif record_path.exists() and record_sha256 != file_sha256(record_path):
        blockers.append(
            {
                "code": "stale_study_readiness",
                "message": "Study readiness was not generated from the current study-record.md.",
                "record_file": str(record_path),
            }
        )
    decision_policy = readiness.get("decision_policy")
    if not isinstance(decision_policy, dict):
        blockers.append(
            {
                "code": "missing_decision_policy_check",
                "message": "Study readiness must include config-aware decision policy validation.",
            }
        )
        return

    decision_category = decision_policy.get("decision_category")
    if not isinstance(decision_category, str) or not decision_category.strip() or "TODO" in decision_category:
        blockers.append(
            {
                "code": "incomplete_decision_policy",
                "message": "Study readiness must include an explicit completed decision category.",
                "decision_category": decision_category,
            }
        )
    decision_branch = decision_policy.get("decision_branch")
    if not isinstance(decision_branch, str) or not decision_branch.strip() or "TODO" in decision_branch:
        blockers.append(
            {
                "code": "incomplete_decision_policy",
                "message": "Study readiness must include an explicit completed next-branch decision.",
                "decision_branch": decision_branch,
            }
        )
    elif isinstance(decision_category, str) and decision_category.strip() and normalized(decision_branch) != normalized(decision_category):
        blockers.append(
            {
                "code": "decision_branch_mismatch",
                "message": "Study readiness next-branch decision must match the configured decision category.",
                "decision_category": decision_category,
                "decision_branch": decision_branch,
            }
        )

    for field in ("allowed_outcomes", "disallowed_outcomes"):
        value = decision_policy.get(field)
        if not isinstance(value, list) or not value or not all(isinstance(item, str) and item for item in value):
            blockers.append(
                {
                    "code": "incomplete_decision_policy",
                    "message": "Study readiness decision policy must include configured outcome lists.",
                    "field": field,
                }
            )

    missing_disallowed = decision_policy.get("missing_disallowed_outcomes")
    if not isinstance(missing_disallowed, list):
        blockers.append(
            {
                "code": "invalid_decision_policy_missing_disallowed",
                "message": "Study readiness decision policy must report missing disallowed outcomes as a list.",
            }
        )
    elif missing_disallowed:
        blockers.append(
            {
                "code": "study_readiness_missing_disallowed_outcomes",
                "message": "Study readiness says the decision record is missing configured disallowed outcomes.",
                "missing_disallowed_outcomes": missing_disallowed,
            }
        )

    if config_path is None:
        return
    policy_config_file = decision_policy.get("config_file")
    if not isinstance(policy_config_file, str) or not policy_config_file:
        blockers.append(
            {
                "code": "study_readiness_missing_config_file",
                "message": "Study readiness decision policy must record the config file used for validation.",
            }
        )
        return
    policy_config_path = Path(policy_config_file)
    if not policy_config_path.is_absolute():
        policy_config_path = Path.cwd() / policy_config_path
    try:
        same_file = policy_config_path.resolve() == config_path.resolve()
    except OSError:
        same_file = False
    if not same_file:
        blockers.append(
            {
                "code": "study_readiness_config_file_mismatch",
                "message": "Study readiness decision policy config_file does not match the supplied config path.",
                "study_readiness_config_file": policy_config_file,
                "supplied_config": str(config_path),
            }
        )


def summarize_decision(miss_analysis: dict[str, Any] | None, readiness: dict[str, Any] | None) -> dict[str, Any] | None:
    if miss_analysis is None and readiness is None:
        return None
    decision_policy = readiness.get("decision_policy") if isinstance(readiness, dict) else None
    if not isinstance(decision_policy, dict):
        decision_policy = {}
    summary: dict[str, Any] = {
        "decision_category": decision_policy.get("decision_category"),
        "decision_branch": decision_policy.get("decision_branch"),
    }
    if isinstance(miss_analysis, dict):
        summary.update(
            {
                "reviewed_misses": miss_analysis.get("reviewed_misses"),
                "failure_code_counts": miss_analysis.get("failure_code_counts"),
                "arm_counts": miss_analysis.get("arm_counts"),
            }
        )
    return summary


def command_mentions(row: dict[str, Any], value: str) -> bool:
    cmd = row.get("cmd")
    return isinstance(cmd, list) and any(value in str(part) for part in cmd)


def command_mode(row: dict[str, Any]) -> str | None:
    cmd = row.get("cmd")
    if not isinstance(cmd, list):
        return None
    for index, part in enumerate(cmd):
        if part == "--mode" and index + 1 < len(cmd):
            return str(cmd[index + 1])
    return None


def command_arg(row: dict[str, Any], flag: str) -> str | None:
    cmd = row.get("cmd")
    if not isinstance(cmd, list):
        return None
    for index, part in enumerate(cmd):
        if part == flag and index + 1 < len(cmd):
            return str(cmd[index + 1])
        prefix = f"{flag}="
        if isinstance(part, str) and part.startswith(prefix):
            return part[len(prefix) :]
    return None


def command_has_flag(row: dict[str, Any], flag: str) -> bool:
    cmd = row.get("cmd")
    return isinstance(cmd, list) and any(str(part) == flag for part in cmd)


def command_has_part(row: dict[str, Any], value: str) -> bool:
    cmd = row.get("cmd")
    return isinstance(cmd, list) and any(str(part) == value for part in cmd)


def command_arg_points_to(row: dict[str, Any], flag: str, expected: Path, run_dir: Path) -> bool:
    value = command_arg(row, flag)
    return isinstance(value, str) and path_points_to(value, expected, run_dir)


def check_transformers_command_models(
    rows: list[dict[str, Any]],
    blockers: list[dict[str, Any]],
    expected_generation_model: str | None,
    expected_judge_model: str | None,
) -> None:
    if expected_generation_model is None and expected_judge_model is None:
        return
    for index, row in enumerate(rows, start=1):
        if not command_mentions(row, "run_transformers_chat_batch.py"):
            continue
        mode = command_mode(row)
        if mode == "generation":
            expected_model = expected_generation_model
        elif mode == "judge":
            expected_model = expected_judge_model or expected_generation_model
        else:
            expected_model = None
        if expected_model is None:
            continue
        actual_model = command_arg(row, "--model")
        if not isinstance(actual_model, str) or not actual_model:
            blockers.append(
                {
                    "code": "missing_transformers_model_argument",
                    "message": "Transformers CUDA commands must record the model id used for generation or judging.",
                    "row": index,
                    "mode": mode,
                }
            )
        elif actual_model != expected_model:
            blockers.append(
                {
                    "code": "transformers_command_model_mismatch",
                    "message": "Transformers CUDA command model does not match manifest model metadata.",
                    "row": index,
                    "mode": mode,
                    "command_model": actual_model,
                    "manifest_model": expected_model,
                }
            )


def check_transformers_command_runtime_options(
    rows: list[dict[str, Any]],
    blockers: list[dict[str, Any]],
    expected_torch_dtype: str | None,
    expected_load_in_4bit: bool | None,
) -> None:
    if expected_torch_dtype is None and expected_load_in_4bit is None:
        return
    for index, row in enumerate(rows, start=1):
        if not command_mentions(row, "run_transformers_chat_batch.py"):
            continue
        mode = command_mode(row)
        if expected_torch_dtype is not None:
            actual_dtype = command_arg(row, "--torch-dtype")
            if not isinstance(actual_dtype, str) or not actual_dtype:
                blockers.append(
                    {
                        "code": "missing_transformers_dtype_argument",
                        "message": "Transformers CUDA commands must record the torch dtype used for generation or judging.",
                        "row": index,
                        "mode": mode,
                    }
                )
            elif actual_dtype != expected_torch_dtype:
                blockers.append(
                    {
                        "code": "transformers_command_dtype_mismatch",
                        "message": "Transformers CUDA command dtype does not match manifest runtime metadata.",
                        "row": index,
                        "mode": mode,
                        "command_torch_dtype": actual_dtype,
                        "manifest_torch_dtype": expected_torch_dtype,
                    }
                )
        if expected_load_in_4bit is not None:
            command_loads_4bit = command_has_flag(row, "--load-in-4bit")
            if command_loads_4bit != expected_load_in_4bit:
                blockers.append(
                    {
                        "code": "transformers_command_4bit_mismatch",
                        "message": "Transformers CUDA command 4-bit loading flag does not match manifest runtime metadata.",
                        "row": index,
                        "mode": mode,
                        "command_load_in_4bit": command_loads_4bit,
                        "manifest_load_in_4bit": expected_load_in_4bit,
                    }
                )


def check_cuda_command_sequence(
    rows: list[dict[str, Any]],
    blockers: list[dict[str, Any]],
    run_dir: Path,
    expected_generation_model: str | None,
    expected_judge_model: str | None,
    expected_torch_dtype: str | None,
    expected_load_in_4bit: bool | None,
    expected_command_files: dict[str, Path] | None = None,
) -> None:
    for script, code in REQUIRED_CUDA_COMMAND_SCRIPTS.items():
        if not any(command_mentions(row, script) for row in rows):
            blockers.append(
                {
                    "code": code,
                    "message": "Command provenance log is missing a required APD GPU micro-study command.",
                    "script": script,
                }
            )

    transformer_rows = [row for row in rows if command_mentions(row, "run_transformers_chat_batch.py")]
    generation_count = sum(1 for row in transformer_rows if command_mode(row) == "generation")
    judge_count = sum(1 for row in transformer_rows if command_mode(row) == "judge")
    if generation_count < 2:
        blockers.append(
            {
                "code": "missing_transformers_generation_commands",
                "message": "Command provenance log must include A0 and A2 Transformers CUDA generation commands.",
                "generation_commands": generation_count,
            }
        )
    if judge_count < 3:
        blockers.append(
            {
                "code": "missing_transformers_judge_commands",
                "message": "Command provenance log must include A0, A2, and A3 Transformers CUDA judge commands.",
                "judge_commands": judge_count,
            }
        )
    if expected_command_files is not None:
        expected_generation_batches = {
            "a0_generation_batch": expected_command_files.get("a0_generation_batch"),
            "a2_generation_batch": expected_command_files.get("a2_generation_batch"),
        }
        for artifact, expected_path in expected_generation_batches.items():
            if expected_path is None:
                continue
            if not any(
                command_mentions(row, "run_transformers_chat_batch.py")
                and command_mode(row) == "generation"
                and command_arg_points_to(row, "--batch-file", expected_path, run_dir)
                for row in transformer_rows
            ):
                blockers.append(
                    {
                        "code": "missing_transformers_batch_file_command",
                        "message": "Transformers generation commands must reference the current manifest batch file.",
                        "artifact": artifact,
                        "expected_path": str(expected_path),
                    }
                )
        expected_judge_batches = {
            "a0_vs_reference_judge_batch": expected_command_files.get("a0_vs_reference_judge_batch"),
            "a2_vs_reference_judge_batch": expected_command_files.get("a2_vs_reference_judge_batch"),
            "a3_judge_batch": expected_command_files.get("a3_judge_batch"),
        }
        for artifact, expected_path in expected_judge_batches.items():
            if expected_path is None:
                continue
            if not any(
                command_mentions(row, "run_transformers_chat_batch.py")
                and command_mode(row) == "judge"
                and command_arg_points_to(row, "--batch-file", expected_path, run_dir)
                for row in transformer_rows
            ):
                blockers.append(
                    {
                        "code": "missing_transformers_batch_file_command",
                        "message": "Transformers judge commands must reference the current manifest batch file.",
                        "artifact": artifact,
                        "expected_path": str(expected_path),
                    }
                )
    if not any(
        command_mentions(row, "micro_study_review_sheet.py") and command_has_part(row, "apply")
        for row in rows
    ):
        blockers.append(
            {
                "code": "missing_review_sheet_apply_command",
                "message": "Command provenance log must include the manual review-sheet apply command.",
            }
        )
    elif not any(
        command_mentions(row, "micro_study_review_sheet.py")
        and command_has_part(row, "apply")
        and row.get("returncode") == 0
        for row in rows
    ):
        blockers.append(
            {
                "code": "missing_successful_review_sheet_apply_command",
                "message": "Command provenance log must include a successful manual review-sheet apply command.",
            }
        )
    check_transformers_command_models(rows, blockers, expected_generation_model, expected_judge_model)
    check_transformers_command_runtime_options(rows, blockers, expected_torch_dtype, expected_load_in_4bit)


def check_command_log(
    path: Path,
    blockers: list[dict[str, Any]],
    run_dir: Path,
    require_cuda_sequence: bool,
    expected_generation_model: str | None = None,
    expected_judge_model: str | None = None,
    expected_torch_dtype: str | None = None,
    expected_load_in_4bit: bool | None = None,
    expected_command_files: dict[str, Path] | None = None,
) -> None:
    if not path.exists():
        blockers.append(
            {
                "code": "missing_command_log",
                "message": "Command provenance log is required for this evidence package.",
                "path": str(path),
            }
        )
        return
    rows = read_jsonl(path)
    if not rows:
        blockers.append({"code": "empty_command_log", "message": "Command provenance log is empty."})
        return
    for index, row in enumerate(rows, start=1):
        if not isinstance(row.get("cmd"), list) or not isinstance(row.get("returncode"), int):
            blockers.append(
                {
                    "code": "invalid_command_log_row",
                    "message": "Command log rows must include cmd and returncode.",
                    "row": index,
                }
            )
            continue
        accepted = row.get("accepted_returncodes")
        if accepted is None:
            accepted_returncodes = [0]
        elif isinstance(accepted, list) and all(isinstance(value, int) for value in accepted):
            accepted_returncodes = accepted
        else:
            blockers.append(
                {
                    "code": "invalid_command_log_row",
                    "message": "Command log accepted_returncodes must be a list of integers when present.",
                    "row": index,
                }
            )
            continue
        if row["returncode"] not in accepted_returncodes:
            blockers.append(
                {
                    "code": "command_log_failed_command",
                    "message": "Command provenance log contains a command whose return code was not accepted.",
                    "row": index,
                    "returncode": row["returncode"],
                    "accepted_returncodes": accepted_returncodes,
                }
            )
        backend = disallowed_backend(command_text(row))
        if backend is not None:
            blockers.append(
                {
                    "code": "disallowed_llm_operation_backend",
                    "message": "Command provenance must not use local Ollama for LLM operation testing.",
                    "row": index,
                    "backend": backend,
                }
            )
    if require_cuda_sequence:
        check_cuda_command_sequence(
            rows,
            blockers,
            run_dir,
            expected_generation_model,
            expected_judge_model,
            expected_torch_dtype,
            expected_load_in_4bit,
            expected_command_files,
        )


def command_log_summary(path: Path) -> dict[str, Any]:
    rows = read_jsonl(path)
    return {
        "path": str(path),
        "rows": len(rows),
        "sha256": file_sha256(path),
    }


def check_gpu_runtime(run_dir: Path, files: dict[str, str], blockers: list[dict[str, Any]]) -> None:
    runtime_path = run_dir / "runtime-report.json"
    runtime_check_path = run_dir / "runtime-check.json"
    smoke_path = run_dir / "cuda-smoke-report.json"
    files["runtime_report"] = str(runtime_path)
    files["runtime_check"] = str(runtime_check_path)
    files["cuda_smoke_report"] = str(smoke_path)

    if not runtime_path.exists():
        blockers.append(
            {
                "code": "missing_runtime_report",
                "message": "A Colab GPU runtime report is required for this evidence package.",
                "path": str(runtime_path),
            }
        )
    if not runtime_check_path.exists():
        blockers.append(
            {
                "code": "missing_runtime_check",
                "message": "A Colab runtime classification report is required for this evidence package.",
                "path": str(runtime_check_path),
            }
        )
    if not smoke_path.exists():
        blockers.append(
            {
                "code": "missing_cuda_smoke_report",
                "message": "A passing CUDA smoke report is required for this evidence package.",
                "path": str(smoke_path),
            }
        )
    if not runtime_path.exists() or not runtime_check_path.exists() or not smoke_path.exists():
        return

    runtime = read_json(runtime_path)
    runtime_check = read_json(runtime_check_path)
    smoke = read_json(smoke_path)
    if runtime.get("schema_version") != "colab_runtime_report_v0":
        blockers.append(
            {
                "code": "invalid_runtime_report_schema",
                "message": "Runtime report schema is invalid.",
                "schema_version": runtime.get("schema_version"),
            }
        )
    if runtime_check.get("schema_version") != "colab_runtime_check_report_v0":
        blockers.append(
            {
                "code": "invalid_runtime_check_schema",
                "message": "Runtime classification report schema is invalid.",
                "schema_version": runtime_check.get("schema_version"),
            }
        )
    if runtime_check.get("status") not in ACCEPTED_RUNTIME_CHECK_STATUSES:
        blockers.append(
            {
                "code": "runtime_check_not_gpu_capable",
                "message": "Runtime classification must be GPU-capable for APD evidence.",
                "status": runtime_check.get("status"),
            }
        )
    runtime_check_blockers = runtime_check.get("blockers")
    if isinstance(runtime_check_blockers, list) and runtime_check_blockers:
        blockers.append(
            {
                "code": "runtime_check_has_blockers",
                "message": "Runtime classification report still has blockers.",
                "blockers": runtime_check_blockers,
            }
        )
    torch_report = runtime.get("torch")
    if not isinstance(torch_report, dict) or torch_report.get("cuda_available") is not True:
        blockers.append(
            {
                "code": "runtime_cuda_not_available",
                "message": "Runtime report must show CUDA availability.",
            }
        )
    if not isinstance(torch_report, dict) or not isinstance(torch_report.get("gpu_name"), str) or not torch_report["gpu_name"]:
        blockers.append(
            {
                "code": "runtime_gpu_name_missing",
                "message": "Runtime report must include the CUDA GPU name.",
            }
        )

    if smoke.get("schema_version") != "colab_t4_cuda_smoke_v0":
        blockers.append(
            {
                "code": "invalid_cuda_smoke_schema",
                "message": "CUDA smoke report schema is invalid.",
                "schema_version": smoke.get("schema_version"),
            }
        )
    if smoke.get("status") != "pass":
        blockers.append(
            {
                "code": "cuda_smoke_not_passing",
                "message": "CUDA smoke report must pass.",
                "status": smoke.get("status"),
            }
        )


def check_manifest_runtime_metadata(runtime: dict[str, Any], run_dir: Path, blockers: list[dict[str, Any]]) -> None:
    if runtime.get("entrypoint") != "test.ipynb":
        blockers.append(
            {
                "code": "invalid_manifest_runtime_entrypoint",
                "message": "Strict GPU evidence packages must record test.ipynb as the runtime entrypoint.",
                "entrypoint": runtime.get("entrypoint"),
            }
        )
    if runtime.get("requires_cuda") is not True:
        blockers.append(
            {
                "code": "manifest_runtime_not_cuda_required",
                "message": "Strict GPU evidence packages must record requires_cuda=true.",
                "requires_cuda": runtime.get("requires_cuda"),
            }
        )
    torch_dtype = runtime.get("torch_dtype")
    if torch_dtype not in SUPPORTED_TORCH_DTYPES:
        blockers.append(
            {
                "code": "invalid_manifest_runtime_torch_dtype",
                "message": "Manifest runtime torch_dtype must be a supported run_transformers_chat_batch.py dtype.",
                "torch_dtype": torch_dtype,
            }
        )
    if not isinstance(runtime.get("load_in_4bit"), bool):
        blockers.append(
            {
                "code": "invalid_manifest_runtime_4bit_flag",
                "message": "Manifest runtime load_in_4bit must be a boolean.",
                "load_in_4bit": runtime.get("load_in_4bit"),
            }
        )
    if not isinstance(runtime.get("cuda_device"), str) or not runtime["cuda_device"].strip():
        blockers.append(
            {
                "code": "missing_manifest_runtime_cuda_device",
                "message": "Manifest runtime must record the CUDA device name used for the run.",
                "cuda_device": runtime.get("cuda_device"),
            }
        )

    expected_files = {
        "runtime_report_file": run_dir / "runtime-report.json",
        "runtime_check_file": run_dir / "runtime-check.json",
        "cuda_smoke_report_file": run_dir / "cuda-smoke-report.json",
    }
    for field, expected_path in expected_files.items():
        value = runtime.get(field)
        if not isinstance(value, str) or not value:
            blockers.append(
                {
                    "code": "missing_manifest_runtime_file_reference",
                    "message": "Manifest runtime metadata is missing a required artifact file reference.",
                    "field": field,
                }
            )
        elif not path_points_to(value, expected_path, run_dir):
            blockers.append(
                {
                    "code": "stale_manifest_runtime_file_reference",
                    "message": "Manifest runtime artifact reference does not point to this run directory's runtime artifact.",
                    "field": field,
                    "manifest_value": value,
                    "expected_path": str(expected_path),
                }
            )


def build_package_report(
    run_dir: Path,
    require_real_model: bool,
    require_command_log: bool,
    require_gpu_runtime: bool,
    config_path: Path | None = None,
    taxonomy_path: Path | None = None,
) -> dict[str, Any]:
    blockers: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    files = file_status(run_dir, blockers)
    command_log_report: dict[str, Any] | None = None
    decision_summary: dict[str, Any] | None = None
    comparison_summary: dict[str, Any] | None = None
    manifest: dict[str, Any] | None = None
    if config_path is not None:
        files["config"] = str(config_path)
    if taxonomy_path is not None:
        files["taxonomy"] = str(taxonomy_path)

    def existing(name: str) -> Path:
        return Path(files[name])

    try:
        manifest_model: dict[str, Any] | None = None
        manifest_runtime: dict[str, Any] | None = None
        review_summary: dict[str, Any] | None = None
        review_rows: list[dict[str, Any]] | None = None
        report: dict[str, Any] | None = None
        expected_item_ids: set[str] | None = None
        miss_analysis_report: dict[str, Any] | None = None
        study_readiness_report: dict[str, Any] | None = None
        expected_command_files: dict[str, Path] | None = None
        if existing("manifest").exists():
            manifest = read_json(existing("manifest"))
            check_manifest(manifest, blockers, require_real_model, run_dir)
            expected_command_files = expected_command_files_from_manifest(manifest, run_dir)
            if isinstance(manifest.get("model"), dict):
                manifest_model = manifest["model"]
            if isinstance(manifest.get("runtime"), dict):
                manifest_runtime = manifest["runtime"]
                if require_gpu_runtime:
                    check_manifest_runtime_metadata(manifest_runtime, run_dir, blockers)
            elif require_gpu_runtime:
                blockers.append(
                    {
                        "code": "missing_manifest_runtime_metadata",
                        "message": "Strict GPU evidence packages must record runtime metadata in manifest.json.",
                    }
                )
            expected_item_ids = manifest_eval_item_ids(manifest, run_dir, blockers)
            if config_path is not None:
                check_config_provenance(manifest, read_json(config_path), blockers)
                check_config_file_path(manifest, config_path, blockers)
        if existing("report").exists():
            report = read_json(existing("report"))
            check_report(report, blockers, require_real_model)
            comparison_summary = summarize_comparison(report, blockers)
        if existing("prompt_contract").exists():
            check_prompt_contract(read_json(existing("prompt_contract")), blockers)
        if existing("study_record").exists() and report is not None and existing("manifest").exists():
            check_study_record_links(
                existing("study_record"),
                report,
                existing("report"),
                existing("manifest"),
                run_dir,
                blockers,
            )
        if existing("item_results").exists():
            check_item_results(read_jsonl(existing("item_results")), blockers, expected_item_ids)
        if existing("review_queue").exists():
            review_rows = read_jsonl(existing("review_queue"))
            review_summary = check_review_queue(review_rows, blockers)
        if existing("review_sheet").exists() and review_rows is not None:
            check_review_sheet(existing("review_sheet"), review_rows, blockers)
        if existing("miss_analysis").exists():
            miss_analysis_report = read_json(existing("miss_analysis"))
            if taxonomy_path is None:
                taxonomy_value = miss_analysis_report.get("taxonomy")
                if isinstance(taxonomy_value, str) and taxonomy_value:
                    taxonomy_candidate = existing_manifest_path(taxonomy_value, run_dir)
                    if taxonomy_candidate is not None:
                        files["taxonomy"] = str(taxonomy_candidate)
            check_miss_analysis(miss_analysis_report, blockers, review_summary, taxonomy_path, run_dir)
        if existing("study_readiness").exists():
            study_readiness_report = read_json(existing("study_readiness"))
            check_study_readiness(
                study_readiness_report,
                blockers,
                existing("study_record"),
                config_path,
            )
        decision_summary = summarize_decision(miss_analysis_report, study_readiness_report)
        if require_command_log:
            command_log_path = run_dir / "run-command-log.jsonl"
            files["command_log"] = str(command_log_path)
            generation_model = None
            judge_model = None
            if manifest_model is not None:
                if isinstance(manifest_model.get("name"), str):
                    generation_model = manifest_model["name"]
                if isinstance(manifest_model.get("judge_name"), str):
                    judge_model = manifest_model["judge_name"]
            torch_dtype = None
            load_in_4bit = None
            if manifest_runtime is not None:
                if isinstance(manifest_runtime.get("torch_dtype"), str):
                    torch_dtype = manifest_runtime["torch_dtype"]
                if isinstance(manifest_runtime.get("load_in_4bit"), bool):
                    load_in_4bit = manifest_runtime["load_in_4bit"]
            check_command_log(
                command_log_path,
                blockers,
                run_dir=run_dir,
                require_cuda_sequence=require_gpu_runtime,
                expected_generation_model=generation_model,
                expected_judge_model=judge_model,
                expected_torch_dtype=torch_dtype,
                expected_load_in_4bit=load_in_4bit,
                expected_command_files=expected_command_files,
            )
            if command_log_path.exists():
                command_log_report = command_log_summary(command_log_path)
        if require_gpu_runtime:
            check_gpu_runtime(run_dir, files, blockers)
    except ValueError as exc:
        blockers.append({"code": "artifact_parse_error", "message": str(exc)})

    if not require_real_model:
        warnings.append(
            {
                "code": "real_model_not_required",
                "message": "This package check did not require non-mock model metadata.",
            }
        )
    if not require_command_log:
        warnings.append(
            {
                "code": "command_log_not_required",
                "message": "This package check did not require a command provenance log.",
            }
        )
    if not require_gpu_runtime:
        warnings.append(
            {
                "code": "gpu_runtime_not_required",
                "message": "This package check did not require Colab CUDA runtime evidence.",
            }
        )
    if config_path is None:
        warnings.append(
            {
                "code": "config_not_checked",
                "message": "This package check did not compare manifest config provenance to a supplied config.",
            }
        )
    if taxonomy_path is None:
        warnings.append(
            {
                "code": "taxonomy_not_checked",
                "message": "This package check did not compare miss-analysis taxonomy provenance to a supplied taxonomy file.",
            }
        )

    return {
        "schema_version": "micro_study_evidence_package_report_v0",
        "status": "ready" if not blockers else "not_ready",
        "run_dir": str(run_dir),
        "require_real_model": require_real_model,
        "require_command_log": require_command_log,
        "require_gpu_runtime": require_gpu_runtime,
        "config_checked": config_path is not None,
        "taxonomy_checked": taxonomy_path is not None,
        "files": files,
        "artifact_hashes": artifact_hashes(files, manifest, run_dir),
        "command_log_summary": command_log_report,
        "comparison_summary": comparison_summary,
        "decision_summary": decision_summary,
        "blockers": blockers,
        "warnings": warnings,
    }


def blocker_summary_lines(blockers: list[dict[str, Any]]) -> list[str]:
    counts: dict[tuple[str, str], int] = {}
    order: list[tuple[str, str]] = []
    for blocker in blockers:
        key = (str(blocker.get("code", "unknown")), str(blocker.get("message", "")))
        if key not in counts:
            counts[key] = 0
            order.append(key)
        counts[key] += 1

    lines: list[str] = []
    for code, message in order:
        count = counts[(code, message)]
        suffix = f" (x{count})" if count > 1 else ""
        lines.append(f"blocker: {code}: {message}{suffix}")
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--output-file", type=Path)
    parser.add_argument("--config", type=Path)
    parser.add_argument("--taxonomy", type=Path)
    parser.add_argument("--require-real-model", action="store_true")
    parser.add_argument("--require-command-log", action="store_true")
    parser.add_argument("--require-gpu-runtime", action="store_true")
    args = parser.parse_args()

    report = build_package_report(
        run_dir=args.run_dir,
        require_real_model=args.require_real_model,
        require_command_log=args.require_command_log,
        require_gpu_runtime=args.require_gpu_runtime,
        config_path=args.config,
        taxonomy_path=args.taxonomy,
    )
    if args.output_file:
        write_json(args.output_file, report)

    print(f"evidence_package_status: {report['status']}")
    print(f"blockers: {len(report['blockers'])}")
    print(f"warnings: {len(report['warnings'])}")
    for line in blocker_summary_lines(report["blockers"]):
        print(line)
    if args.output_file:
        print(f"wrote_evidence_package_report: {args.output_file}")
    return 0 if report["status"] == "ready" else 1


if __name__ == "__main__":
    raise SystemExit(main())

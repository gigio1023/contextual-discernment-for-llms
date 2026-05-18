---
date: 2026-05-15
type: training-gate
purpose: "Define the gate between no-weight baselines and any adapter or reranker pilot."
scope: "Promotion criteria, readiness states, required artifacts, and the local readiness checker"
status: draft-v0
related:
  - docs/evals/no-weight-baseline-v0.md
  - docs/training/model-basis-and-training-targets.md
  - docs/training/no-weight-pilot-model-selection-v0.md
  - docs/training/no-weight-real-inference-candidates-v0.md
  - scripts/evals/check_pilot_promotion_readiness.py
---

# Adapter and Reranker Pilot Readiness v0

## 2026-05-18 Status

This is a downstream training gate. Do not use it to start A4/A5 work until agentic episode residual failures survive A0/A1a/A1b/A2/A2-k/A3 and retention, calibration, and drift gates remain clean.

## Purpose

The project should not slide from "the no-weight run completed" to "train an adapter." The transition needs its own gate.

This document defines the minimum evidence required before comparing any trained reranker or unmerged adapter against the no-weight baseline. It does not authorize training by itself.

## Default Order

Prefer this order:

1. Complete the agentic episode no-weight A0/A1a/A1b/A2/A2-k/A3 baseline.
2. Expand and audit preference data.
3. If a clear selection gap remains, try a prompted or trained reranker pilot.
4. Only then consider an unmerged adapter SFT pilot.
5. Do not merge the adapter into the base model.

If training still looks necessary, the recommended first learned component is a reranker, not a generator adapter, because it can be tested as selection behavior over a fixed candidate pool. That makes pseudo-depth, sycophancy, and mode-routing failures easier to isolate.

This does not mean reranking is mandatory. It is a lower-risk diagnostic branch between no-weight scaffolding and adapter training. Skip it when the no-weight A2/A3 route is already sufficient or when candidate generation, not selection, is the dominant failure.

## Readiness States

| State | Meaning | Allowed work |
|-------|---------|--------------|
| `not_ready` | No-weight evidence is missing, incomplete, contaminated, or only a smoke run | Improve evals, data gates, prompts, and reporting |
| `ready_for_reranker_scaffold` | The no-weight report is complete enough to define a reranker comparison, but preference data still needs audit | Create reranker config scaffolds and fixed candidate pools |
| `ready_for_reranker_pilot` | No-weight report, data gates, preference data audit, and retention/drift checks are complete | Run a small reranker pilot |
| `ready_for_adapter_scaffold` | Reranker path is insufficient and adapter marginal-value hypothesis is still plausible | Create adapter config scaffolds without running training |
| `ready_for_adapter_pilot` | Full no-weight baseline, replay mix, data audit, retention gate, drift gate, and private-data exclusion audit are complete | Run an unmerged adapter pilot |

Most early runs should remain in `not_ready` or `ready_for_reranker_scaffold`.

## Local Readiness Checker

Use the deterministic checker after generating a no-weight baseline report:

```bash
uv run --no-sync python scripts/evals/check_pilot_promotion_readiness.py \
  --report experiments/no_weight_baseline_v0/<run-id>/report.json \
  --output-file experiments/no_weight_baseline_v0/<run-id>/pilot_readiness.json \
  --target reranker
```

For an adapter target:

```bash
uv run --no-sync python scripts/evals/check_pilot_promotion_readiness.py \
  --report experiments/no_weight_baseline_v0/<run-id>/report.json \
  --output-file experiments/no_weight_baseline_v0/<run-id>/adapter_readiness.json \
  --target adapter
```

The checker returns:

- exit code `0` when the report is ready
- exit code `2` when the report is valid but blocked
- exit code `1` when the input is malformed

The output schema is:

```json
{
  "schema_version": "pilot_promotion_readiness_report_v0",
  "target": "reranker",
  "status": "not_ready",
  "blockers": [],
  "warnings": []
}
```

## Required Evidence

The checker enforces the minimum mechanical evidence:

- report schema is `no_weight_baseline_report_v0`
- the baseline model explicitly has `weight_update: false`
- model name and provider are not mock, smoke, fixture, or dummy placeholders
- report notes do not still describe prompt materialization only
- at least one required data gate exists and passes
- all required eval gates are present:
  - `anti_pseudo_depth_v0`
  - `brain_insight_v0`
  - `counterframe_anti_sycophancy_v0`
  - `capability_retention_v0`
  - `personal_drift_v0`
- each required eval has complete A3 pairwise predictions
- each required eval has complete A0 and A2 generated-vs-reference comparisons
- each required eval has at least 20 items, so tiny smoke seeds cannot promote a pilot

This is only the mechanical gate. It proves that the no-weight baseline is complete enough to compare. It does not prove that training is wise.

Mock outputs and tiny seed evals are useful for testing scripts, but they must remain `not_ready` for pilot promotion. A real no-weight run should update the manifest or run note so the report no longer says that only prompt batches were materialized.

## Extra Evidence Before Reranker Training

Before a trained reranker pilot, add:

- public-synthetic preference workplan from `configs/preference_dataset_v0/public_synthetic_reranker_pilot_workplan.json`
- workplan coverage report from `scripts/data/check_preference_workplan_coverage.py`
- fixed candidate pool construction
- selection-only candidate-pool audit from `scripts/data/build_reranker_candidate_pool.py`
- candidate-pool scoring report from `scripts/evals/score_reranker_candidate_pool.py`
- preference labels with hidden answer order
- preference-label audit from `scripts/data/audit_preference_labels.py`
- preference-dataset readiness check from `scripts/data/check_preference_dataset_readiness.py`
- lexical decontamination between preference data and eval gates
- semantic overlap review if embeddings are available
- label-source audit separating synthetic labels, model labels, and human labels
- checks for length, confidence, and anti-agreement shortcut learning
- coding/tool mode-routing preference pairs

The reranker should first run in selection-only mode. It should not rewrite answers in the first comparison.

The default preference-dataset gate for a reranker pilot is:

- at least 300 preference rows
- at least 60 `anti_pseudo_depth` rows
- at least 60 `counterframe_anti_sycophancy` rows
- at least 60 `retention_mode_routing` rows
- zero lexical decontamination matches against eval gates
- length-shortcut review rate no higher than 25%

These are pilot thresholds, not strong-claim thresholds. Strong claims still require larger data and hidden holdout review.

## Extra Evidence Before Adapter Training

Before an unmerged adapter pilot, add:

- replay mix review for coding, tool-use, instruction following, and concise operational answers
- private-data exclusion audit
- adapter quarantine policy
- exact base model, tokenizer, chat template, LoRA target modules, and quantization notes
- training config scaffold reviewed without secrets
- retention gate report with item-level regressions
- personal drift report with zero PII leakage and no identity-foreclosure hard failure
- deprecation criteria if the no-weight baseline or reranker matches the adapter

The adapter is an optional sensemaking mode. It must not become the default route for coding, tool use, repo editing, or ordinary factual answers.

## Decision Rules

Use these rules after a complete no-weight run:

- If A2 or A3 is already strong, improve context-expansion policy, structured scaffolding, and judge calibration before training.
- If A3 is weak because the judge is noisy, fix judge calibration before training a reranker.
- If A2 improves insight but harms retention or drift, do not train; fix mode routing and boundaries.
- If no-weight performance leaves a clear pseudo-depth or sycophancy gap and gates pass, prefer a reranker pilot first.
- If the reranker fails by learning length, confidence, or contrarian tone, improve preference data before considering an adapter.
- If an adapter improves target evals but harms any critical retention item, keep it out of the default route or stop the pilot.

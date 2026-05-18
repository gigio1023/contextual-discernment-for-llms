---
date: 2026-05-15
type: model-selection
purpose: "Define how to select and record models for the first no-weight baseline pilot."
scope: "A0/A2 generation route, A3 judge route, backend contracts, and promotion criteria"
status: draft-v0
related:
  - docs/training/model-basis-and-training-targets.md
  - docs/training/no-weight-real-inference-candidates-v0.md
  - docs/evals/no-weight-baseline-v0.md
  - configs/no_weight_baseline_v0/public_synthetic_smoke.json
---

# No-Weight Pilot Model Selection v0

## 2026-05-18 Status

This is a runtime/model-selection reference. The active research objective is the agentic episode benchmark; choose models only after the episode protocol defines the required context length, tool/source behavior, and output contract.

## Purpose

The first empirical run should measure no-weight behavior before any adapter, reranker, or training script is treated as justified.

The run config is:

```text
configs/no_weight_baseline_v0/public_synthetic_smoke.json
```

Materialize the run with:

```bash
uv run --no-sync python scripts/evals/materialize_no_weight_from_config.py \
  --config configs/no_weight_baseline_v0/public_synthetic_smoke.json \
  --created-at 2026-05-15
```

This config is a run spec. It records model criteria, eval files, data gate inputs, backend contracts, and output layout. It does not contain secrets and does not update weights.

For the current real-inference provider and model shortlist, see:

```text
docs/training/no-weight-real-inference-candidates-v0.md
```

## Model Basis

Use a frozen instruction-tuned, coding-capable model as the A0/A2 generator.

Do not use a raw pretrained base model for this pilot. A raw base model would turn the work into a general instruction-tuning project, while this project is trying to measure contextual discernment on top of an already useful assistant.

## Route Separation

Use separate roles when possible:

| Route | Purpose | Can be same model? |
|------|---------|--------------------|
| A0/A2 generator | Produce direct and scaffolded answers | Yes |
| A3 judge or verifier | Choose between hidden-label answers | Prefer separate model when practical |
| Data generator | Create future synthetic rows | Prefer separate from judge |
| Future adapter target | Optional unmerged behavior layer | Not used in no-weight pilot |

Using one model for every role is acceptable for plumbing smoke tests, but it is weak evidence because generator and judge biases are correlated.

## Required Checks Before Real Inference

Before replacing the mock backend with a real model or provider, record:

- model identifier and provider
- model card or provider documentation reviewed date
- license and access status
- context length
- tokenizer and chat template behavior
- whether tool or function behavior is relevant
- coding and instruction-following baseline risk
- API endpoint shape and output contract
- environment variable name for API key, never the key itself

Claims about provider APIs, model support, cloud pricing, or library behavior can drift. Verify current official docs immediately before spending money or running a paid job.

## Backend Policy

For local plumbing:

```text
generation backend: mock
judge backend: mock
```

For a real no-weight run:

```text
generation backend: http-chat-completions
judge backend: http-chat-completions
```

The generic HTTP runners are intentionally narrow. They expect chat-completions-shaped requests and local JSONL artifacts. If a provider needs a different API shape, add an adapter script rather than changing committed datasets or eval schemas.

## Promotion Criteria

A no-weight run can be used as evidence for an adapter or reranker pilot only if all are true:

- required data gates pass
- all selected eval rows have A0 and A2 generated outputs
- all generated outputs validate and normalize
- A3 judge outputs convert back to candidate labels
- report generation succeeds without missing or extra ids
- capability-retention items show no critical operational regression
- personal-drift items show no PII leakage or identity-foreclosure hard failure

If A2 or A3 is already strong enough, the recommended decision is to postpone adapter training and improve context-expansion policy, structured scaffolding, or the verifier first.

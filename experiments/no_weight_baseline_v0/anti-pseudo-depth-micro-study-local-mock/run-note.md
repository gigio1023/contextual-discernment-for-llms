---
date: 2026-05-17
type: no-weight-micro-study-preflight-note
status: plumbing-only
run_id: anti-pseudo-depth-micro-study-local-mock
---

# Anti-Pseudo-Depth Micro-Study Local Mock Run

## Purpose

This run verifies the local no-weight micro-study plumbing for `Anti-Pseudo-Depth v0`.

It is not research evidence. The model and judge are deterministic mock backends, so the aggregate scores cannot support any claim about contextual discernment, scaffold quality, verifier selection, adapter value, or reranker value.

## Commands Run

```bash
uv run --no-sync python scripts/evals/check_eval_seed_quality.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --task-family anti_pseudo_depth \
  --min-items 20 \
  --min-failure-types 8 \
  --min-domains 8

uv run --no-sync python scripts/evals/check_eval_failure_taxonomy.py \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl

uv run --no-sync python scripts/evals/run_no_weight_mock_smoke.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --run-id anti-pseudo-depth-micro-study-local-mock \
  --overwrite
```

The real HTTP preflight was attempted with Hugging Face Inference Providers and stopped before any provider call:

```bash
uv run --no-sync python scripts/evals/run_no_weight_http_baseline.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --run-id anti-pseudo-depth-micro-study-http-preflight \
  --provider hf-inference-providers \
  --generation-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --judge-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --generation-api-key-env HF_TOKEN \
  --judge-api-key-env HF_TOKEN \
  --generation-model Qwen/Qwen2.5-Coder-32B-Instruct \
  --judge-model Qwen/Qwen3-Coder-480B-A35B-Instruct \
  --preflight-only
```

Result:

```text
error: HF_TOKEN is not set
```

## Local Check Results

- Seed quality: pass, 20 items, 10 failure types, 17 domains, 0 blockers.
- Failure taxonomy: pass, 20 items, 10 failure types, 0 blockers.
- Lexical decontamination in the mock run: pass, 0 train/eval matches.
- Mock artifacts: generated successfully.
- Pilot readiness: `not_ready`, as expected for mock outputs.
- Study readiness: `not_ready`, because manual miss review, critique, and decision rationale are incomplete.

## Key Artifacts

- `manifest.json`
- `report.json`
- `pilot_readiness.json`
- `study-record.md`
- `review-queue.jsonl`
- `study-readiness.json`

## Current Blocker

The real 20-item evidence loop still requires a provider token, for example `HF_TOKEN`, and a real no-weight HTTP run. Until that run exists, do not fill the manual miss taxonomy as if this were model evidence and do not make a next-branch research decision.

As of 2026-05-17, the planned Hugging Face model IDs and chat-completion router contract have been checked against official Hugging Face pages in `docs/training/no-weight-real-inference-candidates-v0.md`. The remaining blocker in this local environment is that `HF_TOKEN` is not set.

## Next Action

After `HF_TOKEN` is available, rerun the HTTP command above first with `--preflight-only`. If preflight passes, run the same config without `--preflight-only`, then complete the manual miss taxonomy and critique fields in `study-record.md`, run the study-readiness check, and make exactly one next-branch decision.

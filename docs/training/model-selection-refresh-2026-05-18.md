---
date: 2026-05-18
type: model-selection-refresh
purpose: "Refresh the model plan with T4 feasibility as a runtime constraint, not as the project-level research agenda."
scope: "T4-feasible modern candidates, provider-only large-model candidates, and next-run recommendation"
status: runtime-reference-v1
related:
  - docs/training/no-weight-real-inference-candidates-v0.md
  - docs/training/colab-runtime-strategy-v0.md
  - docs/research/current-research-state-v0.json
---

# Model Selection Refresh 2026-05-18

## Agenda Boundary

This document is a runtime reference, not the active research objective.

The active project objective is `Agentic Contextual Judgment Benchmark Design v0`:

```text
docs/research/agentic-contextual-judgment-agenda-v0.md
docs/evals/agentic-contextual-judgment-benchmark-v0.md
```

Use this model refresh only after the episode benchmark and smoke protocol define what a model needs to run. Do not treat a model refresh as a substitute for episode benchmark design.

## Correction

The next local study is constrained by the Colab T4 path. Under that constraint, `deepseek-ai/DeepSeek-V4-Flash` and `Qwen/Qwen3.6-27B` are not safe defaults.

`deepseek-ai/DeepSeek-V4-Flash` is provider-only for this repo's current runtime: its model card lists 284B total parameters, 13B activated parameters, and FP4 plus FP8 mixed precision. The total weights dominate memory, so it is not realistic for a 16 GB T4 local run.

`Qwen/Qwen3.6-27B` is a strong modern candidate, but it is not a reliable T4 default. Even 4-bit text-only loading leaves little room for runtime overhead, KV cache, long outputs, and the repo's repeated A0/A2/A2-k/A3 batch workflow. Treat it as provider or larger-GPU scale-up, not the local T4 baseline.

## T4-First Decision

The next local no-weight confirmation should use a T4-feasibility ladder:

| Role | Primary local candidate | Backup local candidate | Rationale |
|------|-------------------------|------------------------|-----------|
| A0/A1a/A2/A2-k generator | `Qwen/Qwen3.5-9B` | `Qwen/Qwen3.5-4B` | Newer than Qwen2.5, small enough to attempt on T4 with 4-bit loading and short prompt/output budgets. |
| A3 local verifier | `Qwen/Qwen3.5-4B` | legacy `Qwen/Qwen2.5-Coder-7B-Instruct` | Keep the verifier cheaper and less memory pressured; if Qwen3.5 runner support fails, use the completed legacy model only as a fallback with the limitation recorded. |
| Provider-only strong audit | `deepseek-ai/DeepSeek-V4-Flash` | `Qwen/Qwen3.6-27B` | Use these only when provider access or larger GPU access is available. They should not block the T4-local empirical loop. |

## Why Not DeepSeek V4 Flash On T4

MoE activated-parameter count is not the same as memory footprint. A local inference process still needs the model weights available. DeepSeek V4 Flash is far beyond T4 memory even before KV cache and framework overhead.

## Why Qwen3.6-27B Is Not The T4 Default

Qwen3.6-27B is attractive because it is modern, agentic, and long-context. But the official card lists 27B parameters, 64 layers, and 262,144 native context. That makes it a scale-up target, not a robust Colab T4 batch-run target.

## Source Check

Reviewed official sources on 2026-05-18:

- `deepseek-ai/DeepSeek-V4-Flash`: Hugging Face model card describes DeepSeek-V4-Flash as 284B total / 13B activated MoE with 1M context and FP4 plus FP8 mixed precision.
- `Qwen/Qwen3.6-27B`: Hugging Face model card describes 27B parameters, 64 layers, agentic coding, thinking preservation, and 262,144 native context.
- `Qwen/Qwen3.5-9B`: Hugging Face model card describes 9B parameters and 262,144 native context.
- `Qwen/Qwen3.5-4B`: Hugging Face model card describes 4B parameters.

## Runner Implications

Do not assume Qwen3.5 works with the existing `AutoModelForCausalLM` runner. Its model card is exposed as image-text-to-text, so the next batch should start with a one-item model-load smoke. If the tokenizer/model class requires `AutoProcessor` or `AutoModelForImageTextToText`, add only the minimal runner support needed for text-only prompts.

The smoke sequence is:

1. CUDA smoke on the Colab T4.
2. One-item `Qwen/Qwen3.5-4B` 4-bit text-only generation.
3. One-item `Qwen/Qwen3.5-9B` 4-bit text-only generation.
4. Promote `Qwen/Qwen3.5-9B` only if the one-item smoke leaves enough memory headroom for repeated 60-item A0/A2/A2-k/A3 execution.
5. Fall back to `Qwen/Qwen3.5-4B` if 9B is unstable.

## Next Runtime Subroutine

```text
T4-Feasible Modern No-Weight Smoke v0
Dataset: the smallest agentic episode smoke that the current runner can support, or the prior 60 static public-synthetic items only as a fallback/runtime comparison.
Arms: A0, A1a, A1b, A2, A2-k, A3 when the episode runner supports them.
Generator: Qwen/Qwen3.5-9B if T4 smoke passes; otherwise Qwen/Qwen3.5-4B.
Verifier: Qwen/Qwen3.5-4B unless a separate T4-feasible verifier is validated.
Provider audit: optional DeepSeek-V4-Flash or Qwen3.6-27B only after local T4 run is complete or blocked.
Goal: test whether the chosen runtime can support the benchmark protocol without leaving the local GPU path.
```

Do not use this refresh to start training. It only informs runtime feasibility after the agentic episode benchmark is defined.

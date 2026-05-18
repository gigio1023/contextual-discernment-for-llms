---
date: 2026-05-18
type: model-selection-refresh
purpose: "Refresh the default model plan after the first real no-weight ceiling run used an older Qwen2.5 7B T4-feasible model."
scope: "Modern no-weight generator and verifier candidates, T4 limitations, and next-run recommendation"
status: active-v0
related:
  - docs/training/no-weight-real-inference-candidates-v0.md
  - docs/training/colab-runtime-strategy-v0.md
  - docs/research/current-research-state-v0.json
---

# Model Selection Refresh 2026-05-18

## Decision

`Qwen/Qwen2.5-Coder-7B-Instruct` remains valid only as a legacy T4 smoke and reproducibility baseline for the completed run. It should not be the default model for the next decision-quality study.

The next modern no-weight study should use a provider-backed model plan:

| Role | Primary candidate | Backup candidate | Rationale |
|------|-------------------|------------------|-----------|
| A0/A1a/A2/A2-k generator | `deepseek-ai/DeepSeek-V4-Flash` | `Qwen/Qwen3.6-27B` | DeepSeek V4 is the newest strong open-weight family found in the refresh, while Qwen3.6-27B is a strong agentic coding and long-context fallback with standard serving guidance. |
| A3 independent verifier | `Qwen/Qwen3.6-27B` | `Qwen/Qwen3-Coder-30B-A3B-Instruct` | Use a different model family when the generator is DeepSeek. Qwen3.6 adds thinking-preservation and agentic coding behavior; Qwen3-Coder-30B is a non-thinking tool/coding verifier candidate. |
| High-cost audit verifier | `deepseek-ai/DeepSeek-V4-Pro` | `Qwen/Qwen3-Coder-480B-A35B-Instruct` | Use only for a small audit slice because these are large provider-dependent models. |
| Local Colab T4 fallback | no decision-quality modern default yet | legacy `Qwen/Qwen2.5-Coder-7B-Instruct` smoke only | A T4 is useful for runtime checks and reproducing the old baseline, but it is not the right constraint for the next modern model comparison. |

## Why This Changes The Plan

The completed no-weight ceiling mini-study produced useful empirical structure, but its model basis was intentionally conservative: a 7B Qwen2.5 coder model that could fit in 4-bit on a Colab T4. That was enough to validate the pipeline and reveal the A3/verifier signal. It is not enough to estimate the current frontier of open-weight no-weight behavior.

The next study should therefore compare the method under a modern model, not rerun the same conclusion on the legacy 7B model.

## Source Check

Reviewed official sources on 2026-05-18:

- `deepseek-ai/DeepSeek-V4-Flash`: Hugging Face model card describes DeepSeek-V4-Flash as a 284B total / 13B activated MoE with 1M context and FP4+FP8 mixed precision.
- `deepseek-ai/DeepSeek-V4-Pro`: Hugging Face model card describes DeepSeek-V4-Pro as a 1.6T total / 49B activated MoE with 1M context and MIT license.
- `Qwen/Qwen3.6-27B`: Hugging Face model card describes a 27B post-trained model with agentic coding, thinking preservation, 262,144 native context, and Apache-2.0 license.
- `Qwen/Qwen3.6-35B-A3B`: Hugging Face model card describes a 35B total / 3B activated MoE with agentic coding, thinking preservation, 262,144 native context, and Apache-2.0 license.
- `Qwen/Qwen3-Coder-30B-A3B-Instruct`: Hugging Face model card describes a 30.5B total / 3.3B activated non-thinking agentic coding model with 262,144 native context.
- `Qwen/Qwen3-Coder-480B-A35B-Instruct`: Hugging Face model card describes a 480B total / 35B activated non-thinking agentic coding model with 262,144 native context.

## Runner Implications

The existing local Transformers runner can continue to support legacy CUDA smoke runs, but the modern plan should prefer the HTTP chat-completions runner first. This avoids spending time forcing giant MoE models into a T4 runtime.

For DeepSeek V4 specifically, record whether the provider exposes a normal OpenAI-compatible chat-completions interface or requires the model-card encoding helper. Do not silently substitute another model if the chat template or provider shape fails.

## Next Empirical Unit

Run a small modern-model confirmation study before expanding scope:

```text
Modern No-Weight Ceiling Confirmation v0
Dataset: the same 60 public-synthetic items already used by the completed no-weight ceiling run.
Arms: A0, A2, A2-k, A3.
Generator: deepseek-ai/DeepSeek-V4-Flash if provider access works; otherwise Qwen/Qwen3.6-27B.
Verifier: Qwen/Qwen3.6-27B if generator is DeepSeek; otherwise DeepSeek-V4-Pro/Flash or Qwen3-Coder-30B-A3B with the family-bias limitation recorded.
Goal: test whether residual failure clusters survive under a modern model and independent verifier.
```

Do not use this refresh to start training. It only changes the no-weight baseline target.

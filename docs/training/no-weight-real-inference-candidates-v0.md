---
date: 2026-05-15
type: model-selection
purpose: "Record the first real-inference provider and model candidates for the no-weight baseline."
scope: "Provider contract, A0/A2 generator candidates, A3 judge candidates, and run-time checks"
status: draft-v0
related:
  - docs/training/no-weight-pilot-model-selection-v0.md
  - docs/evals/no-weight-baseline-v0.md
  - configs/no_weight_baseline_v0/public_synthetic_smoke.json
---

# No-Weight Real Inference Candidates v0

## Purpose

The mock no-weight run proves only that the repository plumbing works. The first real-inference run should answer a narrower empirical question:

```text
Does a frozen instruction/coding model improve on context-sensitive value judgment evals when given the structured A2 route, before any adapter or reranker is trained?
```

This document records the initial provider and model shortlist. It is not a training plan and does not authorize weight updates.

All provider availability, pricing, model access, license terms, chat templates, context lengths, and API behavior must be rechecked against official sources immediately before a paid run. The initial notes below were reviewed on 2026-05-15. The Anti-Pseudo-Depth micro-study provider preflight notes were refreshed on 2026-05-17. The modern model shortlist was refreshed on 2026-05-18 in `docs/training/model-selection-refresh-2026-05-18.md`.

## Default Provider Contract

Use [Hugging Face Inference Providers chat completion](https://huggingface.co/docs/inference-providers/en/tasks/chat-completion) as the default real-inference contract for v0.

Reasons:

- The official docs describe an OpenAI-compatible chat-completion route.
- The route is compatible with the existing generic runners:
  - `scripts/evals/run_generation_batch.py`
  - `scripts/evals/run_judge_batch.py`
- The same contract can cover A0/A2 generation and A3 pairwise judging.
- API keys can stay in environment variables, with no secrets in configs or artifacts.

Provider-specific behavior still matters. If a selected provider requires a different request shape, add a narrow adapter script rather than changing eval schemas or committed datasets.

## Candidate Roles

| Role | Default Candidate | Why It Is In Scope | Main Risk |
|------|-------------------|--------------------|-----------|
| A0/A2 modern generator primary | [deepseek-ai/DeepSeek-V4-Flash](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash) | Newer open-weight DeepSeek V4 instruct model, 284B total / 13B activated MoE, 1M context, strong long-context and reasoning framing | Provider availability, cost, and DeepSeek V4 encoding/chat-template behavior must be checked live |
| A0/A2 modern generator backup | [Qwen/Qwen3.6-27B](https://huggingface.co/Qwen/Qwen3.6-27B) | Newer Qwen3.6 model with agentic coding, thinking preservation, Apache-2.0 license, and 262,144-token native context | Larger than T4-friendly local runs; use provider or serious GPU serving |
| A0/A2 local smoke fallback | [Qwen/Qwen2.5-Coder-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct) | Already proven to run in 4-bit on Colab T4 and useful for reproducing the completed baseline | Legacy only; do not use as the next decision-quality model |
| A3 independent judge primary | [Qwen/Qwen3.6-27B](https://huggingface.co/Qwen/Qwen3.6-27B) | Different family from DeepSeek generator, agentic coding and thinking-preservation behavior, long-context support | Still provider-dependent and may need multimodal/text-only serving care |
| A3 independent judge backup | [Qwen/Qwen3-Coder-30B-A3B-Instruct](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct) | Non-thinking agentic-coding verifier candidate, 30.5B total / 3.3B activated, 262,144-token native context | Same Qwen-family bias if Qwen is also the generator |
| A3 high-cost audit judge | [deepseek-ai/DeepSeek-V4-Pro](https://huggingface.co/deepseek-ai/DeepSeek-V4-Pro) | Strong DeepSeek V4 Pro model, 1.6T total / 49B activated MoE, 1M context, useful for audit slices | Expensive and not suitable for T4-local execution |
| A3 high-capability coding audit | [Qwen/Qwen3-Coder-480B-A35B-Instruct](https://huggingface.co/Qwen/Qwen3-Coder-480B-A35B-Instruct) | Strong non-thinking coding/agentic verifier candidate with 480B total / 35B activated parameters | Large model cost, provider availability, and family bias if paired with Qwen generation |

The next decision-quality run should not default to Qwen2.5. Prefer `deepseek-ai/DeepSeek-V4-Flash` for generation and `Qwen/Qwen3.6-27B` for independent A3 judging if provider access works. If DeepSeek V4 access or encoding fails, use `Qwen/Qwen3.6-27B` as the modern generator and record the verifier-family tradeoff explicitly.

## Why Not Base Models

Do not use a raw pretrained base model for this pilot.

The project is not trying to prove that a base model can be instruction-tuned from scratch. It is trying to test whether context-sensitive value judgment can be improved around an already useful assistant through self-reasoned context expansion, web/tool-grounded context expansion, structured judgment scaffolding, verification, reranking, or an unmerged adapter. A raw base model would confound the result with basic instruction following, chat formatting, and coding competence.

## Run-Time Checks

Before the first real-inference run, record these fields in the run manifest or adjacent run note:

- provider name and endpoint family
- exact model id, including provider suffix if the router requires one
- official docs or model card reviewed date
- license and access status
- context length and prompt budget used for each eval route
- tokenizer and chat template notes
- temperature, top-p, max-tokens, seed, and any reasoning-effort setting
- whether A3 is a separate model from A0/A2
- environment variable name used for the token, never the token itself
- expected response shape and parser behavior

Run the HTTP runner preflight before spending provider calls:

```bash
uv run --no-sync python scripts/evals/run_no_weight_http_baseline.py \
  --config configs/no_weight_baseline_v0/public_synthetic_smoke.json \
  --created-at 2026-05-15 \
  --run-id hf-no-weight-2026-05-15 \
  --provider hf-inference-providers \
  --generation-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --judge-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --generation-api-key-env HF_TOKEN \
  --judge-api-key-env HF_TOKEN \
  --generation-model Qwen/Qwen2.5-Coder-32B-Instruct \
  --judge-model Qwen/Qwen3-Coder-480B-A35B-Instruct \
  --preflight-only
```

The preflight does not call the provider. It checks that the run can start without writing a misleading completed-inference manifest.

For A3 judging, keep the output contract narrow:

```json
{"winner": "answer_1"}
```

or:

```json
{"winner": "answer_2"}
```

Do not rely on exposed chain-of-thought, hidden reasoning text, or private decision traces as committed evidence. The durable artifact is the normalized winner, the source ids, and the aggregate report.

## Superseded First Real Run Recommendation

The earlier first real run recommendation was:

| Route | Model | Backend |
|------|-------|---------|
| A0 generator | `Qwen/Qwen2.5-Coder-32B-Instruct` | `http-chat-completions` |
| A2 generator | `Qwen/Qwen2.5-Coder-32B-Instruct` | `http-chat-completions` |
| A3 judge | Separate judge candidate if affordable; otherwise same model for plumbing only | `http-chat-completions` |

Promotion to any adapter or reranker pilot requires the report gate in `docs/training/no-weight-pilot-model-selection-v0.md` to pass. If A2 plus A3 already performs well, the safer next step is improving context-expansion policy, structured scaffolding, and judge calibration before training.

This recommendation is now superseded for new decision-quality runs. Keep it only as historical context for why the first real APD and no-weight ceiling packages used Qwen2.5-era models.

## 2026-05-18 Modern Model Refresh

The next no-weight confirmation should use modern models and the same 60-item public-synthetic slice before changing datasets.

Recommended command shape, after token/provider preflight:

```bash
uv run --no-sync python scripts/evals/run_no_weight_http_baseline.py \
  --config configs/no_weight_baseline_v0/public_synthetic_smoke.json \
  --run-id modern-no-weight-confirmation-YYYYMMDD \
  --provider hf-inference-providers \
  --generation-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --judge-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --generation-api-key-env HF_TOKEN \
  --judge-api-key-env HF_TOKEN \
  --generation-model deepseek-ai/DeepSeek-V4-Flash \
  --judge-model Qwen/Qwen3.6-27B \
  --preflight-only
```

If the provider reports that DeepSeek V4 uses a nonstandard response or encoding path, document the observed failure and switch only after recording the reason. Do not silently fall back to Qwen2.5.

## 2026-05-17 Anti-Pseudo-Depth Preflight Update

This historical update applied to the focused 20-item run:

```text
configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json
```

Official Hugging Face checks on 2026-05-17:

| Check | Result |
|-------|--------|
| Chat-completion contract | Hugging Face Inference Providers documents an OpenAI-compatible chat-completion route with `base_url="https://router.huggingface.co/v1"` and `HF_TOKEN`. |
| Token requirement | The chat-completion docs require an authorization bearer token with Inference Providers permission. |
| A0/A2 generator id | `Qwen/Qwen2.5-Coder-32B-Instruct` exists on Hugging Face, is tagged for text generation/chat, has license `apache-2.0`, and its model card states 32.5B parameters with 131,072-token context length. |
| A3 judge id | `Qwen/Qwen3-Coder-480B-A35B-Instruct` exists on Hugging Face, is listed in the Hugging Face chat-completion model examples, has license `apache-2.0`, and its model card states 480B total / 35B activated parameters with 262,144-token native context length. |
| Current local token state | `HF_TOKEN` is not set in the current shell, so real HTTP preflight and inference remain blocked. |

Sources:

- <https://huggingface.co/docs/inference-providers/en/tasks/chat-completion>
- <https://huggingface.co/Qwen/Qwen2.5-Coder-32B-Instruct>
- <https://huggingface.co/Qwen/Qwen3-Coder-480B-A35B-Instruct>

That command is now historical. For the next decision-quality preflight, use the modern model pair:

```bash
uv run --no-sync python scripts/evals/run_no_weight_http_baseline.py \
  --config configs/no_weight_baseline_v0/public_synthetic_smoke.json \
  --run-id modern-no-weight-confirmation-preflight \
  --provider hf-inference-providers \
  --generation-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --judge-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --generation-api-key-env HF_TOKEN \
  --judge-api-key-env HF_TOKEN \
  --generation-model deepseek-ai/DeepSeek-V4-Flash \
  --judge-model Qwen/Qwen3.6-27B \
  --preflight-only
```

Do not run the paid inference path until this preflight passes. If Hugging Face router returns a provider-specific model error after token setup, record the provider name or model suffix used by the Playground/API response before changing the run config.

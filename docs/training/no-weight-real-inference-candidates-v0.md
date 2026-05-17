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

All provider availability, pricing, model access, license terms, chat templates, context lengths, and API behavior must be rechecked against official sources immediately before a paid run. The initial notes below were reviewed on 2026-05-15. The Anti-Pseudo-Depth micro-study provider preflight notes were refreshed on 2026-05-17.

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
| A0/A2 generator | [Qwen/Qwen2.5-Coder-32B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-32B-Instruct) | Instruction-tuned, coding-oriented, Apache-2.0 model card, available through Hugging Face model workflows | Medium-size paid inference may still be slow or unavailable on the preferred provider |
| A0/A2 lower-cost fallback | [Qwen/Qwen2.5-Coder-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct) | Same family and coding-oriented framing, useful when cost or endpoint availability blocks 32B | Weaker reasoning and less stable preference judgments |
| A0/A2 long-context fallback | [Qwen/Qwen2.5-7B-Instruct-1M](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct-1M) | Long-context candidate when externally gathered context becomes the bottleneck | Not coding-specialized in the same way as the coder model |
| A3 judge, high-capability candidate | [Qwen/Qwen3-Coder-480B-A35B-Instruct](https://huggingface.co/Qwen/Qwen3-Coder-480B-A35B-Instruct) | Strong coding and long-context candidate, separate from the Qwen2.5 generator route, Apache-2.0 model card | Large model cost, provider availability, and possible correlated family bias |
| A3 judge, reasoning/tool-use candidate | [openai/gpt-oss-120b](https://huggingface.co/openai/gpt-oss-120b) | Open-weight reasoning and tool-use candidate with Apache-2.0 model card | Requires careful format handling and separate review before using any exposed reasoning traces |
| A3 judge, cheaper fallback | [openai/gpt-oss-20b](https://huggingface.co/openai/gpt-oss-20b) | Smaller open-weight reasoning candidate for cheaper judge smoke runs | Lower capacity may make the A3 signal too noisy |

The default first paid run should use `Qwen/Qwen2.5-Coder-32B-Instruct` for both A0 and A2 generation, then use a separate A3 judge if pricing and endpoint availability allow it. Reusing the same model for A3 is acceptable only as a plumbing check, not as strong evidence.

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

## First Real Run Recommendation

The recommended first real run is:

| Route | Model | Backend |
|------|-------|---------|
| A0 generator | `Qwen/Qwen2.5-Coder-32B-Instruct` | `http-chat-completions` |
| A2 generator | `Qwen/Qwen2.5-Coder-32B-Instruct` | `http-chat-completions` |
| A3 judge | Separate judge candidate if affordable; otherwise same model for plumbing only | `http-chat-completions` |

Promotion to any adapter or reranker pilot requires the report gate in `docs/training/no-weight-pilot-model-selection-v0.md` to pass. If A2 plus A3 already performs well, the safer next step is improving context-expansion policy, structured scaffolding, and judge calibration before training.

## 2026-05-17 Anti-Pseudo-Depth Preflight Update

This update applies to the focused 20-item run:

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

The next real-run command remains:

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

Do not run the paid inference path until this preflight passes. If Hugging Face router returns a provider-specific model error after token setup, record the provider name or model suffix used by the Playground/API response before changing the run config.

---
name: hf-post-training
description: >
  Use for Hugging Face LLM post-training work in this repo: Transformers,
  Datasets, huggingface_hub, TRL SFT/DPO/GRPO, PEFT LoRA/QLoRA, Unsloth,
  vLLM rollout serving, eval harness setup, model card checks, HF auth, and
  training config/script scaffolds. Trigger on "Hugging Face", "hf",
  "TRL", "SFT", "DPO", "GRPO", "LoRA", "QLoRA", "PEFT", "vLLM",
  "dataset", "fine-tune", "post-training", "model card", or Korean
  equivalents such as "허깅페이스", "학습 스크립트", "파인튜닝".
---

# HF Post-Training

## Quick Start

1. Read repo guardrails: `AGENTS.md`.
2. Read current thesis: `research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md`.
3. For exact APIs or version-sensitive behavior, fetch current official docs first. Prefer Context7 for Hugging Face libraries, otherwise official docs/GitHub.
4. If the user asks to train before the gates exist, create scaffold or gate docs first. Do not silently proceed to weight updates.

## Required Checks Before Training Scripts

- `Brain Insight Eval v0` exists or the task is only a scaffold.
- `Capability Retention Gate v0` exists or the task is only a scaffold.
- `Personal Drift Gate + Data Pipeline v0` exists or the task is only a scaffold.
- Model card license, gated access, tokenizer, chat template, context length, and special tokens are checked.
- No token, private data, checkpoint, adapter, or generated private dataset path will be git-tracked.

## Reference Files

| File | Read when |
|------|-----------|
| `references/hf-stack.md` | Setting up Hugging Face auth, env, TRL/PEFT/vLLM/Unsloth workflow |
| `references/project-training-policy.md` | Deciding whether a requested training/eval task is allowed yet |

## Workflow

### 1. Classify the Task

Use one of these buckets:

- environment setup
- Hub auth/download/upload
- data pipeline
- eval gate
- SFT scaffold
- preference/reranker scaffold
- GRPO/process reward scaffold
- actual training run

Actual training run requires explicit user intent and the gate checks above.

### 2. Verify Current Docs

For Hugging Face APIs, check current docs before writing commands or code. At minimum, verify:

- TRL trainer constructor/config names
- PEFT LoRA/QLoRA config names
- Transformers quantization and chat template behavior
- vLLM integration mode if used
- model-specific support for Qwen/Gemma/DeepSeek

### 3. Keep Training Configs Separate

Prefer config files under `configs/` and scripts under `scripts/`.

Do not hard-code:

- tokens
- private local paths
- model hub write targets
- personal data paths outside gitignored directories

### 4. Build Retention Into the Work

Every training scaffold should include placeholders for:

- Brain Insight Eval
- coding/tool/instruction retention eval
- personal drift probes
- item-level `1->0` regression reporting

### 5. Report Uncertainty

Use `[추정]` for estimates such as GPU cost, runtime, memory, or dataset size. Date-stamp claims that can drift.

## Gotchas

- `hf auth login` is for authentication. Do not paste tokens into repo files.
- Mac setup is not Linux GPU setup. `bitsandbytes`, `vLLM`, and some kernels are Linux GPU-oriented.
- TRL/Unsloth/vLLM APIs move quickly. Version claims older than 30 days need re-checking.
- QLoRA/LoRA does not automatically preserve capabilities. Replay, KL/reference behavior, and retention gates still matter.
- Do not merge an insight adapter into a base model unless the user explicitly overrides the project policy.

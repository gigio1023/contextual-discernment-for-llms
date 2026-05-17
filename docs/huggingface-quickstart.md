---
date: 2026-05-14
purpose: "Re-onboard to Hugging Face for this repo."
scope: "Hub auth, local environment, TRL/PEFT/Transformers setup, safety checks"
---

# Hugging Face Quickstart

## Auth

Official `huggingface_hub` docs use the `hf` CLI.

```bash
hf auth login
```

For non-interactive use:

```bash
hf auth login --token "$HF_TOKEN"
```

Verify from Python:

```bash
uv run python -c "from huggingface_hub import whoami; print(whoami()['name'])"
```

Do not put real tokens in `.env.example`, README files, notebooks, configs, or git history.

## Local Environment

```bash
uv venv --python 3.11
uv sync --extra dev
```

For Linux GPU machines:

```bash
uv sync --extra dev --extra gpu
```

Mac is useful for data work, prompt/eval scaffolding, and notebooks. LLM operation testing for this project must run through `test.ipynb` on an actual GPU runtime, not local Ollama. Serious QLoRA/GRPO work should be planned on Linux GPU instances.

Colab can be used as an opportunistic Linux GPU runtime. Start with `test.ipynb`, then follow `docs/training/colab-runtime-strategy-v0.md` before running any GPU-backed workflow.

## What To Reverify Before Running Anything Expensive

Before writing or running training scripts, re-check official docs for:

- model card license, gated access, and intended use
- tokenizer and chat template behavior
- max context and special tokens
- TRL trainer APIs
- PEFT/LoRA and quantization support
- vLLM/Unsloth support for the selected model
- GPU price and availability

Do not rely on old notes for exact library versions or prices.

## Current Stack Preference

The initial stack should be:

- `transformers` for model/tokenizer loading and chat templates
- `datasets` for dataset IO and splits
- `peft` for LoRA/QLoRA
- `trl` for SFT/DPO/GRPO trainers
- `vllm` only on Linux GPU when rollout serving is needed
- `bitsandbytes` only on Linux GPU for 4-bit training

## Training Is Not the First Milestone

This repo should create the three gates first:

- `Brain Insight Eval v0`
- `Capability Retention Gate v0`
- `Personal Drift Gate + Data Pipeline v0`

Only after those exist should a training script be more than a scaffold.

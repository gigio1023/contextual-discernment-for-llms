---
date: 2026-05-14
purpose: "Operational Hugging Face stack notes for agents."
scope: "Hub auth, Transformers, Datasets, PEFT, TRL, vLLM, Unsloth"
---

# Hugging Face Stack

## Auth

Official `huggingface_hub` docs use:

```bash
hf auth login
hf auth login --token "$HF_TOKEN"
hf auth list
```

Verify from Python:

```bash
python -c "from huggingface_hub import whoami; print(whoami()['name'])"
```

Do not store real tokens in tracked files.

## Environment

Default local setup:

```bash
uv venv --python 3.11
source .venv/bin/activate
uv pip install -e ".[dev]"
```

Linux GPU extras:

```bash
uv pip install -e ".[gpu]"
```

## Libraries

| Library | Role |
|---------|------|
| `huggingface_hub` | auth, model/dataset download, uploads |
| `transformers` | model/tokenizer loading, chat templates, quantization config |
| `datasets` | dataset loading, mapping, filtering, train/eval splits |
| `peft` | LoRA/QLoRA adapter setup |
| `trl` | SFTTrainer, DPOTrainer, GRPOTrainer, reward/preference workflows |
| `vllm` | rollout serving for GRPO or efficient generation on Linux GPU |
| `bitsandbytes` | 4-bit/NF4 training on Linux GPU |
| `liger-kernel` | optional performance kernels, verify model/support first |

## Current Official-Docs Snapshot

Verified on 2026-05-14 via Context7/Hugging Face docs:

- `hf auth login` is the current CLI login path.
- TRL documents SFT with `SFTTrainer`/`SFTConfig`.
- TRL documents PEFT/QLoRA integration with `peft.LoraConfig` and Transformers `BitsAndBytesConfig`.
- TRL documents GRPO with `GRPOTrainer`/`GRPOConfig` and vLLM server-mode options.

Reverify if more than 30 days have passed or if a specific model/library version matters.

## Model Card Checklist

Before using a model:

- license
- gated access
- intended use and restrictions
- tokenizer and chat template
- max context and generation length
- quantization compatibility
- tool-use/function-call format, if relevant
- architecture quirks such as MoE, hybrid attention, or special reasoning modes

## Safe Upload Rules

Do not upload:

- private data
- adapters trained on private data
- eval answers
- checkpoints
- logs with private prompts

If upload is needed later, create a separate release checklist first.

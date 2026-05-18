---
date: 2026-05-16
type: training-infrastructure
purpose: "Define how Google Colab should be used for this project before any paid or GPU-backed run."
scope: "Runtime diagnostics, allowed Colab work, GPU suitability, TPU boundary, and notebook hygiene"
status: draft-v0
related:
  - docs/huggingface-quickstart.md
  - docs/evals/no-weight-baseline-v0.md
  - docs/training/adapter-reranker-pilot-readiness-v0.md
  - test.ipynb
---

# Colab Runtime Strategy v0

## 2026-05-18 Status

Colab T4 is acceptable for diagnostics, one-item smoke tests, and tiny public-synthetic runs. Treat it as constrained for long-context multi-sample agentic episode evaluation; provider-backed inference or A100-class hardware may be required for decision-quality runs.

## Purpose

Colab is useful for this project, but it should be treated as an opportunistic execution environment, not as durable infrastructure.

The first use is runtime inspection through:

```text
test.ipynb
```

That notebook checks Colab, CUDA, GPU model, VRAM, PyTorch CUDA support, `uv`, and whether the Hugging Face training stack is already installed. It also runs a small fp16 CUDA smoke check so a T4-class runtime proves that the GPU is actually being used. It does not start training.
It writes a local runtime report:

```text
/content/contextual_discernment_colab_runtime_report.json
```

LLM operation testing for this project must run through `test.ipynb` on an actual GPU runtime. Do not use local Ollama runs as operation-test or model evidence.

and a CUDA smoke report:

```text
/content/contextual_discernment_colab_t4_cuda_smoke.json
```

Classify that report with:

```bash
uv run --no-sync python scripts/training/check_colab_runtime_report.py \
  --report /content/contextual_discernment_colab_runtime_report.json \
  --output-file /content/contextual_discernment_colab_runtime_check.json
```

## VS Code Colab Kernel Path

When this repo is open in VS Code and `test.ipynb` is connected to a Colab-backed Jupyter kernel, prefer that path for GPU-backed operation testing. Treat the kernel as an ephemeral Colab runtime, not as local machine state.

Operational rules:

1. Before using notebook output as evidence, confirm the active notebook kernel is still connected and that `test.ipynb` reports a CUDA GPU.
2. Colab-backed kernels can disconnect automatically. If a run fails, stalls, or reports CPU-only unexpectedly, check the kernel connection before changing scripts, configs, or research conclusions.
3. If the kernel disconnected, reconnect a new Colab kernel and rerun runtime diagnostics and the CUDA smoke path. Do not assume packages, files under `/content`, or model cache survived the disconnect.
4. A T4-class GPU is acceptable for the current Anti-Pseudo-Depth no-weight micro-study and CUDA smoke evidence. Record the actual GPU name from the runtime report rather than assuming T4 availability.
5. In Codex Desktop, Computer Use may be used to inspect VS Code, select or reconnect the notebook kernel, and verify the notebook is attached to a Colab GPU session when the user has made that workflow available.
6. If reconnection is not possible, record the blocker as a runtime-access blocker and preserve the exact next notebook cell or artifact path instead of expanding scaffolds.

## Current Position

As of 2026-05-16, the recommended Colab use is:

1. Runtime and package diagnostics.
2. Data and eval script smoke checks.
3. No-weight generation or judge batches when local hardware is insufficient.
4. Small public-synthetic QLoRA smoke runs only after the no-weight and data gates say the project is ready for that scaffold.
5. No private-data training, no adapter merge, and no committed Colab outputs containing tokens, private paths, or generated private data.

Colab should not be the first place where the project jumps into adapter training. The same gates still apply:

- Brain Insight Eval v0
- Capability Retention Gate v0
- Personal Drift Gate + Data Pipeline v0
- no-weight baseline report
- preference dataset readiness for reranker work

## Runtime Classes

| Runtime found by `test.ipynb` | Recommended use | Not recommended |
|---|---|---|
| CPU only | Schema checks, data scripts, tiny notebook edits | LLM training |
| T4-class GPU, roughly 16 GB VRAM | Unsloth/QLoRA smoke checks on small 1.5B-7B models, short sequence lengths, batch size 1 | Serious adapter claims, GRPO, vLLM rollout training |
| L4/V100-class GPU | More comfortable 7B QLoRA pilot checks, limited DPO experiments after gates | Treating a single run as strong evidence |
| A100-class GPU | First serious 7B/14B QLoRA adapter or reranker pilot, after readiness gates | Skipping no-weight baseline or retention/drift gates |
| TPU runtime | Separate research path only | Default Unsloth/QLoRA path |

The default project path is NVIDIA GPU plus PyTorch, TRL, PEFT, and Unsloth. TPU work would require a separate `torch-xla` or JAX-oriented plan and separate validation.

## T4 Smoke Path

A Colab T4 session should first pass the CUDA smoke cell in `test.ipynb` or the equivalent command:

```bash
uv run --no-sync python scripts/training/colab_t4_cuda_smoke.py \
  --output-file /content/contextual_discernment_colab_t4_cuda_smoke.json
```

The smoke check performs real fp16 CUDA matrix multiplication and records elapsed time, estimated throughput, and peak allocated GPU memory. If this fails, do not install the training stack or run a model. Fix the Colab runtime selection first.

After the smoke passes, the notebook can optionally install Unsloth, TRL, PEFT, Accelerate, bitsandbytes, and xformers with `uv pip install --system`. Keep that install step separate from the smoke check because package installation changes the runtime and can fail for reasons unrelated to GPU availability.

For no-weight LLM operation checks, use the optional Anti-Pseudo-Depth section in `test.ipynb` after the CUDA smoke passes. The historical APD setting is `Qwen/Qwen2.5-Coder-7B-Instruct` loaded in 4-bit mode so a T4-class runtime can reproduce the completed frozen instruction/coding-model baseline. Treat that model as a legacy T4 smoke or reproducibility baseline, not as the default for the next decision-quality study. Use `Qwen/Qwen2.5-Coder-1.5B-Instruct` only as a wiring fallback when the 7B path cannot load; record that fallback as operation-test evidence rather than as the final study result. The strict evidence-package gate rejects the 1.5B fallback when `--require-real-model` is used.

As of the corrected 2026-05-18 model refresh, T4 feasibility is the hard constraint for the next local no-weight study. Start with one-item 4-bit text-only smoke checks for `Qwen/Qwen3.5-4B` and `Qwen/Qwen3.5-9B`. `deepseek-ai/DeepSeek-V4-Flash` and `Qwen/Qwen3.6-27B` are provider or larger-GPU candidates, not T4-local defaults.

That section installs the minimal Transformers inference stack by default, then calls `scripts/evals/run_transformers_chat_batch.py`, which requires CUDA and writes provider-neutral generation or judge JSONL outputs that can be validated by the existing eval pipeline. The notebook copies `runtime-report.json` and `cuda-smoke-report.json` into the run directory, writes `runtime-check.json` with `scripts/training/check_colab_runtime_report.py`, writes `review-sheet.md` for manual miss analysis, and the final evidence-package gate should be run with `--require-gpu-runtime` for this path. After the manual review fields and `study-record.md` decision are complete, use the notebook's optional "APD Post-Review Finalization" cell to apply the review sheet, run the finalizer, and write the evidence bundle. The post-review cell relies on the underlying scripts' command-log writes and avoids extra notebook wrapper rows for those steps, so the final command-log hash stays tied to the evidence package.

## Why Availability Must Be Checked Live

Colab resources are dynamic. Google's Colab FAQ says resource limits, runtime lifetime, GPU types, and availability vary over time; premium GPUs are subject to availability. Therefore this repo should not encode assumptions such as "Colab Pro guarantees A100."

Use the notebook output as the source of truth for the current session:

```text
CUDA GPU: <name> (<VRAM> GB VRAM), bf16_supported=<true-or-false>
```

Then decide whether the session can run only diagnostics, a tiny smoke run, or a real pilot.
The checker records that decision as one of:

- `diagnostics_only`
- `smoke_capable`
- `limited_pilot_candidate`
- `serious_pilot_candidate`

## Unsloth Boundary

The Unsloth documentation describes Colab as a supported environment and identifies T4 as a common free Colab GPU. Its current requirements also frame training around NVIDIA GPUs with CUDA capability 7.0 or newer, including T4 and A100-class devices.

For this repo, that means:

- T4 is acceptable for install checks and small public-synthetic QLoRA smoke runs.
- A100-class sessions are the preferred target for any serious pilot.
- TPU is not the default path for Unsloth/QLoRA here.
- Exact Unsloth, TRL, PEFT, Transformers, CUDA, and bitsandbytes behavior must be rechecked immediately before a real run.

## Notebook Hygiene

Do not save or commit notebook outputs that include:

- Hugging Face tokens or API keys
- private file paths
- raw personal data
- private decision traces
- generated private datasets
- checkpoints, adapters, optimizer states, or model weights

Colab notebooks can save outputs, and shared notebooks include their saved contents. Keep output omission enabled when working with anything sensitive.

Avoid using Colab AI features with private repo data or personal brain material. Google's Colab FAQ states that generative AI feature prompts, related code, generated output, feature usage, and feedback may be collected and reviewed, and warns users not to include sensitive or personal information.

## Commands From Colab

Use `uv` for Python workflows inside Colab as well:

```bash
uv run --no-sync python scripts/data/validate_training_jsonl.py \
  --format preference \
  data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl
```

For repo work from a Colab VM, prefer cloning a clean branch or uploading only public-synthetic artifacts. Do not mount a private Drive folder unless the task specifically needs it and the files are excluded from git.

## Sources To Recheck

- [Google Colab FAQ](https://research.google.com/colaboratory/faq.html)
- [Colab paid plan page](https://colab.research.google.com/signup)
- [Unsloth Google Colab documentation](https://unsloth.ai/docs/get-started/install/google-colab)
- [Unsloth requirements](https://unsloth.ai/docs/get-started/fine-tuning-for-beginners/unsloth-requirements)

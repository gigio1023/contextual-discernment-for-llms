---
date: 2026-05-17
type: real-run-readiness
purpose: "Record current readiness and blockers for the first real Anti-Pseudo-Depth no-weight micro-study."
scope: "credentials, Colab GPU runtime policy, prompt-contract gate, and exact next run commands"
status: draft-v0
related:
  - docs/research/no-weight-micro-study-v0.md
  - docs/research/anti-pseudo-depth-prompt-contract-audit-v0.md
  - docs/evals/no-weight-baseline-v0.md
  - docs/training/colab-runtime-strategy-v0.md
  - test.ipynb
---

# Anti-Pseudo-Depth Real-Run Readiness v0

## 2026-05-18 Agenda Status

This readiness note is historical for the APD static run path. The active project objective is the agentic contextual judgment episode benchmark. Use the APD run path only as a reproducibility precedent or fallback smoke, not as the next project-level goal.

## Status

The 20-item Anti-Pseudo-Depth micro-study is ready up to model execution. The current blocker for the intended Hugging Face Inference Providers run is missing credentials.

As of 2026-05-17, these environment variables were checked without printing secret values:

| Variable | Status |
|----------|--------|
| `HF_TOKEN` | missing |
| `OPENAI_API_KEY` | missing |
| `ANTHROPIC_API_KEY` | missing |
| `GOOGLE_API_KEY` | missing |
| `GEMINI_API_KEY` | missing |
| `TOGETHER_API_KEY` | missing |
| `FIREWORKS_API_KEY` | missing |
| `GROQ_API_KEY` | missing |

## Runtime Policy

LLM operation testing for this project must use `test.ipynb` on an actual GPU runtime. Do not use local Ollama runs as operation-test or model evidence.

The allowed runtime path before a real model run is:

1. Open `test.ipynb` in Colab.
2. Select an NVIDIA GPU runtime.
3. Run the runtime inspection and fp16 CUDA smoke cells.
4. Save the generated reports:
   - `/content/contextual_discernment_colab_runtime_report.json`
   - `/content/contextual_discernment_colab_t4_cuda_smoke.json`
5. Classify the runtime report with `scripts/training/check_colab_runtime_report.py`.
6. Only after the GPU smoke passes, run model loading or no-weight inference checks.

This policy keeps runtime evidence tied to actual CUDA execution rather than local CPU or small local-model behavior.

`test.ipynb` now includes an optional "Anti-Pseudo-Depth GPU No-Weight Micro-Study" section. It is disabled by default. When `RUN_APD_GPU_MICRO_STUDY = True`, the notebook requires the runtime report and passing CUDA smoke report, installs the minimal Transformers inference stack by default, classifies the runtime with `scripts/training/check_colab_runtime_report.py`, uses `scripts/evals/run_transformers_chat_batch.py` on the active Colab CUDA runtime to run the 20-item A0/A2/A3 no-weight path, and writes the standard manifest, prompt-contract report, command log, copied runtime reports, runtime classification report, run report, item-results files, review queue, review sheet, and study-readiness artifacts. The historical APD model setting is `Qwen/Qwen2.5-Coder-7B-Instruct` in 4-bit mode for T4-class feasibility. If it must be reduced to `Qwen/Qwen2.5-Coder-1.5B-Instruct`, treat that run as a wiring fallback unless the study record explicitly argues why the smaller model is an acceptable research target. The strict evidence-package gate rejects that 1.5B fallback as decision-quality evidence when `--require-real-model` is used. The final evidence gate checks that the command log contains the expected runtime classification, APD materialization, A0/A2 generation, A0/A2/A3 judging, reporting commands, and review-sheet command. It also checks that the recorded Transformers `--model`, `--torch-dtype`, and `--load-in-4bit` arguments match the manifest model and runtime metadata, and that manifest runtime artifact links point to the current run directory's runtime reports. This remains the approved LLM operation-test path for reproducing the local T4 no-weight study, but the 2026-05-18 model refresh moves the next decision-quality study to provider-backed modern models.

## HF Provider Preflight

The intended HF preflight remains:

```bash
uv run --no-sync python scripts/evals/run_no_weight_http_baseline.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --created-at 2026-05-17 \
  --run-id hf-anti-pseudo-depth-micro-study-preflight-2026-05-17 \
  --provider hf-inference-providers \
  --generation-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --judge-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --generation-api-key-env HF_TOKEN \
  --judge-api-key-env HF_TOKEN \
  --generation-model Qwen/Qwen3.5-9B \
  --judge-model Qwen/Qwen3.5-4B \
  --preflight-only
```

Current result:

```text
error: HF_TOKEN is not set
```

## Current Verified Artifacts

The local mock run remains the complete plumbing artifact:

```text
experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/
```

Verified status:

- seed quality gate: pass
- failure taxonomy gate: pass
- lexical decontamination gate: pass
- prompt contract: pass
- mock report generated: yes
- study record generated: yes
- review queue generated: yes
- study readiness: `not_ready`

The mock run is not research evidence because its model and judge outputs are deterministic placeholders.

## Decision

Do not use local Ollama runs as operation-test or model evidence.

The next valid research step is either:

- set `HF_TOKEN`, run the HF preflight command above, then run the same command without `--preflight-only` if it passes; or
- use the optional Anti-Pseudo-Depth section in `test.ipynb` on a real Colab GPU runtime, preserving the runtime reports and generated run artifacts.

After a real GPU run, fill the notebook-generated `review-sheet.md`, apply it back to `review-queue.jsonl`, and complete `study-record.md`. Use `--command-log experiments/no_weight_baseline_v0/<run-id>/run-command-log.jsonl` on the review-sheet apply command so the post-review update is preserved with the notebook commands. Then run `scripts/evals/finalize_micro_study_package.py` with the micro-study config, taxonomy, `--command-log`, `--require-real-model`, `--require-command-log`, and `--require-gpu-runtime`. It regenerates miss analysis, study readiness, and the final evidence-package report in order, including a config-provenance check against the supplied micro-study config. In Colab, the optional "APD Post-Review Finalization" notebook cell applies the review sheet, runs the finalizer, and packages the evidence bundle in sequence after the manual fields are complete. When `evidence-package.json` has status `ready`, run `scripts/evals/package_micro_study_evidence_bundle.py --run-dir experiments/no_weight_baseline_v0/<run-id> --require-ready --overwrite` before leaving Colab so the run directory and manifest-referenced config/eval files can be transferred together. The study should not support a next-branch decision until `evidence-package.json` has status `ready`.

Do not expand datasets, train adapters, train rerankers, or start RL until the real no-weight micro-study produces item-level results, manual miss analysis, critique, study-readiness output, and one explicit next-branch decision.

---
date: 2026-05-14
purpose: "Allow a fresh Codex or Claude Code session to continue without rereading the entire brain repo."
scope: "Session transfer and next actions"
---

# Session Handoff

## What This Repo Is

This is a new standalone repo at:

```text
/Users/naem1023/git/contextual-discernment-for-llms
```

It contains the full research imported from the brain repo, local agent instructions, a Hugging Face post-training skill, and an ML Intern-inspired research operating model.

It now also contains a durable project goal prompt and a project research skill that integrates ML Intern's harness with Archora-style hypothesis, validation, counterargument, stats, peer-review, and synthesis checks.

## Current Best Summary

Read:

```text
docs/research/research-goal-prompt-v0.md
docs/training/ml-intern-harness-adaptation-v0.md
docs/research/research-process-review-v0.md
research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md
```

The goal prompt states the active objective; the integrated memo remains the historical synthesis to use when older notes conflict.

For persistent goal continuation, also read:

```text
docs/research/persistent-goal-state-v0.md
docs/research/current-research-state-v0.json
```

The JSON state packet records the active bounded batch, phase, blocker, next decisive artifact, strict gate command, and completion gate. Use it to resume without repeating broad scans or expanding scaffolds when the next step is a real run artifact.

## What Not To Do Yet

- Do not start RL.
- Do not train an adapter.
- Do not create a reward model from personal decision logs.
- Do not merge adapters into base models.
- Do not put private data, tokens, checkpoints, or generated personal datasets into git.

## Next Work

Before designing training data or configs, read:

```text
docs/research/research-goal-prompt-v0.md
docs/research/research-process-review-v0.md
docs/research/hypothesis-registry-v0.md
docs/research/ml-intern-direction-review-v0.md
docs/research/literature-anchor-anti-pseudo-depth-v0.md
docs/research/no-weight-micro-study-v0.md
docs/evals/validation-protocol-v0.md
docs/training/model-basis-and-training-targets.md
docs/training/no-weight-pilot-model-selection-v0.md
docs/training/no-weight-real-inference-candidates-v0.md
docs/training/colab-runtime-strategy-v0.md
docs/training/ml-intern-harness-adaptation-v0.md
docs/training/adapter-reranker-pilot-readiness-v0.md
docs/training/reranker-candidate-pool-v0.md
```

Before drafting evals, read:

```text
docs/evals/benchmark-landscape-and-custom-evals.md
docs/evals/anti-pseudo-depth-bench-v0.md
docs/evals/brain-insight-eval-v0.md
docs/evals/counterframe-anti-sycophancy-bench-v0.md
docs/evals/capability-retention-gate-v0.md
docs/data/personal-drift-gate-and-data-pipeline-v0.md
docs/evals/no-weight-baseline-v0.md
```

At minimum, these three gates must have working runners before any model update:

1. `Brain Insight Eval v0`
2. `Capability Retention Gate v0`
3. `Personal Drift Gate + Data Pipeline v0`

The benchmark strategy now recommends completing the 20-item `Anti-Pseudo-Depth Micro-Study v0` first. Only scale `Anti-Pseudo-Depth Bench v0` if the study-readiness record and miss taxonomy justify it. `Brain Insight Eval v0`, `Counterframe / Anti-Sycophancy Bench v0`, the capability retention smoke gate, and the personal drift smoke gate remain required before any training claim.

Recommended file locations:

```text
docs/evals/anti-pseudo-depth-bench-v0.md
docs/evals/brain-insight-eval-v0.md
docs/evals/counterframe-anti-sycophancy-bench-v0.md
docs/evals/capability-retention-gate-v0.md
docs/data/personal-drift-gate-and-data-pipeline-v0.md
```

Current executable eval scaffolds:

```text
scripts/evals/evaluate_pairwise_gold.py
scripts/evals/check_eval_seed_quality.py
scripts/evals/check_eval_failure_taxonomy.py
scripts/evals/materialize_no_weight_baseline_run.py
scripts/evals/materialize_no_weight_from_config.py
scripts/evals/micro_study_artifacts.py
scripts/evals/prepare_micro_study_review_queue.py
scripts/evals/run_no_weight_mock_smoke.py
scripts/evals/run_no_weight_http_baseline.py
scripts/evals/prepare_pairwise_judge_batch.py
scripts/evals/prepare_generation_batch.py
scripts/evals/prepare_generated_answer_judge_batch.py
scripts/evals/prepare_reranker_candidate_pool_batch.py
scripts/evals/check_micro_study_record_readiness.py
scripts/evals/check_pilot_promotion_readiness.py
scripts/evals/report_no_weight_baseline.py
scripts/evals/run_generation_batch.py
scripts/evals/run_judge_batch.py
scripts/evals/score_reranker_candidate_pool.py
scripts/evals/validate_generation_outputs.py
scripts/evals/write_micro_study_record.py
```

Current executable data scaffolds:

```text
scripts/data/check_decontamination.py
scripts/data/check_semantic_overlap.py
scripts/data/build_reranker_candidate_pool.py
scripts/data/materialize_reranker_candidate_pool_from_config.py
scripts/data/audit_preference_labels.py
scripts/data/check_preference_dataset_readiness.py
scripts/data/check_preference_workplan_coverage.py
scripts/data/materialize_preference_workplan.py
scripts/data/validate_training_jsonl.py
```

Current executable training/runtime scaffolds:

```text
scripts/training/check_colab_runtime_report.py
scripts/training/colab_t4_cuda_smoke.py
```

Current config anchors:

```text
configs/eval_taxonomies/anti_pseudo_depth_v0.json
configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json
configs/no_weight_baseline_v0/public_synthetic_smoke.json
configs/preference_dataset_v0/public_synthetic_reranker_pilot_workplan.json
configs/reranker_candidate_pool_v0/public_synthetic_eval_pool.json
```

The preference config materializes a 300-item public-synthetic authoring workplan. The workplan is not training data. The reranker candidate-pool config materializes a held-out eval-derived selection pool; it is also not training data. The Anti-Pseudo-Depth taxonomy validates eval `failure_type` values before the seed is expanded.

Current workplan-linked public preference seed batch:

```text
data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl
```

It has 12 authored rows, covers 12 of 300 work items, passes schema validation, workplan coverage, label audit, and lexical decontamination, but remains below reranker pilot readiness thresholds.

Run Python commands through `uv`, for example:

```bash
uv run --no-sync python scripts/evals/<script>.py
```

No-weight baseline run artifacts belong under:

```text
experiments/no_weight_baseline_v0/<run-id>/
```

Current public eval seed:

```text
data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
data/evals/brain_insight_v0/public_synthetic_seed.jsonl
data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl
data/evals/capability_retention_v0/public_synthetic_seed.jsonl
data/evals/personal_drift_v0/public_synthetic_seed.jsonl
```

Each public synthetic seed file currently has 20 rows. That is enough for pilot plumbing and readiness checks, but not enough for model-improvement claims.

The current ML Intern direction review is `docs/research/ml-intern-direction-review-v0.md`. Its main shift is: do not optimize for dataset size or training scaffolds yet; optimize for one paper-ready evidence loop.

The canonical goal prompt is `docs/research/research-goal-prompt-v0.md`. Its central question is how to measure and improve context-sensitive value judgment: where strong models fail on high-context, under-specified, partly normative questions; how those failures can be quantified without false precision; and which interventions reduce them without damaging retained capabilities. The current default experiment is the Anti-Pseudo-Depth micro-study: A0 direct answer versus A2 structured judgment scaffold versus A3 verifier-guided selection, 20 public-synthetic items, manual miss taxonomy, study-readiness gate, critique, and one next-branch decision.

The current Ralph-lite state packet is `docs/research/current-research-state-v0.json`. Its active phase is `waiting_for_runtime`; the next decisive artifact is:

```text
experiments/no_weight_baseline_v0/<run-id>/evidence-package.json
```

If no new real evidence package exists, do not repeat local scans or build extra scaffolding. State the blocker and preserve the exact next artifact path. If a new evidence package exists, run the strict package gate and let the result drive the next decision.

The next research step is the 20-item no-weight micro-study in `docs/research/no-weight-micro-study-v0.md`, anchored by `docs/research/literature-anchor-anti-pseudo-depth-v0.md`. Use it to decide whether the immediate bottleneck is eval item quality, no-weight prompting, candidate selection, or retention mode routing. Config-driven mock and HTTP runs now auto-write `study-record.md`, `review-queue.jsonl`, and `study-readiness.json` when the config declares `micro_study`; the study remains blocked until manual miss review completes.

The prompt and batch contract for that micro-study is recorded in `docs/research/anti-pseudo-depth-prompt-contract-audit-v0.md`. It confirms that approved runners send normalized `messages` rather than full batch rows, that hidden candidate and answer-key schema fields are not present in prompt messages, and that the remaining real-run blocker is a missing provider token such as `HF_TOKEN`.

The current credential and runtime readiness note is `docs/research/anti-pseudo-depth-real-run-readiness-v0.md`. It records that no API-key environment variable is currently available and that LLM operation testing must use `test.ipynb` on an actual GPU runtime, not local Ollama.

If this repo is open in VS Code and `test.ipynb` is attached to a Colab-backed Jupyter/ipykernel session, prefer that path for the current GPU run. Colab kernels can disconnect automatically, so a fresh session should first verify the active kernel, rerun notebook runtime diagnostics and CUDA smoke, and assume `/content` files and installed packages may be gone after reconnecting. In Codex Desktop, Computer Use may be used to inspect VS Code and reconnect/select the Colab GPU kernel when this workflow is available.

A full real no-weight HTTP baseline run is blocked until a provider token is available in the environment, for example `HF_TOKEN` for Hugging Face Inference Providers. Run `scripts/evals/run_no_weight_http_baseline.py` with endpoint, model, and token-env arguments plus `--preflight-only` before spending inference calls.

Colab is available as an opportunistic runtime. Use `test.ipynb` first to inspect the active GPU, CUDA, PyTorch, `uv`, and stack state. It also runs a real fp16 CUDA smoke check so T4 usage is verified rather than inferred from runtime selection. It writes `/content/contextual_discernment_colab_runtime_report.json` and `/content/contextual_discernment_colab_t4_cuda_smoke.json`; classify the runtime report with `scripts/training/check_colab_runtime_report.py`. The notebook also has an optional Anti-Pseudo-Depth GPU no-weight micro-study section, disabled by default, which is the approved LLM operation-test path for reproducing the local A0/A2/A3 T4 study and writes `run-command-log.jsonl`, `runtime-report.json`, `runtime-check.json`, `cuda-smoke-report.json`, `item-results.jsonl`, and `item-results.md` for command, runtime, and item-level audit. Its historical APD model is `Qwen/Qwen2.5-Coder-7B-Instruct` in 4-bit mode; use `Qwen/Qwen2.5-Coder-1.5B-Instruct` only as a wiring fallback unless the study record explicitly justifies the smaller model. The corrected 2026-05-18 model refresh makes T4 feasibility the hard constraint for the next local no-weight study: first smoke `Qwen/Qwen3.5-4B`, then `Qwen/Qwen3.5-9B`, and promote only a model that leaves enough memory headroom for repeated A0/A2/A2-k/A3 execution. `deepseek-ai/DeepSeek-V4-Flash` and `Qwen/Qwen3.6-27B` are provider or larger-GPU candidates, not T4-local defaults. The strict evidence-package gate rejects that 1.5B fallback when `--require-real-model` is used, verifies that Transformers command `--model`, `--torch-dtype`, and `--load-in-4bit` arguments match the manifest model and runtime metadata, and checks that manifest runtime artifact links point to the current run directory's runtime reports. For manual review, use `scripts/evals/micro_study_review_sheet.py write` to create `review-sheet.md`, fill it, and use `micro_study_review_sheet.py apply` to update `review-queue.jsonl`. After manual review, run `scripts/evals/finalize_micro_study_package.py --require-real-model --require-command-log --require-gpu-runtime` to regenerate miss analysis, study readiness, and `evidence-package.json`; the finalizer also checks manifest config provenance against the supplied config. Only a `ready` evidence package can support a next-branch decision. Follow `docs/training/colab-runtime-strategy-v0.md`; T4 is appropriate for diagnostics and tiny public-synthetic QLoRA smoke checks, while A100-class sessions or provider-backed inference are scale-up paths after gates pass.

The Hugging Face `ml-intern` repo has been cloned separately at `/Users/naem1023/git/ml-intern` for harness reference. Do not run it directly for this project by default. Instead, follow `docs/training/ml-intern-harness-adaptation-v0.md` as the primary research operating model: hypothesis first, literature and working examples, data audit, model/runtime validation, tiny smoke path, one experiment before any batch, miss analysis, and paper-ready notes. Avoid automatic private trace export.

## Agent Skill

Use:

```text
.agents/skills/contextual-discernment-research/SKILL.md
```

for research goal framing, hypothesis design, validation planning, ablation design, miss analysis, critique, and paper-ready notes. This skill applies the ML Intern operating model together with Archora-derived research checks.

Use:

```text
.agents/skills/hf-post-training/SKILL.md
```

for Hugging Face, TRL, Transformers, PEFT, DPO, GRPO, vLLM, LoRA/QLoRA, datasets, or eval harness work.

That skill is an execution guardrail under the ML Intern operating model, not the top-level strategy.

## Public Name

Use:

```text
Contextual Discernment for LLMs
```

Avoid:

- value judgment RL
- career advice model
- personal coach

Those are either historical labels or too narrow.

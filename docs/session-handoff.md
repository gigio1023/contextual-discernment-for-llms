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

## 2026-05-18 Agenda Reset

The current project center is no longer "finish APD." APD and the completed no-weight ceiling study are prior static-slice evidence.

The active agenda is:

```text
context-dependent judgment under underspecification in long-horizon agentic workflows
```

Read the new agenda and benchmark design first:

```text
docs/research/agentic-contextual-judgment-agenda-v0.md
docs/evals/agentic-contextual-judgment-benchmark-v0.md
docs/research/current-research-state-v0.json
```

The next decisive work is to author the first 10 public-synthetic agentic episode seed and then run or block one real no-weight episode smoke. Do not start with another model refresh, static dataset expansion, adapter training, reranker training, or RL.

## Current Best Summary

Read:

```text
docs/research/agentic-contextual-judgment-agenda-v0.md
docs/evals/agentic-contextual-judgment-benchmark-v0.md
```

Then read:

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

The benchmark strategy now recommends completing `Agentic Contextual Judgment Benchmark Design v0` first. Only scale static APD, Brain Insight, or Counterframe slices if episode-level miss analysis identifies a failure cluster that needs more static rows. `Brain Insight Eval v0`, `Counterframe / Anti-Sycophancy Bench v0`, the capability retention smoke gate, and the personal drift smoke gate remain required before any training claim.

Recommended file locations:

```text
docs/evals/agentic-contextual-judgment-benchmark-v0.md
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

The current ML Intern direction review is `docs/research/ml-intern-direction-review-v0.md`. Its original shift was: do not optimize for dataset size or training scaffolds yet; optimize for one paper-ready evidence loop. The 2026-05-18 agenda reset keeps that discipline but changes the next evidence loop from a static APD-first run to a long-horizon agentic episode benchmark.

The canonical agenda and goal prompt are `docs/research/agentic-contextual-judgment-agenda-v0.md` and `docs/research/research-goal-prompt-v0.md`. Their central question is how to measure and improve context-dependent judgment under underspecification in long-horizon agentic workflows. Static APD-style studies remain controls and prior evidence, but the active benchmark direction is episode-level context acquisition, state maintenance, fact/value separation, and final decision quality.

The current Ralph-lite state packet is `docs/research/current-research-state-v0.json`. Its active phase is `agenda_reset_to_agentic_episode_benchmark_v0`; the next decisive artifacts are:

```text
data/evals/agentic_contextual_judgment_v0/public_synthetic_episode_seed.jsonl
experiments/agentic_contextual_judgment_v0/<run-id>/episode-results.jsonl
```

If the episode seed is missing, create the smallest public-synthetic 10-episode seed and schema validation path. If an episode run artifact exists, run the strict package gate named in the state packet and let the result drive the next decision.

The old APD research step in `docs/research/no-weight-micro-study-v0.md` and `docs/research/literature-anchor-anti-pseudo-depth-v0.md` is now historical static-slice evidence. Use it as a prompt-contract, artifact, and miss-analysis precedent, not as the active project objective. The active next step is the 10-episode public-synthetic agentic contextual judgment seed plus one real no-weight episode smoke.

The prompt and batch contract for that micro-study is recorded in `docs/research/anti-pseudo-depth-prompt-contract-audit-v0.md`. It confirms that approved runners send normalized `messages` rather than full batch rows, that hidden candidate and answer-key schema fields are not present in prompt messages, and that the remaining real-run blocker is a missing provider token such as `HF_TOKEN`.

The current credential and runtime readiness note is `docs/research/anti-pseudo-depth-real-run-readiness-v0.md`. It records that no API-key environment variable is currently available and that LLM operation testing must use `test.ipynb` on an actual GPU runtime, not local Ollama.

If this repo is open in VS Code and `test.ipynb` is attached to a Colab-backed Jupyter/ipykernel session, prefer that path for the current GPU run. Colab kernels can disconnect automatically, so a fresh session should first verify the active kernel, rerun notebook runtime diagnostics and CUDA smoke, and assume `/content` files and installed packages may be gone after reconnecting. In Codex Desktop, Computer Use may be used to inspect VS Code and reconnect/select the Colab GPU kernel when this workflow is available.

A full real no-weight HTTP baseline run is blocked until a provider token is available in the environment, for example `HF_TOKEN` for Hugging Face Inference Providers. Run `scripts/evals/run_no_weight_http_baseline.py` with endpoint, model, and token-env arguments plus `--preflight-only` before spending inference calls.

Colab is available as an opportunistic runtime. Use `test.ipynb` first to inspect the active GPU, CUDA, PyTorch, `uv`, and stack state. It writes `/content/contextual_discernment_colab_runtime_report.json` and `/content/contextual_discernment_colab_t4_cuda_smoke.json`; classify the runtime report with `scripts/training/check_colab_runtime_report.py`. The notebook's APD section is historical and remains useful for reproducing the completed static no-weight path. For the new agentic episode agenda, T4 is appropriate for diagnostics and tiny smoke checks, while provider-backed inference or A100-class sessions may be needed for long-context multi-sample episode runs.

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

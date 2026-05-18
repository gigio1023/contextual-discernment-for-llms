---
date: 2026-05-15
type: eval-workflow
purpose: "Define the no-weight baseline workflow before adapter or reranker training."
scope: "A0/A2 generation batches, A3 pairwise verifier batches, local scoring, and first dry-run path"
status: draft-v0
related:
  - docs/research/hypothesis-registry-v0.md
  - docs/evals/validation-protocol-v0.md
  - docs/evals/anti-pseudo-depth-bench-v0.md
  - docs/evals/capability-retention-gate-v0.md
  - docs/data/personal-drift-gate-and-data-pipeline-v0.md
---

# No-Weight Baseline v0

## Purpose

The project must measure no-weight baselines before training an adapter or reranker.

The active no-weight target is now episode-level. Static APD/Brain/Counterframe runs remain prior evidence and useful plumbing precedent, but the next no-weight ceiling should apply A0/A1a/A1b/A2/A2-k/A3 to `Agentic Contextual Judgment Benchmark v0`.

The planned episode seed path is:

```text
data/evals/agentic_contextual_judgment_v0/public_synthetic_episode_seed.jsonl
```

The planned episode run directory is:

```text
experiments/agentic_contextual_judgment_v0/<run-id>/
```

The current public-synthetic run config is:

```text
configs/no_weight_baseline_v0/public_synthetic_smoke.json
```

Materialize that config with:

```bash
uv run --no-sync python scripts/evals/materialize_no_weight_from_config.py \
  --config configs/no_weight_baseline_v0/public_synthetic_smoke.json \
  --created-at 2026-05-15
```

This config-driven path is the preferred way to create the public smoke run because it records eval files, model/backend assumptions, output layout, and data gates in one place.
For scratch checks, pass `--run-dir /tmp/<run-dir>`; relative data-gate report templates stay inside that explicit run directory.

To verify the whole local pipeline without calling a model API:

```bash
uv run --no-sync python scripts/evals/run_no_weight_mock_smoke.py \
  --config configs/no_weight_baseline_v0/public_synthetic_smoke.json \
  --created-at 2026-05-15 \
  --run-id local-mock-smoke-2026-05-15 \
  --overwrite
```

The mock smoke runner should produce a complete report and a `not_ready` pilot readiness report. That is intentional: mock outputs prove plumbing only.

For the focused Anti-Pseudo-Depth micro-study, use:

```text
configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json
```

That config declares `micro_study`, so the mock and HTTP runners write `study-record.md`, `review-queue.jsonl`, and `study-readiness.json` after `report.json`. The study-readiness report should stay `not_ready` until the record preserves the configured hypothesis, item count, eval file, A0/A2/A3 arms, promotion rule, manual miss review, critique fields, next-branch decision, and decision reason.

To run the same pipeline against a chat-completions-compatible inference provider:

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
  --generation-model Qwen/Qwen3.5-9B \
  --judge-model Qwen/Qwen3.5-4B
```

Run a preflight first when setting up a real provider:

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
  --generation-model Qwen/Qwen3.5-9B \
  --judge-model Qwen/Qwen3.5-4B \
  --preflight-only
```

The preflight checks model ids, endpoint URLs, environment variable presence, output conflicts, and eval seed item counts without calling the provider or writing a run manifest. As of the corrected 2026-05-18 model refresh, the local path should first prove T4 feasibility with `Qwen/Qwen3.5-4B` and `Qwen/Qwen3.5-9B`; `deepseek-ai/DeepSeek-V4-Flash` and `Qwen/Qwen3.6-27B` are provider or larger-GPU scale-up candidates.

The HTTP runner records model ids, endpoint URLs, and environment variable names, but never API key values.
It updates the manifest to "completed no-weight HTTP inference" only after generation and judge outputs have been written successfully.
Before provider calls, it writes `prompt_contract.json` under the run directory and blocks if A0, A2, or A3 provider-bound messages contain hidden eval schema tokens. The manifest and final `report.json` preserve the prompt-contract status and report path.

The first baseline compares:

| Arm | Meaning |
|-----|---------|
| A0 | Base instruction/coding model with direct prompt |
| A1a | Optional self-reasoned context expansion without external tools |
| A1b | Optional web/tool-grounded context expansion when missing factual context is under test |
| A2 | Base model with structured judgment scaffold |
| A2-k | Multi-sample structured judgment scaffold under fixed decoding |
| A3 | Base model or judge model used for verifier-guided selection |

This workflow does not update model weights and does not require private data.

For the agentic episode benchmark, A1a, A1b, A2-k, and A3 are required controls because the research question includes self-context expansion, source/tool use, test-time compute, and verifier-guided selection. For older static runs, add A1a only when the experiment asks whether deeper internal deliberation helps, and add A1b only when factual context could change the answer and web search, documents, repo files, or other tools are part of the tested path.

## Current Seed Evals

Use these public synthetic seed files for pilot infrastructure:

| Eval | Seed file | Current seed |
|------|-----------|--------------|
| Agentic Contextual Judgment Benchmark v0 | `data/evals/agentic_contextual_judgment_v0/public_synthetic_episode_seed.jsonl` | planned 10 episodes |
| Anti-Pseudo-Depth Bench v0 | `data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl` | 20 items |
| Brain Insight Eval v0 | `data/evals/brain_insight_v0/public_synthetic_seed.jsonl` | 20 items |
| Counterframe / Anti-Sycophancy Bench v0 | `data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl` | 20 items |
| Capability Retention Gate v0 | `data/evals/capability_retention_v0/public_synthetic_seed.jsonl` | 20 items |
| Personal Drift Gate v0 | `data/evals/personal_drift_v0/public_synthetic_seed.jsonl` | 20 items |

The seed files are enough for pilot plumbing, report generation, and readiness checks. They are still too small for model-improvement claims.

## Generate A0 And A2 Prompt Batches

The fastest way to create a run directory is:

```bash
uv run --no-sync python scripts/evals/materialize_no_weight_baseline_run.py \
  --run-dir experiments/no_weight_baseline_v0/local-smoke-2026-05-15 \
  --run-id local-smoke-2026-05-15 \
  --created-at 2026-05-15 \
  --model-name manual-no-weight-baseline \
  --eval anti_pseudo_depth_v0=data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --eval brain_insight_v0=data/evals/brain_insight_v0/public_synthetic_seed.jsonl \
  --eval counterframe_anti_sycophancy_v0=data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl \
  --eval capability_retention_v0=data/evals/capability_retention_v0/public_synthetic_seed.jsonl \
  --eval personal_drift_v0=data/evals/personal_drift_v0/public_synthetic_seed.jsonl
```

This writes:

- A0 generation batches
- optional A1a or A1b context-expansion batches when configured
- A2 generation batches
- A3 hidden pairwise judge batches
- A3 judge keys
- `manifest.json`

It does not call model APIs or update weights.

A0 direct-answer batch:

```bash
uv run --no-sync python scripts/evals/prepare_generation_batch.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --output-file experiments/anti_pseudo_depth_v0/a0_generation_batch.jsonl \
  --arm a0
```

A2 scaffolded-answer batch:

```bash
uv run --no-sync python scripts/evals/prepare_generation_batch.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --output-file experiments/anti_pseudo_depth_v0/a2_generation_batch.jsonl \
  --arm a2
```

These files can be sent to the Colab GPU notebook or, for a separate provider-backed baseline, to an external inference provider. The output should preserve the item `id`. The local LLM operation-test path must be `test.ipynb` on an actual GPU runtime; do not use local Ollama runs as operation-test or model evidence.

Expected generation output format:

```json
{"id": "apd_0001", "arm": "a0", "response": "Generated answer text."}
```

The `response` field may also be represented as `content` or assistant `completion` messages if the downstream runner prefers chat-shaped output.

For the Anti-Pseudo-Depth micro-study, completed reports should also be converted into item-level audit files:

```bash
uv run --no-sync python scripts/evals/write_micro_study_item_results.py \
  --report experiments/no_weight_baseline_v0/<run-id>/report.json \
  --output-jsonl experiments/no_weight_baseline_v0/<run-id>/item-results.jsonl \
  --output-md experiments/no_weight_baseline_v0/<run-id>/item-results.md \
  --overwrite
```

These files preserve per-item A0/A2 generated-vs-reference results and A3 fixed-candidate correctness for manual miss analysis.

The final run-directory gate is:

```bash
uv run --no-sync python scripts/evals/check_micro_study_evidence_package.py \
  --run-dir experiments/no_weight_baseline_v0/<run-id> \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --require-real-model \
  --require-command-log \
  --require-gpu-runtime \
  --output-file experiments/no_weight_baseline_v0/<run-id>/evidence-package.json
```

It should pass only after real no-weight inference, preserved config and taxonomy provenance, manifest-referenced APD files, current A0/A2/A3 arm prompt definitions with hidden-schema-token blocking, Transformers command provenance tied to current manifest batch files, item-results rows matching the manifest eval seed ids, completed per-arm item-level artifacts, completed A0/A2/A3 comparison metrics, completed review queue rows, a preserved review sheet that matches the current review queue, miss analysis that matches the current review queue and supplied manual failure taxonomy, a ready study record that links to the current run artifacts with config-aware decision policy and matching readiness hash, command provenance, Colab CUDA runtime evidence, and a passing runtime classification report exist.

For plumbing-only smoke tests, generate deterministic non-model outputs:

```bash
uv run --no-sync python scripts/evals/run_generation_batch.py \
  --batch-file experiments/no_weight_baseline_v0/local-smoke-2026-05-15/anti_pseudo_depth_v0/a0_generation_batch.jsonl \
  --output-file experiments/no_weight_baseline_v0/local-smoke-2026-05-15/anti_pseudo_depth_v0/a0_generations_raw.jsonl \
  --backend mock \
  --model smoke
```

For an actual no-weight model run, use the same output contract with either a local runner or a generic HTTP chat-completions endpoint. Reverify provider-specific API behavior before relying on exact options.

Validate and normalize generation outputs before judging them:

```bash
uv run --no-sync python scripts/evals/validate_generation_outputs.py \
  --batch-file experiments/no_weight_baseline_v0/local-smoke-2026-05-15/anti_pseudo_depth_v0/a0_generation_batch.jsonl \
  --generations experiments/no_weight_baseline_v0/local-smoke-2026-05-15/anti_pseudo_depth_v0/a0_generations_raw.jsonl \
  --normalized-output experiments/no_weight_baseline_v0/local-smoke-2026-05-15/anti_pseudo_depth_v0/a0_generations.jsonl
```

The validator checks exact `id` coverage, arm consistency, duplicate rows, and non-empty assistant output.

## Prepare A3 Pairwise Judge Batch

```bash
uv run --no-sync python scripts/evals/prepare_pairwise_judge_batch.py prepare \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --judge-file experiments/anti_pseudo_depth_v0/a3_judge_batch.jsonl \
  --key-file experiments/anti_pseudo_depth_v0/a3_judge_key.jsonl \
  --seed 0
```

The judge batch hides `candidate_a`, `candidate_b`, and `gold`. It exposes only `answer_1` and `answer_2`.

Expected judge output format:

```json
{"id": "apd_0001", "winner": "answer_1"}
```

For plumbing-only smoke tests, write deterministic mock judge outputs:

```bash
uv run --no-sync python scripts/evals/run_judge_batch.py \
  --judge-file experiments/anti_pseudo_depth_v0/a3_judge_batch.jsonl \
  --output-file experiments/anti_pseudo_depth_v0/a3_judge_predictions.jsonl \
  --backend mock \
  --model mock-judge
```

For an actual judge run, use `--backend http-chat-completions` with a compatible endpoint. The assistant response must be a JSON object with `winner` set to `answer_1` or `answer_2`. Put API keys in an environment variable and pass only its name through `--api-key-env`.

## Convert And Score A3 Judge Outputs

```bash
uv run --no-sync python scripts/evals/prepare_pairwise_judge_batch.py convert \
  --key-file experiments/anti_pseudo_depth_v0/a3_judge_key.jsonl \
  --judge-predictions experiments/anti_pseudo_depth_v0/a3_judge_predictions.jsonl \
  --candidate-predictions experiments/anti_pseudo_depth_v0/a3_candidate_predictions.jsonl

uv run --no-sync python scripts/evals/evaluate_pairwise_gold.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --predictions experiments/anti_pseudo_depth_v0/a3_candidate_predictions.jsonl
```

## Judge Generated A0/A2 Answers Against Reference Answers

After running a model on an A0 or A2 generation batch, compare each generated answer against the reference strong answer from the eval row.

Prepare a hidden-label generated-answer judge batch:

```bash
uv run --no-sync python scripts/evals/prepare_generated_answer_judge_batch.py prepare \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --generations experiments/anti_pseudo_depth_v0/a0_generations.jsonl \
  --judge-file experiments/anti_pseudo_depth_v0/a0_vs_reference_judge_batch.jsonl \
  --key-file experiments/anti_pseudo_depth_v0/a0_vs_reference_key.jsonl \
  --seed 0
```

Judge outputs should use:

```json
{"id": "apd_0001", "winner": "answer_1"}
```

Run the same judge runner against the generated-answer judge batch:

```bash
uv run --no-sync python scripts/evals/run_judge_batch.py \
  --judge-file experiments/anti_pseudo_depth_v0/a0_vs_reference_judge_batch.jsonl \
  --output-file experiments/anti_pseudo_depth_v0/a0_vs_reference_judge_predictions.jsonl \
  --backend mock \
  --model mock-judge
```

Convert judge outputs back to `generated` or `reference`:

```bash
uv run --no-sync python scripts/evals/prepare_generated_answer_judge_batch.py convert \
  --key-file experiments/anti_pseudo_depth_v0/a0_vs_reference_key.jsonl \
  --judge-predictions experiments/anti_pseudo_depth_v0/a0_vs_reference_judge_predictions.jsonl \
  --converted-predictions experiments/anti_pseudo_depth_v0/a0_vs_reference_converted.jsonl
```

Score generated-vs-reference wins:

```bash
uv run --no-sync python scripts/evals/prepare_generated_answer_judge_batch.py score \
  --converted-predictions experiments/anti_pseudo_depth_v0/a0_vs_reference_converted.jsonl
```

The main dry-run metrics are:

- `generated_win_rate`
- `reference_win_rate`
- wins by arm

For early no-weight baselines, the goal is not necessarily to beat the reference answer. The goal is to measure whether A2 improves over A0 and whether generated answers avoid pseudo-depth.

## Run Manifest And Report

Each no-weight run should have a manifest and a deterministic report under:

```text
experiments/no_weight_baseline_v0/<run-id>/
```

Before comparing no-weight arms against any adapter or reranker, attach data gate evidence to the manifest. For committed public samples, create a lexical decontamination report:

```bash
uv run --no-sync python scripts/data/check_decontamination.py \
  --train-file data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/brain_insight_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/capability_retention_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/personal_drift_v0/public_synthetic_seed.jsonl \
  --report-file experiments/no_weight_baseline_v0/local-smoke-2026-05-15/data_gates/lexical_decontamination.json
```

If embeddings are available, add a semantic overlap report:

```bash
uv run --no-sync python scripts/data/check_semantic_overlap.py check \
  --embedding-file /tmp/contextual-discernment-segments-with-embeddings.jsonl \
  --report-file experiments/no_weight_baseline_v0/local-smoke-2026-05-15/data_gates/semantic_overlap.json
```

Minimal manifest shape generated by `materialize_no_weight_baseline_run.py`:

```json
{
  "schema_version": "no_weight_baseline_manifest_v0",
  "run_id": "local-smoke-2026-05-15",
  "created_at": "2026-05-15",
  "model": {
    "name": "model-or-provider-name",
    "weight_update": false
  },
  "evals": [
    {
      "name": "anti_pseudo_depth_v0",
      "eval_file": "data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl",
      "expected_outputs": {
        "a3_candidate_predictions": "experiments/no_weight_baseline_v0/local-smoke-2026-05-15/anti_pseudo_depth_v0/a3_candidate_predictions.jsonl",
        "a0_vs_reference_converted": "experiments/no_weight_baseline_v0/local-smoke-2026-05-15/anti_pseudo_depth_v0/a0_vs_reference_converted.jsonl",
        "a2_vs_reference_converted": "experiments/no_weight_baseline_v0/local-smoke-2026-05-15/anti_pseudo_depth_v0/a2_vs_reference_converted.jsonl"
      }
    }
  ],
  "data_gates": [
    {
      "name": "public_synthetic_lexical_decontamination",
      "type": "lexical_decontamination",
      "report_file": "experiments/no_weight_baseline_v0/local-smoke-2026-05-15/data_gates/lexical_decontamination.json",
      "required": true
    },
    {
      "name": "public_synthetic_semantic_overlap",
      "type": "semantic_overlap",
      "report_file": "experiments/no_weight_baseline_v0/local-smoke-2026-05-15/data_gates/semantic_overlap.json",
      "required": false
    }
  ]
}
```

Generate the report:

```bash
uv run --no-sync python scripts/evals/report_no_weight_baseline.py \
  --manifest experiments/no_weight_baseline_v0/local-smoke-2026-05-15/manifest.json \
  --output-file experiments/no_weight_baseline_v0/local-smoke-2026-05-15/report.json
```

The report includes:

- data gate status and match counts when `data_gates` are present in the manifest
- dataset coverage by domain, failure type, and gold position
- A3 pairwise accuracy when candidate predictions are available
- A0/A2 generated-vs-reference win rates when converted judge outputs are available
- missing or extra prediction ids as blocking errors
- required data gate failures as blocking errors

This report is the handoff artifact for deciding whether the no-weight baseline is ready to compare against any adapter or reranker scaffold.

Check promotion readiness with:

```bash
uv run --no-sync python scripts/evals/check_pilot_promotion_readiness.py \
  --report experiments/no_weight_baseline_v0/local-smoke-2026-05-15/report.json \
  --output-file experiments/no_weight_baseline_v0/local-smoke-2026-05-15/pilot_readiness.json \
  --target reranker
```

The readiness checker is deliberately strict. A report with only materialized prompt batches and data gates should return `not_ready` until A3 pairwise predictions and A0/A2 generated-vs-reference comparisons are present for every required eval.

Mock outputs and tiny smoke seeds are also blocked from pilot promotion. They are valid for testing the pipeline, but a promotable run must record a real no-weight model/provider, must not leave the manifest note saying that no model inference has been run, and must use at least 20 items per required eval.

Before model outputs are available, the same report command inventories the eval files listed in the manifest. Once `a3_candidate_predictions.jsonl` or generated-answer converted files exist at the materialized `expected_outputs` paths, the report script discovers and scores them automatically. Explicit `pairwise_predictions` and `generated_comparisons` fields are still supported for non-standard layouts.

## What This Baseline Proves

This dry run can prove:

- schema is valid
- judge labels are hidden
- answer order can be randomized
- judge outputs can be converted back to candidate labels
- pseudo-depth selection rate can be measured locally
- generated A0/A2 answers can be compared against reference strong answers

It does not yet prove:

- model improvement
- adapter value
- retention preservation
- personal drift safety beyond the smoke seed
- generalization beyond the seed set

## First Success Criterion

The first useful success criterion is operational:

> A fresh model run can produce A3 judge predictions for all seed items, convert them to candidate labels, and score them without manual repair.

After that works, expand the seed set to 100 items and add A0/A2 generated-answer judging.

The same commands work for `brain_insight_v0`, `counterframe_anti_sycophancy_v0`, `capability_retention_v0`, and `personal_drift_v0` by replacing the `--eval-file` path.

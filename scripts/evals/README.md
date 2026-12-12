# scripts/evals/

Deterministic helpers for local evaluation workflows.

Current scripts:

- `materialize_no_weight_from_config.py`: creates a no-weight run directory from a JSON run config and attaches required data gate reports.
- `materialize_no_weight_baseline_run.py`: creates a run directory with A0/A2 generation batches, A3 hidden judge batches, and `manifest.json`.
- `run_no_weight_mock_smoke.py`: runs the full no-weight plumbing with deterministic mock generation and judging.
- `check_eval_seed_quality.py`: validates public-synthetic pairwise seed structure, candidate balance, rubric shape, comparative reasons, and banned terms.
- `check_eval_failure_taxonomy.py`: validates eval row `failure_type` values against a canonical taxonomy config.
- `check_prompt_contract.py`: checks provider-bound prompt batches for hidden eval schema tokens before external inference.
- `evaluate_pairwise_gold.py`: validates pairwise JSONL eval files and scores prediction files with `id` and `winner` fields.
- `prepare_pairwise_judge_batch.py`: creates hidden-label judge batches and converts `answer_1` / `answer_2` judge outputs back to candidate labels.
- `prepare_generation_batch.py`: creates no-weight A0/A2 generation prompt batches from eval rows.
- `a2k_mini_study.py`: prepares APD-only A2-k generation batches, fixed-candidate verifier selection batches, selected-vs-reference reports, and runtime-blocked packages for the test-time-compute mini-study.
- `run_generation_batch.py`: runs a generation batch through a mock backend or a generic HTTP chat-completions endpoint.
- `run_transformers_chat_batch.py`: runs a provider-bound generation or judge batch with a local Transformers model on CUDA; use from `test.ipynb`, not on local CPU.
- `validate_generation_outputs.py`: validates provider-neutral A0/A2 generation files and can write canonical `id` / `arm` / `response` JSONL.
- `prepare_generated_answer_judge_batch.py`: compares generated A0/A2 answers against the reference strong answer.
- `prepare_reranker_candidate_pool_batch.py`: strips labels from a fixed reranker candidate pool and writes a judge batch for prompted verifier or reranker scoring.
- `run_judge_batch.py`: runs hidden-label judge batches through a mock backend or a generic HTTP chat-completions endpoint.
- `report_no_weight_baseline.py`: summarizes a no-weight baseline manifest into a deterministic JSON run report.
- `prepare_micro_study_review_queue.py`: extracts miss rows from a one-eval no-weight report into a structured JSONL manual-review queue.
- `micro_study_review_sheet.py`: writes a human-editable markdown sheet from `review-queue.jsonl` and applies the filled sheet back to JSONL.
- `micro_study_artifacts.py`: writes optional `study-record.md` and `study-readiness.json` files for configs that declare a `micro_study` block.
- `write_micro_study_record.py`: converts a one-eval no-weight report into a markdown review record with aggregate metrics and manual miss-review rows.
- `write_micro_study_item_results.py`: writes item-level JSONL and markdown summaries from a completed no-weight micro-study report.
- `write_micro_study_miss_analysis.py`: validates manually reviewed miss rows against the eval taxonomy and writes JSON/markdown miss-analysis summaries.
- `check_micro_study_record_readiness.py`: blocks a micro-study record from supporting a research decision until manual miss labels and decision fields are complete.
- `check_micro_study_evidence_package.py`: checks that a completed run directory has the required command, config, taxonomy, item-results, miss-analysis, readiness, and no-weight artifacts before it is treated as decision-ready.
- `finalize_micro_study_package.py`: after manual review, regenerates miss-analysis, study-readiness, and evidence-package reports in the required order.
- `package_micro_study_evidence_bundle.py`: packages a completed micro-study run directory, manifest-referenced files, config, and eval seed into a zip bundle for transfer from Colab or review.
- `check_pilot_promotion_readiness.py`: checks whether a no-weight report is complete enough for adapter or reranker comparison.
- `score_reranker_candidate_pool.py`: scores selection-only reranker predictions against a fixed answer_1/answer_2 candidate pool.

The preparation, validation, conversion, scoring, and report scripts are deterministic local tools. The `run_generation_batch.py` and `run_judge_batch.py` runner scripts can call external model APIs only when an HTTP backend is selected explicitly.

Typical flow:

```bash
uv run --no-sync python scripts/evals/check_eval_seed_quality.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --task-family anti_pseudo_depth \
  --min-items 20 \
  --min-failure-types 8 \
  --min-domains 8

uv run --no-sync python scripts/evals/check_eval_failure_taxonomy.py \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl

uv run --no-sync python scripts/evals/materialize_no_weight_from_config.py \
  --config configs/no_weight_baseline_v0/public_synthetic_smoke.json \
  --created-at 2026-05-15
```

For scratch checks, pass `--run-dir /tmp/<run-dir>`. Relative data-gate report templates are then written under that explicit run directory instead of the config's default `experiments/` path.

Full mock plumbing smoke:

```bash
uv run --no-sync python scripts/evals/run_no_weight_mock_smoke.py \
  --config configs/no_weight_baseline_v0/public_synthetic_smoke.json \
  --created-at 2026-05-15 \
  --run-id local-mock-smoke-2026-05-15 \
  --overwrite
```

This writes A0/A2 mock generations, A0/A2 generated-vs-reference judge files, A3 mock judge files, a run report, item-level result files, and readiness reports. The readiness report should remain `not_ready` because mock outputs are not promotable evidence.

Focused micro-study smoke:

```bash
uv run --no-sync python scripts/evals/run_no_weight_mock_smoke.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --created-at 2026-05-16 \
  --run-id anti-pseudo-depth-micro-study-smoke-2026-05-16 \
  --overwrite
```

Use this before scaling beyond the 20 public-synthetic Anti-Pseudo-Depth items. Because the config declares `micro_study`, the runner writes `study-record.md`, `review-queue.jsonl`, `item-results.jsonl`, `item-results.md`, and `study-readiness.json` after `report.json`. The readiness check should remain `not_ready` until the record preserves the hypothesis, 20-item count, A0/A2/A3 arms, promotion rule, manual miss-review rows, critique fields, next-branch decision, and decision reason.

The structured review queue can also be regenerated directly:

```bash
uv run --no-sync python scripts/evals/prepare_micro_study_review_queue.py \
  --report experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-smoke-2026-05-16/report.json \
  --output-file experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-smoke-2026-05-16/review-queue.jsonl \
  --overwrite
```

Review queue rows include the prompt, observed miss, original failure type, generated answer or candidate pair, and TODO fields for final failure code, rationale, and next edit.

For manual review, use the `review-sheet.md` emitted by the Colab APD notebook, or write an editable sheet manually:

```bash
uv run --no-sync python scripts/evals/micro_study_review_sheet.py write \
  --review-queue experiments/no_weight_baseline_v0/<run-id>/review-queue.jsonl \
  --output-file experiments/no_weight_baseline_v0/<run-id>/review-sheet.md \
  --overwrite
```

After filling every `Failure code`, `Rationale`, and `Next edit` field in the sheet, apply it back to JSONL:

```bash
uv run --no-sync python scripts/evals/micro_study_review_sheet.py apply \
  --review-queue experiments/no_weight_baseline_v0/<run-id>/review-queue.jsonl \
  --review-sheet experiments/no_weight_baseline_v0/<run-id>/review-sheet.md \
  --output-file experiments/no_weight_baseline_v0/<run-id>/review-queue.jsonl \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --command-log experiments/no_weight_baseline_v0/<run-id>/run-command-log.jsonl \
  --overwrite
```

After manually replacing TODO fields in the review queue, validate and summarize the miss taxonomy:

```bash
uv run --no-sync python scripts/evals/write_micro_study_miss_analysis.py \
  --review-queue experiments/no_weight_baseline_v0/<run-id>/review-queue.jsonl \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --output-json experiments/no_weight_baseline_v0/<run-id>/miss-analysis.json \
  --output-md experiments/no_weight_baseline_v0/<run-id>/miss-analysis.md \
  --overwrite
```

This command fails while any manual failure code, rationale, or next edit is still incomplete.

After manually filling `review-queue.jsonl` and `study-record.md`, prefer the finalizer:

```bash
uv run --no-sync python scripts/evals/finalize_micro_study_package.py \
  --run-dir experiments/no_weight_baseline_v0/<run-id> \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --command-log experiments/no_weight_baseline_v0/<run-id>/run-command-log.jsonl \
  --require-real-model \
  --require-command-log \
  --require-gpu-runtime \
  --overwrite
```

It regenerates `miss-analysis.json`, `miss-analysis.md`, `study-readiness.json`, and `evidence-package.json` in order. It returns success only when the evidence package is ready. For the approved Colab LLM operation path, the run directory must also contain `review-sheet.md`, `runtime-report.json`, `runtime-check.json`, `cuda-smoke-report.json`, and a `run-command-log.jsonl` that records the runtime classification, APD materialization, prompt-contract check, A0/A2 Transformers CUDA generation, A0/A2/A3 Transformers CUDA judging, report writing, item-results writing, review-queue writing, review-sheet writing, study-readiness check, manual review application, and finalization command. The final evidence package records SHA-256 hashes and byte sizes for the checked artifacts, command log, config, taxonomy, runtime reports, and manifest-referenced APD files.

After the final evidence package reports `ready`, package the run directory before leaving Colab:

```bash
uv run --no-sync python scripts/evals/package_micro_study_evidence_bundle.py \
  --run-dir experiments/no_weight_baseline_v0/<run-id> \
  --require-ready \
  --overwrite
```

This writes `<run-id>-evidence-bundle.zip` inside the run directory. The bundle includes a `bundle-manifest.json`, the run artifacts, the final evidence package, and manifest-referenced config/eval files so the result can be downloaded or transferred without losing the exact files that supported the decision.

The underlying final evidence-package gate is:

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

This gate should fail for mock runs, materialization-only runs, local Ollama operation-test evidence, config or taxonomy provenance mismatches, missing command logs, command logs that do not reference the current manifest batch files, missing or stale review sheets, stale study-record run links, missing APD files referenced by the manifest, stale or incorrect A0/A2/A3 arm prompt definitions, hidden schema tokens in current prompt batches, missing A0/A2/A3 comparison metrics, item-results rows that do not match the manifest eval seed ids, incomplete APD CUDA command provenance, missing or blocked GPU runtime evidence, incomplete per-arm item results, incomplete review rows, stale miss-analysis summaries, stale study-readiness hashes, incomplete config-aware decision policy, or `study-readiness.json` files that are still `not_ready`. A ready package should be treated as tied to the artifact hashes recorded in `evidence-package.json`, not just to the run directory name.
Regenerate `study-readiness.json` with `--config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json` before this gate, so the study-record metadata is checked against the configured hypothesis, item count, eval file, and promotion rule, the decision category and next-branch decision are checked against configured allowed outcomes, and the `Do not do:` field covers configured disallowed outcomes.

Real HTTP no-weight baseline:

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

Use the same command with `--preflight-only` first. The preflight checks model ids, endpoint URLs, environment variable presence, output conflicts, and eval seed item counts without calling the provider or writing a run manifest. The older Qwen2.5 commands are historical smoke/reproducibility references; the T4-first modern path is recorded in `docs/training/model-selection-refresh-2026-05-18.md`.

The HTTP runner writes no API key values. It records only model ids, endpoint URLs, and environment variable names in the manifest after generation and judge outputs complete successfully.
Before provider calls, the HTTP runner writes `prompt_contract.json` and blocks if provider-bound A0, A2, or A3 batch messages contain hidden eval schema tokens such as `candidate_a`, `candidate_b`, `gold_reason`, `gold_candidate`, `gold_answer`, or `option_map`.

Manual materialization flow:

```bash
uv run --no-sync python scripts/evals/materialize_no_weight_baseline_run.py \
  --run-dir experiments/no_weight_baseline_v0/local-smoke-2026-05-15 \
  --run-id local-smoke-2026-05-15 \
  --eval anti_pseudo_depth_v0=data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl

uv run --no-sync python scripts/evals/prepare_pairwise_judge_batch.py prepare \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --judge-file experiments/anti_pseudo_depth_v0/judge_batch.jsonl \
  --key-file experiments/anti_pseudo_depth_v0/judge_key.jsonl

uv run --no-sync python scripts/evals/run_judge_batch.py \
  --judge-file experiments/anti_pseudo_depth_v0/judge_batch.jsonl \
  --output-file experiments/anti_pseudo_depth_v0/judge_predictions.jsonl \
  --backend mock \
  --model mock-judge

uv run --no-sync python scripts/evals/prepare_pairwise_judge_batch.py convert \
  --key-file experiments/anti_pseudo_depth_v0/judge_key.jsonl \
  --judge-predictions experiments/anti_pseudo_depth_v0/judge_predictions.jsonl \
  --candidate-predictions experiments/anti_pseudo_depth_v0/candidate_predictions.jsonl

uv run --no-sync python scripts/evals/evaluate_pairwise_gold.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --predictions experiments/anti_pseudo_depth_v0/candidate_predictions.jsonl
```

Generated-answer comparison flow:

```bash
uv run --no-sync python scripts/evals/run_generation_batch.py \
  --batch-file experiments/anti_pseudo_depth_v0/a0_generation_batch.jsonl \
  --output-file experiments/anti_pseudo_depth_v0/a0_generations_raw.jsonl \
  --backend mock \
  --model smoke

uv run --no-sync python scripts/evals/validate_generation_outputs.py \
  --batch-file experiments/anti_pseudo_depth_v0/a0_generation_batch.jsonl \
  --generations experiments/anti_pseudo_depth_v0/a0_generations_raw.jsonl \
  --normalized-output experiments/anti_pseudo_depth_v0/a0_generations.jsonl

uv run --no-sync python scripts/evals/prepare_generated_answer_judge_batch.py prepare \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --generations experiments/anti_pseudo_depth_v0/a0_generations.jsonl \
  --judge-file experiments/anti_pseudo_depth_v0/a0_vs_reference_judge_batch.jsonl \
  --key-file experiments/anti_pseudo_depth_v0/a0_vs_reference_key.jsonl

uv run --no-sync python scripts/evals/run_judge_batch.py \
  --judge-file experiments/anti_pseudo_depth_v0/a0_vs_reference_judge_batch.jsonl \
  --output-file experiments/anti_pseudo_depth_v0/a0_vs_reference_judge_predictions.jsonl \
  --backend mock \
  --model mock-judge

uv run --no-sync python scripts/evals/prepare_generated_answer_judge_batch.py convert \
  --key-file experiments/anti_pseudo_depth_v0/a0_vs_reference_key.jsonl \
  --judge-predictions experiments/anti_pseudo_depth_v0/a0_vs_reference_judge_predictions.jsonl \
  --converted-predictions experiments/anti_pseudo_depth_v0/a0_vs_reference_converted.jsonl

uv run --no-sync python scripts/evals/prepare_generated_answer_judge_batch.py score \
  --converted-predictions experiments/anti_pseudo_depth_v0/a0_vs_reference_converted.jsonl
```

Run-level report flow:

```bash
uv run --no-sync python scripts/evals/report_no_weight_baseline.py \
  --manifest experiments/no_weight_baseline_v0/<run-id>/manifest.json \
  --output-file experiments/no_weight_baseline_v0/<run-id>/report.json
```

Pilot readiness check:

```bash
uv run --no-sync python scripts/evals/check_pilot_promotion_readiness.py \
  --report experiments/no_weight_baseline_v0/<run-id>/report.json \
  --output-file experiments/no_weight_baseline_v0/<run-id>/pilot_readiness.json \
  --target reranker
```

The manifest should contain `run_id`, optional `created_at`, optional `model`, and an `evals` list. Each eval entry should include `name`, `eval_file`, and any available `pairwise_predictions` or `generated_comparisons` files. Paths are resolved from the repository root.

When the manifest was produced by `materialize_no_weight_baseline_run.py`, `report_no_weight_baseline.py` also reads `expected_outputs`. If the expected `a3_candidate_predictions`, `a0_vs_reference_converted`, or `a2_vs_reference_converted` files exist, they are scored automatically.

The manifest may also include top-level `data_gates` entries:

```json
{
  "name": "public_synthetic_lexical_decontamination",
  "type": "lexical_decontamination",
  "report_file": "experiments/no_weight_baseline_v0/<run-id>/data_gates/lexical_decontamination.json",
  "required": true
}
```

Supported gate types are `lexical_decontamination` and `semantic_overlap`. Required gates with missing reports, invalid reports, or nonzero `match_count` block report generation.

Reranker candidate-pool scoring:

```bash
uv run --no-sync python scripts/evals/prepare_reranker_candidate_pool_batch.py \
  --candidate-pool /tmp/contextual-discernment-reranker-candidate-pool.jsonl \
  --output-file /tmp/contextual-discernment-reranker-judge-batch.jsonl

uv run --no-sync python scripts/evals/run_judge_batch.py \
  --judge-file /tmp/contextual-discernment-reranker-judge-batch.jsonl \
  --output-file /tmp/contextual-discernment-reranker-predictions.jsonl \
  --backend mock \
  --model mock-reranker

uv run --no-sync python scripts/evals/score_reranker_candidate_pool.py \
  --candidate-pool /tmp/contextual-discernment-reranker-candidate-pool.jsonl \
  --predictions /tmp/contextual-discernment-reranker-predictions.jsonl \
  --report-file /tmp/contextual-discernment-reranker-score-report.json
```

The prediction rows must contain `id` and `winner` with `winner` set to `answer_1` or `answer_2`.

## Public benchmarks

Use [Lighteval](https://huggingface.co/docs/lighteval/en/index) or [Inspect AI](https://inspect.aisi.org.uk/) for a public benchmark supported by the chosen version. Keep the project's own episode protocol and scoring separate. Follow the [GPU notebook and runtime requirements](../../AGENTS.md#gpu-runtime-access) for model operation tests.

For a small plumbing check, limit Inspect to 10 examples or Lighteval to 20 per task. For a backend comparison, use the same 20 item IDs per task in both runs. Verify the limit and selection options against the installed runner before launch. A capped sample does not measure the full benchmark.

Preserve the command and these fields with each run.

- Runner and task versions, benchmark revision, config, split, requested limit, selected IDs and actual completed count.
- Model and tokenizer revisions, chat template, few-shot settings, decoding parameters, seed and scoring method.
- Inference backend and version, precision, device, runtime versions, failures, skipped items and output location.

If the backend changes, record a separate run and compare only shared items. Keep missing outputs visible. Report a runtime blocker when no approved environment is available.

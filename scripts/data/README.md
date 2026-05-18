# scripts/data/

Deterministic helpers for dataset schema and privacy checks.

Current scripts:

- `audit_preference_labels.py`: audits preference labels for source provenance, model-label metadata, privacy boundaries, duplicate ids, and shortcut risks before reranker or preference-training work.
- `check_preference_dataset_readiness.py`: checks whether a preference dataset audit and decontamination report meet reranker pilot size, quota, and shortcut-risk gates.
- `check_decontamination.py`: compares train JSONL text against held-out eval JSONL text and fails on exact copies, substrings, or high token overlap.
- `check_preference_workplan_coverage.py`: checks that authored preference rows reference valid workplan items and match their assigned task family, domain, failure type, privacy level, and label source.
- `check_semantic_overlap.py`: prepares train/eval text segments for embedding and checks embedding cosine similarity reports.
- `build_reranker_candidate_pool.py`: builds fixed answer_1/answer_2 candidate pools from pairwise eval rows for selection-only reranker review.
- `materialize_reranker_candidate_pool_from_config.py`: builds a reranker candidate pool from a JSON config.
- `materialize_preference_workplan.py`: materializes public-synthetic preference row authoring work items from a quota config.
- `validate_training_jsonl.py`: validates contextual-discernment SFT and preference JSONL rows before they are used for adapter, preference, reranker, or judge-calibration work.

Validate the committed public samples:

```bash
uv run --no-sync python scripts/data/validate_training_jsonl.py \
  --format sft \
  data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl

uv run --no-sync python scripts/data/validate_training_jsonl.py \
  --format preference \
  data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl
```

By default, rows with `private_seeded` or `private_holdout` privacy levels are rejected. Use `--allow-private` only for local gitignored files under `data/private/`.

Audit preference label provenance and shortcut risks:

```bash
uv run --no-sync python scripts/data/audit_preference_labels.py \
  data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --report-file /tmp/contextual-discernment-preference-label-audit.json
```

Rows with model-based label sources such as `public_synthetic_model` must also include `label_model`, for example `gpt-5.5`. That model label is provenance metadata, not proof that the row is correct.

Use `--min-rows 300` for a reranker pilot readiness check. The committed public sample is only a schema and audit example.

After audit and decontamination, check reranker preference-dataset readiness:

```bash
uv run --no-sync python scripts/data/check_preference_dataset_readiness.py \
  --audit-report /tmp/contextual-discernment-preference-label-audit.json \
  --decontamination-report /tmp/contextual-discernment-preference-decontamination.json \
  --output-file /tmp/contextual-discernment-preference-readiness.json
```

The default pilot gate requires at least 300 rows, at least 60 `anti_pseudo_depth` rows, at least 60 `counterframe_anti_sycophancy` rows, at least 60 `retention_mode_routing` rows, and zero lexical decontamination matches.

Materialize the public-synthetic 300-row preference authoring workplan:

```bash
uv run --no-sync python scripts/data/materialize_preference_workplan.py \
  --config configs/preference_dataset_v0/public_synthetic_reranker_pilot_workplan.json \
  --output-file /tmp/contextual-discernment-preference-workplan.jsonl \
  --report-file /tmp/contextual-discernment-preference-workplan-report.json
```

The workplan is not training data. It is a queue for authoring candidate preference rows that must later pass validation, label audit, decontamination, and readiness checks.

After authoring a batch, check workplan provenance:

```bash
uv run --no-sync python scripts/data/check_preference_workplan_coverage.py \
  --workplan-file /tmp/contextual-discernment-preference-workplan.jsonl \
  --preference-file /tmp/contextual-discernment-authored-preferences.jsonl \
  --output-file /tmp/contextual-discernment-preference-workplan-coverage.json
```

Use `--require-complete-workplan` only for the full 300-row dataset. Partial batches should pass with a coverage warning.

Check that training samples do not leak held-out eval prompts or answers:

```bash
uv run --no-sync python scripts/data/check_decontamination.py \
  --train-file data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/brain_insight_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/capability_retention_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/personal_drift_v0/public_synthetic_seed.jsonl
```

This is a lexical decontamination check. It does not replace semantic embedding review for larger datasets.

Prepare a semantic overlap review batch:

```bash
uv run --no-sync python scripts/data/check_semantic_overlap.py prepare \
  --train-file data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/brain_insight_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/capability_retention_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/personal_drift_v0/public_synthetic_seed.jsonl \
  --output-file /tmp/contextual-discernment-segments.jsonl
```

After generating embeddings for those segment rows with a current embedding model, add an `embedding` numeric array to each row and run:

```bash
uv run --no-sync python scripts/data/check_semantic_overlap.py check \
  --embedding-file /tmp/contextual-discernment-segments-with-embeddings.jsonl \
  --report-file /tmp/contextual-discernment-semantic-overlap-report.json
```

Do not commit private semantic reports unless they contain no private text or metadata.

Build a selection-only reranker candidate pool from public eval seeds:

```bash
uv run --no-sync python scripts/data/materialize_reranker_candidate_pool_from_config.py \
  --config configs/reranker_candidate_pool_v0/public_synthetic_eval_pool.json \
  --output-file /tmp/contextual-discernment-reranker-candidate-pool.jsonl \
  --audit-file /tmp/contextual-discernment-reranker-candidate-pool-audit.json
```

Eval-derived candidate pools are for selection-only scoring and review. They are not reranker training data.

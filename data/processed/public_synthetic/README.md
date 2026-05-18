# public_synthetic/

Public synthetic sample rows for contextual discernment dataset design.

These files are schema examples, not training data:

- `contextual_discernment_sft_sample.jsonl`
- `contextual_discernment_preference_sample.jsonl`

This file is the first workplan-linked public preference seed batch:

- `contextual_discernment_preference_seed_batch_0001.jsonl`

Rows use Hugging Face TRL-compatible conversational formats:

- SFT: `prompt` plus `completion`
- Preference: `prompt` plus `chosen` and `rejected`

Metadata columns are included for curation and can be removed by training scripts.
If a preference row is drafted or reviewed by a model, use a model-based `label_source` and include `label_model`, for example `gpt-5.5`. Keep that as provenance metadata; it does not replace manual review.

Validate these files with:

```bash
uv run --no-sync python scripts/data/validate_training_jsonl.py \
  --format sft \
  data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl

uv run --no-sync python scripts/data/validate_training_jsonl.py \
  --format preference \
  data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl

uv run --no-sync python scripts/data/validate_training_jsonl.py \
  --format preference \
  data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl
```

Check for leakage against eval seeds with:

```bash
uv run --no-sync python scripts/data/check_decontamination.py \
  --train-file data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/brain_insight_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/capability_retention_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/personal_drift_v0/public_synthetic_seed.jsonl
```

Audit preference label sources and shortcut risks with:

```bash
uv run --no-sync python scripts/data/audit_preference_labels.py \
  data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --report-file /tmp/contextual-discernment-preference-label-audit.json
```

For the workplan-linked seed batch, first materialize the workplan, then check coverage:

```bash
uv run --no-sync python scripts/data/materialize_preference_workplan.py \
  --config configs/preference_dataset_v0/public_synthetic_reranker_pilot_workplan.json \
  --output-file /tmp/contextual-discernment-preference-workplan.jsonl \
  --report-file /tmp/contextual-discernment-preference-workplan-report.json

uv run --no-sync python scripts/data/check_preference_workplan_coverage.py \
  --workplan-file /tmp/contextual-discernment-preference-workplan.jsonl \
  --preference-file data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl \
  --output-file /tmp/contextual-discernment-preference-workplan-coverage.json
```

The five-row preference sample should not pass reranker pilot readiness. Check the boundary with:

```bash
uv run --no-sync python scripts/data/check_preference_dataset_readiness.py \
  --audit-report /tmp/contextual-discernment-preference-label-audit.json \
  --decontamination-report /tmp/contextual-discernment-preference-decontamination.json \
  --output-file /tmp/contextual-discernment-preference-readiness.json
```

For larger sample sets, also prepare semantic-overlap review rows:

```bash
uv run --no-sync python scripts/data/check_semantic_overlap.py prepare \
  --train-file data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/brain_insight_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/capability_retention_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/personal_drift_v0/public_synthetic_seed.jsonl \
  --output-file /tmp/contextual-discernment-segments.jsonl
```

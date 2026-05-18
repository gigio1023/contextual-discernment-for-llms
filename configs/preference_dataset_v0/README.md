# preference_dataset_v0/

Run configuration scaffolds for public-synthetic preference dataset construction.

These configs do not generate model outputs and do not update model weights. They define safe work items for building audited preference rows.

Current configs:

- `public_synthetic_reranker_pilot_workplan.json`: 300-row public-synthetic workplan for the first reranker pilot preference set.

Materialize a workplan:

```bash
uv run --no-sync python scripts/data/materialize_preference_workplan.py \
  --config configs/preference_dataset_v0/public_synthetic_reranker_pilot_workplan.json \
  --output-file /tmp/contextual-discernment-preference-workplan.jsonl \
  --report-file /tmp/contextual-discernment-preference-workplan-report.json
```

The workplan is not training data. It is a queue of public-synthetic row-authoring assignments that must later produce TRL-compatible `prompt`, `chosen`, and `rejected` rows.

Authored rows should preserve their source `work_item_id`, `domain`, and `failure_type`. Check coverage with:

```bash
uv run --no-sync python scripts/data/check_preference_workplan_coverage.py \
  --workplan-file /tmp/contextual-discernment-preference-workplan.jsonl \
  --preference-file /tmp/contextual-discernment-authored-preferences.jsonl \
  --output-file /tmp/contextual-discernment-preference-workplan-coverage.json
```

Do not add private source text, private paths, API keys, model outputs containing private data, checkpoints, adapters, or weights to these configs.

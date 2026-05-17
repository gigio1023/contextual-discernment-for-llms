# eval_taxonomies/

Canonical eval taxonomy configs.

Use these configs to keep eval seed `failure_type` values stable as datasets grow. They are not training labels by themselves; they define the diagnostic buckets used for reports, miss review, and eval expansion.

Current configs:

- `anti_pseudo_depth_v0.json`: allowed `failure_type` values for `data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl`.

Validate an eval file against a taxonomy:

```bash
uv run --no-sync python scripts/evals/check_eval_failure_taxonomy.py \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
```

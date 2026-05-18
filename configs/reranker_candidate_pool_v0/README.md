# reranker_candidate_pool_v0/

Configuration files for fixed selection-only reranker candidate pools.

These configs do not create training data and do not update model weights. They define held-out eval-derived candidate pools for offline scoring and prompted verifier or reranker comparisons.

Current configs:

- `public_synthetic_eval_pool.json`: public-synthetic candidate-pool scaffold from the five current eval seed files.

Materialize the pool:

```bash
uv run --no-sync python scripts/data/materialize_reranker_candidate_pool_from_config.py \
  --config configs/reranker_candidate_pool_v0/public_synthetic_eval_pool.json \
  --output-file /tmp/contextual-discernment-reranker-candidate-pool.jsonl \
  --audit-file /tmp/contextual-discernment-reranker-candidate-pool-audit.json
```

The output is for evaluation and review only. Do not train on eval-derived candidate-pool rows.

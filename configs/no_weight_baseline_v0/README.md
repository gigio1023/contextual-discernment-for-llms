# no_weight_baseline_v0/

Run configuration scaffolds for no-weight contextual-discernment baselines.

These configs do not update model weights. They record:

- eval seed files
- required eval seed quality gates
- required eval failure taxonomy gates
- required data gates
- generation and judge backend contracts
- model selection criteria
- real-inference provider and model candidate references
- output layout

Current configs:

- `public_synthetic_smoke.json`: public-synthetic A0/A2/A3 smoke run scaffold.
- `anti_pseudo_depth_micro_study.json`: focused 20-item Anti-Pseudo-Depth micro-study run scaffold.

Related model-selection docs:

- `docs/training/no-weight-pilot-model-selection-v0.md`
- `docs/training/no-weight-real-inference-candidates-v0.md`
- `docs/training/adapter-reranker-pilot-readiness-v0.md`

Materialize a run from the config:

```bash
uv run --no-sync python scripts/evals/materialize_no_weight_from_config.py \
  --config configs/no_weight_baseline_v0/public_synthetic_smoke.json \
  --created-at 2026-05-15
```

This writes prompt batches, hidden judge batches, a manifest, and required gate reports. It does not call model APIs or update weights.

The Anti-Pseudo-Depth micro-study config declares `eval_quality_gates` and `eval_taxonomy_gates`. The materializer, mock runner, and HTTP preflight must block if the 20-item seed fails the public-synthetic pairwise quality check or the canonical `failure_type` taxonomy check.

For the first research micro-study, use the narrower config:

```bash
uv run --no-sync python scripts/evals/run_no_weight_mock_smoke.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --created-at 2026-05-16 \
  --run-id anti-pseudo-depth-micro-study-smoke-2026-05-16 \
  --overwrite
```

Because this config declares a `micro_study` block, the mock and HTTP runners also write `study-record.md`, `review-queue.jsonl`, and `study-readiness.json`. The generated study record and review queue are review scaffolds. They still need manual miss labels before the readiness check can pass and support a research decision.

Use configs as run specs, not as secrets. Do not add API keys, private paths, private holdout text, model outputs containing private data, checkpoints, adapters, or weights.

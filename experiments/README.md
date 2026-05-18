# experiments/

Use this directory for experiment notes and lightweight run manifests.

Do not commit checkpoints, adapters, model weights, optimizer states, or raw logs with private data.

For no-weight baseline runs, use `no_weight_baseline_v0/<run-id>/` and write a deterministic `report.json` with:

```bash
uv run --no-sync python scripts/evals/materialize_no_weight_baseline_run.py \
  --run-dir experiments/no_weight_baseline_v0/<run-id> \
  --run-id <run-id> \
  --eval anti_pseudo_depth_v0=data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl

uv run --no-sync python scripts/evals/report_no_weight_baseline.py \
  --manifest experiments/no_weight_baseline_v0/<run-id>/manifest.json \
  --output-file experiments/no_weight_baseline_v0/<run-id>/report.json
```

Each experiment should include:

- date
- purpose
- model
- data source
- gate status
- command or config path
- result summary
- regression notes

# No-Weight Baseline v0 Experiments

Use this directory for local no-weight baseline runs.

Start from the public-synthetic run config:

```text
configs/no_weight_baseline_v0/public_synthetic_smoke.json
```

Start a run with:

```bash
uv run --no-sync python scripts/evals/materialize_no_weight_baseline_run.py \
  --run-dir experiments/no_weight_baseline_v0/<run-id> \
  --run-id <run-id> \
  --eval anti_pseudo_depth_v0=data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
```

Recommended layout for each run:

```text
experiments/no_weight_baseline_v0/<run-id>/
  manifest.json
  report.json
  data_gates/
    lexical_decontamination.json
    semantic_overlap.json
  anti_pseudo_depth_v0/
    a0_generation_batch.jsonl
    a0_generations_raw.jsonl
    a0_generations.jsonl
    a0_vs_reference_judge_batch.jsonl
    a0_vs_reference_key.jsonl
    a0_vs_reference_judge_predictions.jsonl
    a0_vs_reference_converted.jsonl
    a2_generation_batch.jsonl
    a2_generations_raw.jsonl
    a2_generations.jsonl
    a2_vs_reference_judge_batch.jsonl
    a2_vs_reference_key.jsonl
    a2_vs_reference_judge_predictions.jsonl
    a2_vs_reference_converted.jsonl
    a3_judge_batch.jsonl
    a3_judge_key.jsonl
    a3_judge_predictions.jsonl
    a3_candidate_predictions.jsonl
```

Do not commit private model outputs, private holdout rows, API responses containing private data, checkpoints, adapters, or model weights.

The intended committed artifacts are lightweight run manifests, small public-synthetic smoke outputs, and hand-written result summaries when they contain no private data.

Attach data gate reports to `manifest.json` before using a run as evidence for an adapter or reranker comparison:

```json
{
  "data_gates": [
    {
      "name": "public_synthetic_lexical_decontamination",
      "type": "lexical_decontamination",
      "report_file": "experiments/no_weight_baseline_v0/<run-id>/data_gates/lexical_decontamination.json",
      "required": true
    }
  ]
}
```

`report_no_weight_baseline.py` fails required gates when the report is missing, invalid, or contains matches.

Validate raw generation files before using them:

```bash
uv run --no-sync python scripts/evals/run_generation_batch.py \
  --batch-file experiments/no_weight_baseline_v0/<run-id>/anti_pseudo_depth_v0/a0_generation_batch.jsonl \
  --output-file experiments/no_weight_baseline_v0/<run-id>/anti_pseudo_depth_v0/a0_generations_raw.jsonl \
  --backend mock \
  --model smoke

uv run --no-sync python scripts/evals/validate_generation_outputs.py \
  --batch-file experiments/no_weight_baseline_v0/<run-id>/anti_pseudo_depth_v0/a0_generation_batch.jsonl \
  --generations experiments/no_weight_baseline_v0/<run-id>/anti_pseudo_depth_v0/a0_generations_raw.jsonl \
  --normalized-output experiments/no_weight_baseline_v0/<run-id>/anti_pseudo_depth_v0/a0_generations.jsonl
```

Run hidden-label judge batches through the mock judge before wiring a real judge endpoint:

```bash
uv run --no-sync python scripts/evals/run_judge_batch.py \
  --judge-file experiments/no_weight_baseline_v0/<run-id>/anti_pseudo_depth_v0/a3_judge_batch.jsonl \
  --output-file experiments/no_weight_baseline_v0/<run-id>/anti_pseudo_depth_v0/a3_judge_predictions.jsonl \
  --backend mock \
  --model mock-judge
```

# scripts/

Deterministic repo helpers for dataset checks, candidate-pool scaffolds, eval workflows, and future training support.

| Path | Purpose |
|------|---------|
| `data/` | Dataset schema, privacy, decontamination, semantic-overlap, and candidate-pool helpers |
| `evals/` | Eval materialization, generation, judge, scoring, and report helpers |
| `training/` | Colab runtime and post-training readiness helpers |

Run Python helpers through `uv`, for example:

```bash
uv run --no-sync python scripts/data/validate_training_jsonl.py --help
```

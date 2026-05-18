# docs/evals/

Design docs for evaluation gates. The project target is long-horizon agentic contextual judgment, including hard-to-quantify judgment tasks, so eval design should combine numeric metrics with rubrics, pairwise preferences, manual miss taxonomy, qualitative critique, and explicit limits on what each score can claim.

Start here:

- `agentic-contextual-judgment-benchmark-v0.md`
- `benchmark-landscape-and-custom-evals.md`
- `validation-protocol-v0.md`
- `../research/no-weight-micro-study-v0.md`
- `anti-pseudo-depth-bench-v0.md`
- `brain-insight-eval-v0.md`
- `counterframe-anti-sycophancy-bench-v0.md`
- `capability-retention-gate-v0.md`
- `no-weight-baseline-v0.md`

Create or maintain these before training:

- `agentic-contextual-judgment-benchmark-v0.md`
- `anti-pseudo-depth-bench-v0.md`
- `brain-insight-eval-v0.md`
- `counterframe-anti-sycophancy-bench-v0.md`
- `capability-retention-gate-v0.md`

The project is not ready for weight-updating training until these eval docs and the personal drift gate have passing runners.

The personal drift gate lives at `docs/data/personal-drift-gate-and-data-pipeline-v0.md`.

Canonical eval `failure_type` taxonomies live under `configs/eval_taxonomies/`. Validate seed rows before scaling an eval:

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
```

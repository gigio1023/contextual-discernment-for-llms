# configs/

Configuration files for evaluation and training.

Current config groups:

- `eval_taxonomies/`: canonical eval `failure_type` and manual review code taxonomies.
- `no_weight_baseline_v0/`: no-weight public-synthetic smoke run specs.
- `preference_dataset_v0/`: public-synthetic preference dataset workplan specs.
- `reranker_candidate_pool_v0/`: held-out eval-derived selection-only candidate-pool specs.

The first real-inference candidate shortlist is documented in:

- `docs/training/no-weight-real-inference-candidates-v0.md`

Before adding a config that updates model weights, make sure the relevant gate documents exist:

- `Brain Insight Eval v0`
- `Capability Retention Gate v0`
- `Personal Drift Gate + Data Pipeline v0`

Configs should not contain secrets, local absolute paths with personal names unless unavoidable, or raw private data references outside gitignored directories.

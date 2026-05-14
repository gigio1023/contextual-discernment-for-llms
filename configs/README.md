# configs/

Configuration files for evaluation and training.

Before adding a config that updates model weights, make sure the relevant gate documents exist:

- `Brain Insight Eval v0`
- `Capability Retention Gate v0`
- `Personal Drift Gate + Data Pipeline v0`

Configs should not contain secrets, local absolute paths with personal names unless unavoidable, or raw private data references outside gitignored directories.

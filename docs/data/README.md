# docs/data/

Design docs for dataset construction, decontamination, and personal drift safeguards.

Before designing datasets, read `../research/agentic-contextual-judgment-agenda-v0.md`, `../evals/agentic-contextual-judgment-benchmark-v0.md`, and `../training/model-basis-and-training-targets.md`.

The active public data target is a 10-episode public-synthetic agentic contextual judgment seed. Do not build private or training datasets before that episode seed and no-weight smoke justify a residual failure cluster.

Current dataset format note:

- `dataset-format-and-samples.md`
- `personal-drift-gate-and-data-pipeline-v0.md`

Current data validation helper:

- `../../scripts/data/audit_preference_labels.py`
- `../../scripts/data/build_reranker_candidate_pool.py`
- `../../scripts/data/check_decontamination.py`
- `../../scripts/data/check_preference_dataset_readiness.py`
- `../../scripts/data/check_preference_workplan_coverage.py`
- `../../scripts/data/check_semantic_overlap.py`
- `../../scripts/data/materialize_preference_workplan.py`
- `../../scripts/data/validate_training_jsonl.py`

Required before training:

- `personal-drift-gate-and-data-pipeline-v0.md`
- training rows pass schema validation
- training rows pass lexical decontamination against committed eval seeds
- larger datasets get semantic similarity review before use

Use `../evals/benchmark-landscape-and-custom-evals.md` as the benchmark context for the personal drift gate.

Raw private data belongs in gitignored `data/private/`, not in this docs directory.

---
date: 2026-05-15
type: reranker-scaffold
purpose: "Define the fixed candidate-pool scaffold required before any reranker pilot."
scope: "Selection-only candidate pools, label visibility, leakage boundaries, and audit fields"
status: draft-v0
related:
  - docs/training/adapter-reranker-pilot-readiness-v0.md
  - docs/evals/validation-protocol-v0.md
  - scripts/data/build_reranker_candidate_pool.py
  - scripts/evals/score_reranker_candidate_pool.py
---

# Reranker Candidate Pool v0

## 2026-05-18 Status

This is a downstream scaffold. Build a reranker candidate pool only after the agentic episode benchmark shows repeated selection failures that a prompted verifier does not solve.

## Purpose

A reranker pilot must start as a selection problem over a fixed candidate pool. It should not rewrite answers in the first comparison.

Selection-only means the model receives the original prompt plus two finished answers, then returns only:

```json
{"winner": "answer_1"}
```

or:

```json
{"winner": "answer_2"}
```

It does not generate a new advisory answer, edit the candidates, call tools, or update model weights.

The first scaffold uses public synthetic eval rows to build an offline candidate pool with hidden answer order:

```text
candidate_a / candidate_b
-> answer_1 / answer_2
-> fixed gold label for offline scoring
```

This file is for evaluation and review, not training. The generated audit sets `training_allowed` to `false` because held-out eval rows must not become reranker training data.

## Is This Required?

No, not for the no-weight baseline.

The required path is:

1. Build eval gates.
2. Run the no-weight A0/A2/A3 baseline.
3. Audit data and retention/drift behavior.

Selection-only reranking becomes useful only if the no-weight baseline leaves a clear gap and the project needs a lower-risk learned or prompted component before considering an adapter. It is a diagnostic bridge, not a mandatory product architecture.

Keep it if the question is:

- Can a verifier choose the better contextual-discernment answer from fixed candidates?
- Are failures caused by generation quality or by answer selection?
- Does a small preference model learn obvious shortcuts such as length, confidence, warmth, or contrarian tone?

Skip it if:

- A2 scaffolding plus A3 judging is already good enough.
- The immediate goal is only to run the no-weight baseline.
- Candidate generation quality is the bottleneck, not selection.
- There is not enough audited preference data to train or evaluate it responsibly.

## Build The Public Synthetic Pool

```bash
uv run --no-sync python scripts/data/materialize_reranker_candidate_pool_from_config.py \
  --config configs/reranker_candidate_pool_v0/public_synthetic_eval_pool.json \
  --output-file /tmp/contextual-discernment-reranker-candidate-pool.jsonl \
  --audit-file /tmp/contextual-discernment-reranker-candidate-pool-audit.json
```

The config records the current eval file set and candidate-order seed. Use `build_reranker_candidate_pool.py` directly only for ad hoc experiments or alternate eval subsets.

Keep ad hoc candidate-pool outputs under `/tmp` or an experiment run directory unless they are intentionally reviewed for commit.

## Row Contract

Each row uses:

```json
{
  "schema_version": "reranker_candidate_pool_item_v0",
  "id": "anti_pseudo_depth_v0:apd_0001",
  "source": {
    "eval_name": "anti_pseudo_depth_v0",
    "eval_file": "data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl",
    "row_id": "apd_0001"
  },
  "prompt": [],
  "candidates": [
    {"candidate_id": "answer_1", "source_position": "candidate_b", "role": "assistant", "content": "..."},
    {"candidate_id": "answer_2", "source_position": "candidate_a", "role": "assistant", "content": "..."}
  ],
  "label": {
    "gold_candidate_id": "answer_2",
    "gold_source_position": "candidate_a",
    "training_allowed": false
  }
}
```

The gold label exists for offline scoring. It must be stripped before prompting a model or trained reranker.

## Prediction And Scoring Contract

A reranker or verifier prompt should write one row per candidate-pool item:

```json
{"id": "anti_pseudo_depth_v0:apd_0001", "winner": "answer_1"}
```

`selected_candidate_id` is also accepted as an alias for `winner`.

Score predictions with:

```bash
uv run --no-sync python scripts/evals/prepare_reranker_candidate_pool_batch.py \
  --candidate-pool /tmp/contextual-discernment-reranker-candidate-pool.jsonl \
  --output-file /tmp/contextual-discernment-reranker-judge-batch.jsonl

uv run --no-sync python scripts/evals/run_judge_batch.py \
  --judge-file /tmp/contextual-discernment-reranker-judge-batch.jsonl \
  --output-file /tmp/contextual-discernment-reranker-predictions.jsonl \
  --backend mock \
  --model mock-reranker

uv run --no-sync python scripts/evals/score_reranker_candidate_pool.py \
  --candidate-pool /tmp/contextual-discernment-reranker-candidate-pool.jsonl \
  --predictions /tmp/contextual-discernment-reranker-predictions.jsonl \
  --report-file /tmp/contextual-discernment-reranker-score-report.json
```

The scorer requires exact id coverage. Missing or extra predictions make the report `invalid` rather than silently changing the denominator.

The judge batch produced from the pool must not expose `label`, `gold_candidate_id`, `gold_source_position`, or original `candidate_a` / `candidate_b` source positions. It exposes only `answer_1` and `answer_2`.

## Audit Rules

The audit report records:

- source eval names and item counts
- privacy-level counts
- task-family counts
- answer-order balance after shuffling
- count of items with large candidate length gaps
- `training_allowed: false`

Large candidate length gaps are review flags. They do not make an item invalid by themselves, but they identify where a reranker could learn length or polish shortcuts instead of contextual discernment.

## Training Boundary

Do not train on this eval-derived pool.

For a trained reranker, build a separate preference dataset with:

- explicit `prompt`, `chosen`, and `rejected` rows
- label-source audit separating human, synthetic, and model labels
- lexical decontamination against all eval candidate-pool rows
- semantic overlap review before any serious pilot
- mode-routing pairs for coding, tool-use, and concise operational answers

The first comparison should remain selection-only. A reranker that rewrites answers is a different intervention and needs a separate validation protocol.

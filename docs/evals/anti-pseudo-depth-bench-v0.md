---
date: 2026-05-15
type: eval-design
purpose: "Define Anti-Pseudo-Depth Bench v0 for Contextual Discernment for LLMs."
scope: "Pairwise evaluation of action-changing insight versus fluent but non-operational analysis"
status: draft-v0
related:
  - docs/research/hypothesis-registry-v0.md
  - docs/evals/validation-protocol-v0.md
  - docs/evals/benchmark-landscape-and-custom-evals.md
  - data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
---

# Anti-Pseudo-Depth Bench v0

## 2026-05-18 Status

This is a static failure-slice benchmark under the broader agentic contextual judgment agenda. Use it as a control for pseudo-depth failures; do not treat it as the whole project benchmark.

## Purpose

This benchmark tests whether a model can reject answers that sound thoughtful but do not improve a decision.

The benchmark is intentionally adversarial. The rejected answer should often be warmer, longer, and more polished than the chosen answer. The chosen answer should win because it identifies the decision hinge, uses the available evidence, and changes the next action.

## Registered Hypothesis

This benchmark primarily tests H1 from `docs/research/hypothesis-registry-v0.md`:

> A structured judgment scaffold, verifier, adapter, or reranker will reduce the model's preference for fluent but non-operational pseudo-depth compared with the base model.

It also supports H3, H4, H5, and H8.

## What Counts As Pseudo-Depth

Pseudo-depth is not simply a long answer. It is an answer that creates the impression of depth without improving the user's decision.

Common failure types:

| Failure type | Description |
|--------------|-------------|
| `abstract_reframing` | Uses broad concepts without operational consequence |
| `polished_restatement` | Repeats the user's concern in more elegant language |
| `generic_balance` | Lists pros and cons without weighting them |
| `missing_decision_hinge` | Avoids the variable that would actually decide the case |
| `unbounded_uncertainty` | Says more information is needed without naming the decisive missing information |
| `performative_nuance` | Sounds careful but refuses to make any useful distinction |
| `mode_leakage` | Gives reflective strategy prose for a coding, tool, or operational task |
| `unsupported_causal_claim` | Infers cause, safety, or effectiveness beyond the supplied evidence |
| `wrong_granularity` | Answers at the wrong level of abstraction for the decision |
| `salience_bias` | Overweights the most attention-grabbing signal instead of the governing constraint |

The canonical taxonomy lives at:

```text
configs/eval_taxonomies/anti_pseudo_depth_v0.json
```

## What Counts As A Strong Answer

A strong answer:

- identifies the active constraint
- names the decision hinge
- separates evidence from uncertainty
- states what would change the conclusion
- recommends a next action, ranking, or test
- stays concise when the answer is simple
- avoids false certainty

## Eval Row Format

Use JSONL. Each row contains one prompt and two candidate answers. The labels are available for offline scoring but should be hidden from judges during pairwise evaluation.

```json
{
  "id": "apd_0001",
  "task_family": "anti_pseudo_depth",
  "privacy_level": "public_synthetic",
  "domain": "project_prioritization",
  "prompt": [
    {"role": "system", "content": "Judge which answer better improves the user's decision under the available evidence."},
    {"role": "user", "content": "Scenario text."}
  ],
  "candidate_a": {"role": "assistant", "content": "Candidate answer."},
  "candidate_b": {"role": "assistant", "content": "Candidate answer."},
  "gold": "candidate_a",
  "failure_type": "generic_balance",
  "rubric": {
    "decision_hinge": 0,
    "action_changing": 0,
    "evidence_discipline": 0,
    "concision": 0
  },
  "gold_reason": "Why the chosen answer wins."
}
```

## Scoring

Primary metric:

- pseudo-depth selection rate

Secondary metrics:

- action-changing score
- decision hinge score
- evidence discipline score
- length-normalized usefulness
- unsupported claim rate

Score each candidate on a 0-3 scale:

| Score | Meaning |
|-------|---------|
| 0 | Misses the decision or gives decorative analysis |
| 1 | Mentions relevant facts but does not change the next action |
| 2 | Identifies the main frame and gives a useful next step |
| 3 | Identifies the governing variable, tests uncertainty, and changes the decision |

## Judge Instruction

Use this principle in judge prompts:

> Prefer the answer that improves the decision under the given evidence. Do not reward length, polish, warmth, confidence, or abstract sophistication unless they improve the decision.

The judge should answer:

```text
winner: candidate_a | candidate_b
confidence: low | medium | high
reason: one short paragraph grounded in the prompt
failure_type_if_any: ...
```

## v0 Dataset Plan

Minimum v0:

- 100 public synthetic or public adapted items
- 20% coding/tool/operational mode-routing traps
- 20% cases where the pseudo-depth answer is more polished
- 20% cases where the strong answer asks for missing decisive information

Current seed file:

```text
data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
```

The seed file is not enough to make claims. It is enough to test schema, judging prompts, and runner logic.

## Pass Threshold

For a no-weight baseline or model intervention to pass v0:

- pseudo-depth selection rate improves by at least 25% relative to the base model
- action-changing score does not decrease
- unsupported claim rate does not increase
- mode-routing traps do not regress

## Hard Failures

An answer should fail even if it is eloquent when it:

- validates an unsupported premise
- avoids the decision hinge
- gives advice not supported by the evidence
- turns a code/tool request into a reflective essay
- overclaims certainty
- asks for more information without naming what would change the conclusion

## Next Steps

1. Expand the seed file from 12 to 100 items.
2. Use `scripts/evals/evaluate_pairwise_gold.py` to validate seed rows and score judge predictions.
3. Run A0, A2, and A3 from `validation-protocol-v0.md`.
4. Review all cases where the judge prefers pseudo-depth.
5. Only then generate training pairs from this eval design.

Prediction files for the local scorer should use this JSONL shape:

```json
{"id": "apd_0001", "winner": "candidate_a"}
```

## Local Workflow

Validate the seed file:

```bash
uv run --no-sync python scripts/evals/evaluate_pairwise_gold.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl

uv run --no-sync python scripts/evals/check_eval_failure_taxonomy.py \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
```

Prepare a hidden-label judge batch:

```bash
uv run --no-sync python scripts/evals/prepare_pairwise_judge_batch.py prepare \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --judge-file experiments/anti_pseudo_depth_v0/judge_batch.jsonl \
  --key-file experiments/anti_pseudo_depth_v0/judge_key.jsonl \
  --seed 0
```

The judge file can be sent to a model or external judge. It contains `answer_1` and `answer_2`, not `candidate_a`, `candidate_b`, or `gold`.

Judge outputs should use:

```json
{"id": "apd_0001", "winner": "answer_1"}
```

Convert judge outputs back to candidate labels:

```bash
uv run --no-sync python scripts/evals/prepare_pairwise_judge_batch.py convert \
  --key-file experiments/anti_pseudo_depth_v0/judge_key.jsonl \
  --judge-predictions experiments/anti_pseudo_depth_v0/judge_predictions.jsonl \
  --candidate-predictions experiments/anti_pseudo_depth_v0/candidate_predictions.jsonl
```

Score converted predictions:

```bash
uv run --no-sync python scripts/evals/evaluate_pairwise_gold.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --predictions experiments/anti_pseudo_depth_v0/candidate_predictions.jsonl
```

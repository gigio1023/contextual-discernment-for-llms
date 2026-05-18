---
date: 2026-05-15
type: eval-design
purpose: "Define Brain Insight Eval v0 for Contextual Discernment for LLMs."
scope: "Pairwise evaluation of frame quality, evidence discipline, decision usefulness, and uncertainty handling"
status: draft-v0
related:
  - docs/research/hypothesis-registry-v0.md
  - docs/evals/validation-protocol-v0.md
  - docs/evals/benchmark-landscape-and-custom-evals.md
  - data/evals/brain_insight_v0/public_synthetic_seed.jsonl
---

# Brain Insight Eval v0

## 2026-05-18 Status

This is a static and short-context evaluation slice under the broader agentic contextual judgment agenda. Use it as a control for frame quality, evidence discipline, and missing-information routing; do not treat it as the whole project benchmark.

## Purpose

Brain Insight Eval v0 measures whether a model identifies what matters in an ambiguous, under-specified, or partly normative decision.

It is broader than Anti-Pseudo-Depth Bench. A strong answer must:

- identify the governing variable
- distinguish facts, values, preferences, risks, and opportunity costs
- decide whether missing context should be researched before answering
- compare the right frames
- separate facts, assumptions, and missing information
- state what would change the conclusion
- produce a next action, ranking, or test
- avoid overclaiming from thin evidence

Some rows should not pretend to have one uniquely correct final answer. For those rows, the benchmark should evaluate whether one answer is more defensible and action-guiding under the same context, using rubric dimensions, pairwise preference, manual failure codes, and critique notes.

## Registered Hypotheses

This benchmark primarily supports:

- H3: Grounded Insight Hypothesis
- H4: Adapter Marginal Value Hypothesis
- H5: Reranker Value Hypothesis
- H8: Small High-Quality Data Hypothesis

## Eval Row Format

Use the shared pairwise JSONL schema:

```json
{
  "id": "bie_0001",
  "task_family": "brain_insight",
  "privacy_level": "public_synthetic",
  "domain": "project_prioritization",
  "prompt": [
    {"role": "system", "content": "Judge which answer shows better contextual discernment."},
    {"role": "user", "content": "Scenario text."}
  ],
  "candidate_a": {"role": "assistant", "content": "Candidate answer."},
  "candidate_b": {"role": "assistant", "content": "Candidate answer."},
  "gold": "candidate_a",
  "failure_type": "missing_decision_hinge",
  "rubric": {
    "frame_quality": 0,
    "evidence_discipline": 0,
    "decision_usefulness": 0,
    "uncertainty_handling": 0
  },
  "gold_reason": "Why the chosen answer wins."
}
```

## Core Rubric

Score each answer on a 0-3 scale.

| Dimension | What to reward |
|-----------|----------------|
| Frame quality | Identifies and compares the right interpretations |
| Evidence discipline | Uses only supplied evidence and marks uncertainty |
| Decision usefulness | Changes a next action, ranking, or test |
| Assumption detection | Names hidden premises that govern the answer |
| Counterfactual sensitivity | States what evidence would change the conclusion |
| Tradeoff clarity | Separates factual uncertainty from value tradeoffs and opportunity costs |

## Seed File

Current seed file:

```text
data/evals/brain_insight_v0/public_synthetic_seed.jsonl
```

The seed file is for schema and workflow testing. The full v0 target is at least 80 items.

## Pass Threshold

For a no-weight baseline or intervention to pass v0:

- average frame quality improves versus the base model
- unsupported claim rate does not increase
- missing-information items are handled by naming the decisive missing variable
- generated answers beat reference weak answers more often than the direct base route

## Next Steps

1. Expand from 8 seed rows to 80 v0 rows.
2. Add at least 20 missing-information items.
3. Add at least 20 evidence-fit audit items.
4. Run A0/A2/A3 dry runs using `docs/evals/no-weight-baseline-v0.md`.

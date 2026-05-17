---
date: 2026-05-14
purpose: "Define the project in durable, public-facing terms."
scope: "Contextual Discernment for LLMs"
---

# Project Brief

**Contextual Discernment for LLMs** studies how to evaluate and improve LLMs for a broad capability:

> context-sensitive value judgment: noticing what matters in high-context, under-specified, and partly normative situations; researching missing facts when useful; separating factual uncertainty from value tradeoffs; and reasoning toward a defensible, action-guiding judgment without collapsing into pseudo-depth, sycophancy, or loss of existing coding/tool capabilities.

This is not limited to career, organizational politics, or long-term decisions. Those are examples of a broader class of problems where:

- the objective is incomplete
- the important variables are not obvious
- final outcomes are delayed or unobservable
- multiple frames can be plausible
- user preference can be a biased signal
- verifiable rewards are sparse or unavailable
- the right evaluation may require rubrics, pairwise comparisons, manual taxonomy, and critique rather than a single objective label

The current research question is narrower and more testable:

> Where do strong models fail at context-sensitive value judgment, how can those failures be measured without false precision, and which interventions measurably reduce the failures without damaging existing capabilities?

Use `docs/research/research-goal-prompt-v0.md` as the canonical goal prompt for future sessions and experiment notes.

## Current Research Position

The project should proceed in this order:

1. research goal prompt and falsifiable hypotheses
2. domain, task, failure-mode, and metric taxonomy
3. literature and benchmark anchors
4. data audit
5. eval gates with mixed quantitative and qualitative evidence
6. no-weight baseline and ablations
7. manual miss analysis and critique
8. data pipeline only for identified failure buckets
9. unmerged adapter SFT or preference/reranker only after no-weight evidence justifies it
10. limited process RL only where rewards are reliable

## Non-Goals

- Building a generic personal coach
- Training on private data without drift safeguards
- Full fine-tuning a coding-capable model
- Rewarding final life/career decisions directly
- Replacing a frontier model plus explicit context expansion when that baseline works

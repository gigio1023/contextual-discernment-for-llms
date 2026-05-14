---
date: 2026-05-14
purpose: "Define the project in durable, public-facing terms."
scope: "Contextual Discernment for LLMs"
---

# Project Brief

**Contextual Discernment for LLMs** studies how to train and evaluate LLMs for a broad capability:

> noticing what matters in ambiguous, under-specified contexts and reasoning toward a useful judgment without collapsing into pseudo-depth, sycophancy, or loss of existing coding/tool capabilities.

This is not limited to career, organizational politics, or long-term decisions. Those are examples of a broader class of problems where:

- the objective is incomplete
- the important variables are not obvious
- final outcomes are delayed or unobservable
- multiple frames can be plausible
- user preference can be a biased signal
- verifiable rewards are sparse or unavailable

## Current Research Position

[AI 판단] The project should proceed as:

1. data audit
2. eval gates
3. no-weight baseline
4. data pipeline
5. unmerged adapter SFT
6. preference/reranker
7. limited process RL only where rewards are reliable

## Non-Goals

- Building a generic personal coach
- Training on private data without drift safeguards
- Full fine-tuning a coding-capable model
- Rewarding final life/career decisions directly
- Replacing frontier model + retrieval when that baseline works

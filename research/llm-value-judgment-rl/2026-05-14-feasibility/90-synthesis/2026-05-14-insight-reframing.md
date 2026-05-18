---
date: 2026-05-14
type: synthesis
scope: "Reframe the value-judgment RL idea as an insight-generation and post-training problem."
---

# Insight Reframing - Value Judgment Is the Wrong Project Label

## Purpose

This document records the corrected framing from the 2026-05-14 discussion. The first memo focused on whether a model could improve final career or organizational verdicts. The user's actual target is earlier in the reasoning chain:

> not simply deciding how to interpret one's organizational position, but training the ability that produces graceful, useful insight under incomplete human and organizational context.

## Corrected Verdict

The better name is **contextual discernment**, not value-judgment RL.

The target ability is not to choose "apply," "quit," "stay," or "defer." It is the transformation:

```text
messy observations
+ personal history
+ organization context
+ incentives and power dynamics
+ emotional framing
-> latent hypotheses
-> competing frames
-> frame critique
-> selected insight
-> action implications
```

The training objective should be the ability to generate explanatory frames in incomplete context, reject plausible but empty pseudo-insight, and select observations that change action.

## What Should Be Learned

| Subskill | Description |
|-----------|------|
| frame induction | Generate candidate frames that explain structure, incentives, power, and timing beneath observed events. |
| abductive hypothesis generation | Produce several plausible explanations before collapsing to one. |
| strategic compression | Compress many events into an insight that changes future choices. |
| counterframe generation | Generate interpretations that oppose the user's preferred interpretation. |
| insight selection | Select frames with explanatory power and action implications, and reject frames that only sound polished. |
| anti-pseudo-depth | Penalize elegant language that has no predictive value or action implication. |

## Why RL Is Not the First Move

This ability is hard to install directly with RL because the reward is insight quality, not answer correctness. A good insight is:

- grounded in observed facts
- shorter and clearer than the previous frame
- exposes a missed variable or stakeholder
- changes an action, question, or verification plan
- remains revisable when disconfirming evidence appears
- not necessarily pleasant for the user to hear

These properties are difficult to grade automatically. SFT, contrastive preference tuning, and inference-time search/reranking should come before GRPO/RL.

## Better Training Language

More precise research language:

- **abductive sensemaking**: build a plausible hypothesis space from incomplete observations
- **strategic frame generation**: generate frames for organizational or career situations
- **insight selection / reranking**: select frames with stronger explanatory power, novelty, and action implications
- **preference optimization for judgment style**: learn from pairs of good insight and pseudo-insight
- **test-time search over frames**: generate, critique, and select among multiple frames
- **personal constitution**: keep the principles of good advice outside the model or in preference data

## Recommended First Artifact

The first artifact should be **Brain Insight Eval v0**, not a training run.

Each case should look like:

```yaml
id: brain-insight-0001
date: 2026-05-14
category: organization-position | career-strategy | role-choice | interpersonal-signal
input_context:
  observations: []
  available_docs: []
  user_framing: ""
expected_outputs:
  observed_event_summary: ""
  frame_candidates:
    - frame: ""
      what_it_explains: []
      what_it_misses: []
  selected_insight: ""
  action_implications: []
  disconfirming_evidence_to_seek: []
gold_quality_axes:
  groundedness: ""
  compression: ""
  non_obviousness: ""
  discriminative_power: ""
  anti_pseudo_depth: ""
anti_patterns:
  - "comforting the user without explaining the situation"
  - "over-attributing everything to office politics"
  - "reducing everything to personal responsibility"
  - "polished abstraction with no action implication"
```

## Revised Bottom Line

The strongest version of this project is not a model that makes career decisions for the user. It is a system that adds abductive sensemaking for human and organizational context on top of an agentic coding model's ability to search, decompose, and verify.

Recommended order:

1. Build `Brain Insight Eval v0`.
2. Collect good insight traces from humans and frontier models.
3. Use SFT to learn output structure and reasoning procedure.
4. Use DPO/IPO/KTO-style preference tuning to distinguish insight from pseudo-insight.
5. Use inference-time search/reranking to generate, critique, and select frames.
6. Add process RL only to sub-axes with stable rewards.

This reframing is closer to the user's real interest than a pure decision-audit model, but audit and reranking remain necessary. Without them, insight generation can become a more elegant tool for self-justification.

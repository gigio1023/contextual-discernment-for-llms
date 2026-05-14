---
date: 2026-05-14
purpose: "Allow a fresh Codex or Claude Code session to continue without rereading the entire brain repo."
scope: "Session transfer and next actions"
---

# Session Handoff

## What This Repo Is

This is a new standalone repo at:

```text
/Users/naem1023/git/contextual-discernment-for-llms
```

It contains the full research imported from the brain repo plus local agent instructions and a Hugging Face post-training skill.

## Current Best Summary

Read:

```text
research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md
```

That memo is the current source of truth.

## What Not To Do Yet

- Do not start RL.
- Do not train an adapter.
- Do not create a reward model from personal decision logs.
- Do not merge adapters into base models.
- Do not put private data, tokens, checkpoints, or generated personal datasets into git.

## Next Work

Create these three design docs before any model update:

1. `Brain Insight Eval v0`
2. `Capability Retention Gate v0`
3. `Personal Drift Gate + Data Pipeline v0`

Recommended file locations:

```text
docs/evals/brain-insight-eval-v0.md
docs/evals/capability-retention-gate-v0.md
docs/data/personal-drift-gate-and-data-pipeline-v0.md
```

## Agent Skill

Use:

```text
.agents/skills/hf-post-training/SKILL.md
```

for Hugging Face, TRL, Transformers, PEFT, DPO, GRPO, vLLM, LoRA/QLoRA, datasets, or eval harness work.

## Public Name

Use:

```text
Contextual Discernment for LLMs
```

Avoid:

- value judgment RL
- career advice model
- personal coach

Those are either historical labels or too narrow.

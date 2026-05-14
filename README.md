# Contextual Discernment for LLMs

Research on post-training and evaluating LLMs for contextual discernment: identifying what matters in ambiguous, under-specified situations, weighing competing frames, resisting pseudo-depth and sycophancy, and preserving coding, tool-use, and instruction-following capabilities.

## Status

This repository starts from research imported on 2026-05-14 from the personal brain repo. The current conclusion is deliberately conservative:

> Do not start with RL. Start with data audit, evaluation gates, no-weight baselines, and safety governance.

The target architecture is:

```text
Frozen agentic coding-capable base
+ retrieval
+ insight scaffold
+ verifier
+ preference reranker or unmerged adapter
+ retention and personal-drift gates
```

## Why This Exists

Many LLMs are strong at tasks with executable or verifiable outcomes, such as coding, math, tool calls, and spec-following. They are weaker when the core skill is to notice what matters, identify hidden assumptions, compare frames, avoid pleasing the user, and converge toward a useful judgment when the objective is incomplete.

This repo studies whether that broader ability can be improved through data curation, post-training, preference learning, reranking, process rewards, and evaluation.

## Research Read Order

1. [Integrated final memo](research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md)
2. [Capability retention final memo](research/llm-value-judgment-rl/2026-05-14-capability-retention/90-synthesis/2026-05-14-final-memo.md)
3. [Training recipe final memo](research/llm-training-recipes/2026-05-14-recipe-compendium/90-synthesis/2026-05-14-final-memo.md)
4. [Claude Opus supplementary review](research/llm-value-judgment-rl/2026-05-14-claude-opus-review/INDEX.md)
5. [Research map](docs/research-map.md)

## Immediate Milestones

1. `Brain Insight Eval v0`
2. `Capability Retention Gate v0`
3. `Personal Drift Gate + Data Pipeline v0`
4. No-weight retrieval/scaffold/reranker baseline
5. Only then: unmerged adapter SFT

## Repository Layout

| Path | Purpose |
|------|---------|
| `research/` | Imported research notes, source maps, PDF inventory, and synthesis memos |
| `docs/` | Project brief, handoff guide, research map, Hugging Face quickstart |
| `.agents/skills/` | Agent skills bundled with this repo |
| `data/` | Dataset workspaces. `data/private/` is ignored and should hold sensitive local data only |
| `configs/` | Training/evaluation config files |
| `experiments/` | Reproducible experiment runs and notes |
| `scripts/` | Deterministic helper scripts |
| `src/contextual_discernment/` | Future package code |

## Hugging Face Setup

Read [Hugging Face quickstart](docs/huggingface-quickstart.md). Short version:

```bash
uv venv --python 3.11
source .venv/bin/activate
uv pip install -e ".[dev]"
hf auth login
```

For Linux GPU training extras:

```bash
uv pip install -e ".[gpu]"
```

Do not commit tokens, private data, checkpoints, model weights, or generated datasets containing personal information.

## Agent Setup

Codex agents should read [AGENTS.md](AGENTS.md). Claude Code should read [CLAUDE.md](CLAUDE.md).

For Hugging Face, TRL, PEFT, DPO, GRPO, LoRA/QLoRA, vLLM, dataset, or evaluation work, use:

- [.agents/skills/hf-post-training/SKILL.md](.agents/skills/hf-post-training/SKILL.md)

## Source of Truth

The latest integrated position is:

- [2026-05-14 integrated final memo](research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md)

If any older note conflicts with it, treat the older note as historical context unless the user explicitly asks to reopen that question.

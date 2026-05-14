# Claude Code Guide

Read `AGENTS.md` first. It is the source of truth for this repo.

## Most Important Context

The project is **Contextual Discernment for LLMs**, not a generic career-advice bot and not an RL-first project.

Current conclusion:

```text
data audit + eval gates + no-weight baseline
before
adapter SFT / preference learning / process RL
```

Before training or writing training scripts, read:

- `research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md`
- `.agents/skills/hf-post-training/SKILL.md`

## Claude-Specific Notes

- Preserve the `[추정]` and `[AI 판단]` tagging convention in Korean research docs.
- Do not treat brain-derived decision records as ground truth. They are biased seed data.
- Avoid merging an insight adapter into a base model.
- Use official current docs before asserting Hugging Face, TRL, Unsloth, vLLM, PyTorch, or CUDA details.
- Do not write secrets, tokens, raw private data, checkpoints, or model weights to git-tracked files.

## Next Best Work

The next useful artifacts are:

1. `Brain Insight Eval v0`
2. `Capability Retention Gate v0`
3. `Personal Drift Gate + Data Pipeline v0`

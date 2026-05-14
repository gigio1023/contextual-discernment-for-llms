# contextual-discernment-for-llms - Agent Operating Guide

## Project

This repo researches contextual discernment for LLMs: training and evaluating models to identify what matters in ambiguous, under-specified contexts, compare competing frames, resist pseudo-depth and sycophancy, and preserve coding/tool-use/instruction-following capabilities.

Primary language for notes can be Korean or English. Public-facing README-level prose should be natural English.

## Read First

Before doing substantive work, read in this order:

1. `README.md`
2. `docs/session-handoff.md`
3. `research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md`
4. Relevant research INDEX files under `research/`

Do not broad-grep the whole repo first. Use INDEX files and `docs/research-map.md`.

## Current Thesis

[AI 판단] The project should not start with RL. It starts with data audit, eval gates, no-weight baselines, and governance.

Target architecture:

```text
Frozen agentic coding-capable base
+ retrieval
+ insight scaffold
+ verifier
+ preference reranker or unmerged adapter
+ retention and personal-drift gates
```

## Required Gates Before Training

Do not write or run training code that updates model weights unless the relevant gate documents exist or the user explicitly asks for a scaffold only.

Required gates:

- `Brain Insight Eval v0`
- `Capability Retention Gate v0`
- `Personal Drift Gate + Data Pipeline v0`

If asked to train before those gates exist, state the risk and create the gate/eval scaffold first.

## Tagging Rules

Use three-level tagging in research conclusions:

- No tag: verified facts from a cited source
- `[추정]`: extrapolation or estimate from available data
- `[AI 판단]`: subjective judgment or recommendation

Date-stamp facts as `2026-05 기준` or a more specific date.

## Hugging Face / Training Work

Use the bundled skill for any Hugging Face, TRL, PEFT, Transformers, datasets, SFT, DPO, GRPO, LoRA/QLoRA, vLLM, or evaluation harness work:

- `.agents/skills/hf-post-training/SKILL.md`

Before relying on library APIs, model support, cloud prices, or version-specific behavior, verify current official docs. Prefer Context7 or official Hugging Face/NVIDIA/PyTorch documentation over memory.

## Data and Privacy

Never commit:

- Hugging Face tokens or API keys
- raw personal data
- private decision traces
- checkpoints, model weights, adapters, optimizer states
- generated datasets containing personal information

Use `data/private/` for local sensitive files. It is gitignored.

## Research Assets

PDFs and public papers under `research/llm-training-recipes/**/00-assets/pdfs/` are intentionally committed as research assets unless the user decides to externalize them later.

## Naming

Use the public project name:

**Contextual Discernment for LLMs**

Avoid over-narrow labels such as career advice, value judgment RL, or personal coach unless discussing historical notes.

## Git

Default branch is `main`.

Prefer small commits by milestone:

1. repo/bootstrap
2. research import
3. eval/data scaffold
4. training scaffold

Do not rewrite history or delete imported research unless the user asks.

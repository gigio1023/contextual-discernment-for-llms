# Contextual Discernment for LLMs

Research on evaluating and improving LLM systems for contextual discernment, with the core target defined as context-dependent judgment under underspecification in long-horizon agentic workflows: finding decision-relevant context, retrieving missing facts when they can change the decision, maintaining state across intermediate findings, separating factual uncertainty from value tradeoffs, resisting pseudo-depth and sycophancy, and preserving coding, tool-use, and instruction-following capabilities.

## Status

This repository starts from research imported on 2026-05-14 from the personal brain repo. The current conclusion is deliberately conservative:

> Do not start with RL. Start with data audit, evaluation gates, no-weight baselines, and safety governance.

The canonical research goal prompt is:

- [Agentic contextual judgment agenda v0](docs/research/agentic-contextual-judgment-agenda-v0.md)
- [Agentic contextual judgment benchmark v0](docs/evals/agentic-contextual-judgment-benchmark-v0.md)
- [Research goal prompt v0](docs/research/research-goal-prompt-v0.md)
- [Persistent goal state v0](docs/research/persistent-goal-state-v0.md)
- [Current research state v0](docs/research/current-research-state-v0.json)

The target architecture is:

```text
Frozen agentic coding-capable base
+ self-reasoned or web/tool-grounded context expansion
+ structured judgment scaffold
+ verifier
+ preference reranker or unmerged adapter
+ retention and personal-drift gates
```

## Why This Exists

Many LLMs are strong at tasks with executable or verifiable outcomes, such as coding, math, tool calls, and spec-following. They can also already handle many judgment-heavy questions to some degree. The gap is that this ability is unstable, under-measured, and often weak exactly where a long task requires context acquisition, state maintenance, fact/value separation, risk tradeoffs, and defensible action rather than a single mathematical or scientific ground truth.

This repo studies where strong models fail on context-dependent judgment in underspecified agentic workflows, how to quantify those failures by domain, task type, failure mode, and episode phase, and which interventions reduce them. Some slices can use numerical metrics; many require mixed evidence: rubrics, pairwise preferences, manual miss taxonomies, qualitative critique, and reviewer-style validity checks. The goal is measurable improvement without false precision and without damaging existing capabilities.

## Research Read Order

1. [Agentic contextual judgment agenda v0](docs/research/agentic-contextual-judgment-agenda-v0.md)
2. [Agentic contextual judgment benchmark v0](docs/evals/agentic-contextual-judgment-benchmark-v0.md)
3. [Research goal prompt v0](docs/research/research-goal-prompt-v0.md)
4. [Persistent goal state v0](docs/research/persistent-goal-state-v0.md)
5. [Current research state v0](docs/research/current-research-state-v0.json)
6. [ML Intern harness adaptation v0](docs/training/ml-intern-harness-adaptation-v0.md)
7. [Research process review v0](docs/research/research-process-review-v0.md)
8. [Hypothesis registry v0](docs/research/hypothesis-registry-v0.md)
9. [Validation protocol v0](docs/evals/validation-protocol-v0.md)
10. [No-Weight Baseline v0](docs/evals/no-weight-baseline-v0.md)
11. [Benchmark landscape and custom eval plan](docs/evals/benchmark-landscape-and-custom-evals.md)
12. [Anti-Pseudo-Depth Bench v0](docs/evals/anti-pseudo-depth-bench-v0.md)
13. [Brain Insight Eval v0](docs/evals/brain-insight-eval-v0.md)
14. [Counterframe / Anti-Sycophancy Bench v0](docs/evals/counterframe-anti-sycophancy-bench-v0.md)
15. [Capability Retention Gate v0](docs/evals/capability-retention-gate-v0.md)
16. [Personal Drift Gate and Data Pipeline v0](docs/data/personal-drift-gate-and-data-pipeline-v0.md)
17. [Integrated final memo](research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md)
18. [Research map](docs/research-map.md)

## Immediate Milestones

1. Complete `Agentic Contextual Judgment Benchmark Design v0`.
2. Author the first 10 public-synthetic long-horizon episode seed.
3. Add the minimal schema/gate and runner/reporting support needed for one no-weight episode smoke.
4. Run A0, A1a, A1b, A2, A2-k, and A3 on the episode seed with real model outputs or record a precise runtime blocker.
5. Use static APD, Brain Insight, Counterframe, Retention, and Personal Drift slices as controls and gates, not as the whole agenda.
6. Only after residual episode failures survive the no-weight/test-time-compute ceiling: consider scaffold distillation, preference reranking, or later reward-modeling work.

## Repository Layout

| Path | Purpose |
|------|---------|
| `research/` | Imported research notes, source maps, PDF inventory, and synthesis memos |
| `docs/` | Project brief, handoff guide, research map, eval strategy, training strategy, and Hugging Face quickstart |
| `.agents/skills/` | Agent skills bundled with this repo |
| `data/` | Dataset workspaces. `data/private/` is ignored and should hold sensitive local data only |
| `configs/` | Training/evaluation config files |
| `experiments/` | Reproducible experiment runs and notes |
| `scripts/` | Deterministic dataset and eval helper scripts |
| `src/contextual_discernment/` | Future package code |

## Hugging Face Setup

Read [Hugging Face quickstart](docs/huggingface-quickstart.md). Short version:

```bash
uv venv --python 3.11
uv sync --extra dev
hf auth login
```

For Linux GPU training extras:

```bash
uv sync --extra dev --extra gpu
```

Do not commit tokens, private data, checkpoints, model weights, or generated datasets containing personal information.

## LLM Operation Testing

LLM operation tests must run through [test.ipynb](test.ipynb) on an actual GPU runtime. Do not use local Ollama runs as operation-test or model evidence for this project.

The notebook is the approved Colab path for CUDA smoke checks and small no-weight model operation tests. Follow [Colab runtime strategy v0](docs/training/colab-runtime-strategy-v0.md) before treating any run as evidence. T4-class runtimes are acceptable for smoke paths and tiny studies; long-context, multi-sample agentic episode evaluation may require provider-backed inference or A100-class hardware.

## Agent Setup

Codex agents should read [AGENTS.md](AGENTS.md). Claude Code should read [CLAUDE.md](CLAUDE.md).

Contributors should follow [CONTRIBUTING.md](CONTRIBUTING.md) for commit scope and repository hygiene.

The broader operating model comes first: [agentic contextual judgment agenda v0](docs/research/agentic-contextual-judgment-agenda-v0.md), [research goal prompt v0](docs/research/research-goal-prompt-v0.md), and [ML Intern research operating model](docs/training/ml-intern-harness-adaptation-v0.md). Use them before HF-specific skills to structure hypotheses, literature checks, data audits, smoke runs, ablations, miss analysis, critique, and paper-ready notes.

For research planning, ablation design, miss analysis, and critique, use:

- [.agents/skills/contextual-discernment-research/SKILL.md](.agents/skills/contextual-discernment-research/SKILL.md)

For Hugging Face, TRL, PEFT, DPO, GRPO, LoRA/QLoRA, vLLM, dataset, or evaluation work, use the project policy skill after the operating model:

- [.agents/skills/hf-post-training/SKILL.md](.agents/skills/hf-post-training/SKILL.md)

Then use the official Hugging Face skills installed under `.agents/skills/` for Hub CLI, datasets, community evals, and TRL/Unsloth training workflows. See [Agent skills](docs/agent-skills.md).

## Source of Truth

The active objective and latest integrated position are:

- [Agentic contextual judgment agenda v0](docs/research/agentic-contextual-judgment-agenda-v0.md)
- [Agentic contextual judgment benchmark v0](docs/evals/agentic-contextual-judgment-benchmark-v0.md)
- [Research goal prompt v0](docs/research/research-goal-prompt-v0.md)
- [2026-05-14 integrated final memo](research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md)

If any older note conflicts with it, treat the older note as historical context unless the user explicitly asks to reopen that question.

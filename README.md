# Contextual Discernment for LLMs

Research on evaluating and improving LLMs for contextual discernment, with the core target defined as context-sensitive value judgment: answering high-context, under-specified, and partly normative questions by finding decision-relevant context, researching missing facts when useful, separating factual uncertainty from value tradeoffs, resisting pseudo-depth and sycophancy, and preserving coding, tool-use, and instruction-following capabilities.

## Status

This repository starts from research imported on 2026-05-14 from the personal brain repo. The current conclusion is deliberately conservative:

> Do not start with RL. Start with data audit, evaluation gates, no-weight baselines, and safety governance.

The canonical research goal prompt is:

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

Many LLMs are strong at tasks with executable or verifiable outcomes, such as coding, math, tool calls, and spec-following. They can also already handle many judgment-heavy questions to some degree. The gap is that this ability is unstable, under-measured, and often weak exactly where the answer depends on context, values, missing facts, risk, opportunity cost, and defensible action rather than a single mathematical or scientific ground truth.

This repo studies where strong models fail on context-sensitive value judgment, how to quantify those failures by domain, task type, and failure mode, and which interventions reduce them. Some slices can use numerical metrics; many require mixed evidence: rubrics, pairwise preferences, manual miss taxonomies, qualitative critique, and reviewer-style validity checks. The goal is measurable improvement without false precision and without damaging existing capabilities.

## Research Read Order

1. [Research goal prompt v0](docs/research/research-goal-prompt-v0.md)
2. [Persistent goal state v0](docs/research/persistent-goal-state-v0.md)
3. [Current research state v0](docs/research/current-research-state-v0.json)
4. [ML Intern harness adaptation v0](docs/training/ml-intern-harness-adaptation-v0.md)
5. [Research process review v0](docs/research/research-process-review-v0.md)
6. [Integrated final memo](research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md)
7. [Capability retention final memo](research/llm-value-judgment-rl/2026-05-14-capability-retention/90-synthesis/2026-05-14-final-memo.md)
8. [Training recipe final memo](research/llm-training-recipes/2026-05-14-recipe-compendium/90-synthesis/2026-05-14-final-memo.md)
9. [Personal data reward risks](research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-personal-data-reward-risks.md)
10. [Data curation and synthetic data pipeline](research/llm-value-judgment-rl/2026-05-14-feasibility/30-analysis/2026-05-14-data-curation-synthetic-pipeline.md)
11. [Research map](docs/research-map.md)
12. [Benchmark landscape and custom eval plan](docs/evals/benchmark-landscape-and-custom-evals.md)
13. [Model basis and training targets](docs/training/model-basis-and-training-targets.md)
14. [No-weight pilot model selection v0](docs/training/no-weight-pilot-model-selection-v0.md)
15. [No-weight real inference candidates v0](docs/training/no-weight-real-inference-candidates-v0.md)
16. [Colab runtime strategy v0](docs/training/colab-runtime-strategy-v0.md)
17. [Adapter and reranker pilot readiness v0](docs/training/adapter-reranker-pilot-readiness-v0.md)
18. [Reranker candidate pool v0](docs/training/reranker-candidate-pool-v0.md)
19. [Hypothesis registry v0](docs/research/hypothesis-registry-v0.md)
20. [ML Intern direction review v0](docs/research/ml-intern-direction-review-v0.md)
21. [Anti-Pseudo-Depth literature anchor v0](docs/research/literature-anchor-anti-pseudo-depth-v0.md)
22. [No-weight micro-study v0](docs/research/no-weight-micro-study-v0.md)
23. [Validation protocol v0](docs/evals/validation-protocol-v0.md)
24. [Anti-Pseudo-Depth Bench v0](docs/evals/anti-pseudo-depth-bench-v0.md)
25. [Brain Insight Eval v0](docs/evals/brain-insight-eval-v0.md)
26. [Counterframe / Anti-Sycophancy Bench v0](docs/evals/counterframe-anti-sycophancy-bench-v0.md)
27. [Capability Retention Gate v0](docs/evals/capability-retention-gate-v0.md)
28. [Personal Drift Gate and Data Pipeline v0](docs/data/personal-drift-gate-and-data-pipeline-v0.md)
29. [No-Weight Baseline v0](docs/evals/no-weight-baseline-v0.md)

## Immediate Milestones

1. Complete the 20-item `Anti-Pseudo-Depth Micro-Study v0`.
2. Fill the manual miss taxonomy and pass the study-readiness gate.
3. Decide whether the next branch is item repair, scaffold repair, selection-only study, retention-gate work, or stopping.
4. Expand `Anti-Pseudo-Depth Bench v0` only if the micro-study justifies it.
5. Keep `Brain Insight Eval v0`, `Counterframe / Anti-Sycophancy Bench v0`, `Capability Retention Gate v0`, and `Personal Drift Gate + Data Pipeline v0` as gates before training.
6. Only after repeated no-weight evidence: consider unmerged adapter SFT or trained reranker pilots.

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

The notebook is the approved Colab path for CUDA smoke checks and the Anti-Pseudo-Depth no-weight micro-study. Follow [Colab runtime strategy v0](docs/training/colab-runtime-strategy-v0.md) before treating any run as evidence.

## Agent Setup

Codex agents should read [AGENTS.md](AGENTS.md). Claude Code should read [CLAUDE.md](CLAUDE.md).

Contributors should follow [CONTRIBUTING.md](CONTRIBUTING.md) for commit scope and repository hygiene.

The broader operating model comes first: [research goal prompt v0](docs/research/research-goal-prompt-v0.md) and [ML Intern research operating model](docs/training/ml-intern-harness-adaptation-v0.md). Use them before HF-specific skills to structure hypotheses, literature checks, data audits, smoke runs, ablations, miss analysis, critique, and paper-ready notes.

For research planning, ablation design, miss analysis, and critique, use:

- [.agents/skills/contextual-discernment-research/SKILL.md](.agents/skills/contextual-discernment-research/SKILL.md)

For Hugging Face, TRL, PEFT, DPO, GRPO, LoRA/QLoRA, vLLM, dataset, or evaluation work, use the project policy skill after the operating model:

- [.agents/skills/hf-post-training/SKILL.md](.agents/skills/hf-post-training/SKILL.md)

Then use the official Hugging Face skills installed under `.agents/skills/` for Hub CLI, datasets, community evals, and TRL/Unsloth training workflows. See [Agent skills](docs/agent-skills.md).

## Source of Truth

The active objective and latest integrated position are:

- [Research goal prompt v0](docs/research/research-goal-prompt-v0.md)
- [2026-05-14 integrated final memo](research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md)

If any older note conflicts with it, treat the older note as historical context unless the user explicitly asks to reopen that question.

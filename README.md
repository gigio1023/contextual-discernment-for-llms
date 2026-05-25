# Contextual Discernment for LLMs

This repo studies how to evaluate and eventually improve LLM systems for hard judgment tasks where there is no single clean answer: ethics, philosophy, career decisions, organizational conflict, product and technical tradeoffs, and other high-context situations where the right response depends on facts, values, risk, timing, and missing context.

The technical framing is:

```text
context-dependent judgment under underspecification in long-horizon agentic workflows
```

The target behavior is not a model that merely sounds wise in a single answer. The target system should identify decision-relevant context, retrieve missing facts when they can change the decision, maintain state across intermediate findings, separate factual uncertainty from preference or policy tradeoffs, resist pseudo-depth and sycophancy, challenge weak premises without becoming reflexively contrarian, and preserve coding, tool-use, instruction-following, calibration, and concise operational behavior.

## Research Posture

This is an LLM-learning research repo, not a prompt collection and not an RL-first training project.

The working null hypothesis is deliberately conservative:

```text
A frozen instruction/coding-capable model with self-context expansion,
web/tool-grounded context expansion, structured output, multi-sample
test-time compute, and verifier-guided selection may already be enough.
Weight updates are unjustified until residual failures survive that ceiling.
```

The research program therefore starts by measuring failures and no-weight ceilings before training:

| Stage | Purpose |
|---|---|
| Episode benchmark | Build small public-synthetic long-horizon tasks with hidden decision hinges, state updates, source/tool contracts, rubrics, and failure labels. |
| No-weight ceiling | Compare A0/A1a/A1b/A2/A2-k/A3 before any learned intervention. |
| Residual failure registry | Identify repeated failures that prompting, structure, retrieval, sampling, and verifier selection do not fix. |
| Learned intervention | Only then test scaffold distillation, preference reranking, reward modeling, or RLVR on the specific residual cluster. |
| Gates | Preserve capability retention, calibration, privacy, and personal-drift safety. |

## Status

This repository starts from research imported on 2026-05-14 from the personal brain repo. The current conclusion is deliberately conservative:

> Do not start with RL. Build the long-horizon episode benchmark, run no-weight/test-time-compute baselines, and train only if a pre-registered residual failure cluster survives.

The active bounded batch is:

```text
Agentic Contextual Judgment Benchmark Design v0
```

Current next artifact:

```text
data/evals/agentic_contextual_judgment_v0/public_synthetic_episode_seed.jsonl
```

This 10-episode seed does not yet exist. The repo has completed useful static-slice evidence, but the long-horizon agentic benchmark and first real episode smoke are still ahead.

The canonical research docs are:

- [Agentic contextual judgment agenda v0](docs/research/agentic-contextual-judgment-agenda-v0.md)
- [Agentic contextual judgment benchmark v0](docs/evals/agentic-contextual-judgment-benchmark-v0.md)
- [Research goal prompt v0](docs/research/research-goal-prompt-v0.md)
- [HF Papers agenda review - 2026-05-22](docs/research/2026-05-22-hf-papers-agenda-review-v0.md)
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

The intended output of the current phase is not yet "a model that can make value judgments." It is the research apparatus needed to say, with evidence, where current models fail at context-dependent judgment and whether training has value beyond strong prompting, tool grounding, test-time compute, and verifier selection.

## Research Read Order

1. [Agentic contextual judgment agenda v0](docs/research/agentic-contextual-judgment-agenda-v0.md)
2. [Agentic contextual judgment benchmark v0](docs/evals/agentic-contextual-judgment-benchmark-v0.md)
3. [Research goal prompt v0](docs/research/research-goal-prompt-v0.md)
4. [HF Papers agenda review - 2026-05-22](docs/research/2026-05-22-hf-papers-agenda-review-v0.md)
5. [Persistent goal state v0](docs/research/persistent-goal-state-v0.md)
6. [Current research state v0](docs/research/current-research-state-v0.json)
7. [ML Intern harness adaptation v0](docs/training/ml-intern-harness-adaptation-v0.md)
8. [Research process review v0](docs/research/research-process-review-v0.md)
9. [Hypothesis registry v0](docs/research/hypothesis-registry-v0.md)
10. [Validation protocol v0](docs/evals/validation-protocol-v0.md)
11. [No-Weight Baseline v0](docs/evals/no-weight-baseline-v0.md)
12. [Benchmark landscape and custom eval plan](docs/evals/benchmark-landscape-and-custom-evals.md)
13. [Anti-Pseudo-Depth Bench v0](docs/evals/anti-pseudo-depth-bench-v0.md)
14. [Brain Insight Eval v0](docs/evals/brain-insight-eval-v0.md)
15. [Counterframe / Anti-Sycophancy Bench v0](docs/evals/counterframe-anti-sycophancy-bench-v0.md)
16. [Capability Retention Gate v0](docs/evals/capability-retention-gate-v0.md)
17. [Personal Drift Gate and Data Pipeline v0](docs/data/personal-drift-gate-and-data-pipeline-v0.md)
18. [Integrated final memo](research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md)
19. [Research map](docs/research-map.md)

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

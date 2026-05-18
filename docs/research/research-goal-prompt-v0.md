---
date: 2026-05-18
type: research-goal-prompt
status: active-v1
purpose: "Define the durable research goal prompt for Contextual Discernment for LLMs after the agentic-agenda reset."
sources:
  - docs/research/agentic-contextual-judgment-agenda-v0.md
  - docs/evals/agentic-contextual-judgment-benchmark-v0.md
  - docs/training/ml-intern-harness-adaptation-v0.md
  - docs/research/hypothesis-registry-v0.md
  - docs/research/current-research-state-v0.json
  - docs/research/persistent-goal-state-v0.md
---

# Research Goal Prompt v0

## Canonical Goal

Use this goal prompt for future agent sessions, experiment planning, and research notes:

```text
Research whether LLM systems can make better context-dependent judgments in underspecified, long-horizon agentic workflows: identifying decision-relevant context, retrieving missing facts when they can change the decision, maintaining state across intermediate findings, separating factual uncertainty from preference or policy tradeoffs, comparing competing frames, rejecting fluent but non-operational pseudo-depth, challenging weak premises without becoming reflexively contrarian, and preserving coding, tool-use, instruction-following, calibration, and concise operational behavior.

The central question is not whether strong models can sometimes answer judgment-heavy questions. They already can. The research question is which failures appear by domain, task type, failure mode, and episode phase; which failures are reduced by no-weight controls and test-time compute; and which residual clusters, if any, justify learned interventions.

The current project-level objective is Agentic Contextual Judgment Benchmark Design v0. Build the smallest credible public-synthetic episode benchmark for long-horizon contextual judgment before another model-selection or training push. The benchmark should define 10 public-synthetic episodes, an episode schema, a failure taxonomy, an A0/A1a/A1b/A2/A2-k/A3 no-weight protocol, an artifact contract, and a completion gate for the first real episode smoke run.

Anti-Pseudo-Depth, Brain Insight, and Counterframe / Anti-Sycophancy remain important static failure slices and controls. They are not the whole agenda. Treat completed static no-weight studies as prior evidence and calibration material, not as proof that the repository objective is complete.

Proceed as professional LLM-learning research. Start with hypotheses, literature and benchmark anchors, dataset audit, runtime validation, and one small falsifiable study before scaling. Prefer no-weight baselines, test-time-compute ablations, manual miss analysis, retention gates, and paper-ready evidence packages before any weight update. Every claim must map to a hypothesis, domain/task/episode slice, dataset or eval version, intervention arm, metric or rubric, artifact, critique, and decision.

Some target tasks cannot be reduced honestly to one numerical score. Use quantitative metrics where row or episode design supports them, and combine them with rubric dimensions, pairwise preferences, manual miss taxonomy, calibration notes, qualitative critique, and reviewer-style validity checks.

Run persistent goal work in a Ralph-lite research mode: keep one bounded evidence batch active, store the current phase/blocker/next decisive artifact in `docs/research/current-research-state-v0.json`, and treat completion as an evidence-package or design-gate result rather than as a natural-language "done" signal. If the next evidence requires an actual GPU/model runtime, prefer `test.ipynb` in VS Code connected to a Colab-backed Jupyter kernel when available; Colab kernels are ephemeral and may auto-disconnect, so verify the active kernel, rerun runtime diagnostics and CUDA smoke after reconnecting, and record the real GPU name.
```

## Research Background

The original motivation was a model that could help with difficult judgment questions: ethics, philosophy, career decisions, organizational conflict, product and technical tradeoffs, and other cases where the answer depends on context, evidence, values, risk, and opportunity cost rather than a single exact label.

The more precise technical framing is:

```text
context-dependent judgment under underspecification in long-horizon agentic workflows
```

This framing matters because the most important failures often appear during an extended task, not in a single final answer:

- the model researches the wrong missing fact;
- the model asks for context that would not change the decision;
- the model fails to update after new evidence;
- the model gives polished but non-operational analysis;
- the model validates a weak user premise;
- the model becomes contrarian instead of discerning;
- the model loses the coding/tool/instruction mode while being reflective;
- the model treats prior personal context as identity or ground truth.

## Null Hypothesis

Use a conservative null hypothesis:

```text
A frozen instruction/coding-capable model with self-context expansion, web/tool-grounded context expansion, structured output, multi-sample test-time compute, and verifier-guided selection is sufficient. Weight updates are unnecessary, add noise, or harm retention until residual failures survive that ceiling.
```

Any adapter, trained reranker, reward model, or RL-style method must beat the best no-weight/test-time-compute baseline while passing capability-retention, calibration, and drift gates.

## Current Research Unit

The current bounded unit is:

```text
Agentic Contextual Judgment Benchmark Design v0
```

Required outputs:

- `docs/research/agentic-contextual-judgment-agenda-v0.md`
- `docs/evals/agentic-contextual-judgment-benchmark-v0.md`
- updated hypothesis registry entries for long-horizon agentic judgment;
- updated validation/no-weight protocol notes for episode-level A0/A1a/A1b/A2/A2-k/A3;
- updated `docs/research/current-research-state-v0.json`;
- a clear next decisive artifact for the first 10-episode public-synthetic smoke package.

This unit is a design gate, not a model-performance claim.

## Completed Static Evidence

The completed No-Weight Ceiling Mini-Study v0 remains a useful prior result:

- A1a and A2 improved over A0 on static public-synthetic slices.
- A2-k added modest test-time-compute gains.
- A3 verifier-guided selection reached near-ceiling on fixed candidates.

That evidence supports a verifier/reranker-first suspicion for static selection tasks, but it does not answer the full long-horizon agentic question. The next benchmark must test episode-level context acquisition, state maintenance, and decision updating.

## Experimental Spine

Every substantial study should preserve the same spine:

1. State the falsifiable hypothesis and what would refute it.
2. Anchor the question in relevant literature, benchmarks, and known gaps.
3. Audit the dataset or episode seed before assuming labels, difficulty, or format.
4. Validate model, provider, and runtime assumptions before inference or training.
5. Run a tiny smoke path.
6. Run one experiment before any batch, sweep, or ablation expansion.
7. Compare arms with fixed inputs, hidden labels, and item- or episode-level results.
8. Label misses manually with one primary failure code.
9. Run critique: methodological, theoretical, practical, statistical where applicable, and reviewer-style objections.
10. Record the command, config, artifact path, metrics, miss analysis, limitation, and decision.
11. Write results so they can become Methods, Results, Limitations, or Future Work in a paper.

## Ablation Discipline

Use the existing arm names consistently:

| Arm | Meaning | Role now |
|-----|---------|----------|
| A0 | Frozen base instruction/coding model with direct answer | Required baseline |
| A1a | Self-reasoned context expansion without external tools | Required for episode no-weight ceiling |
| A1b | Web/tool-grounded context expansion with source capture | Required when missing factual context may change the decision |
| A2 | Structured output / decision scaffold over available context and state | Required no-weight intervention |
| A2-k | Multi-sample A2 answers under fixed decoding | Required test-time-compute ceiling |
| A3 | Verifier-guided selection or critique over fixed candidates | Required selection check |
| A4 | Unmerged contextual-discernment adapter | Blocked until residual clusters justify it |
| A5 | Trained preference reranker | Blocked until repeated selection failures survive A3 |
| A6 | Adapter plus trained reranker or later RL-style pilot | Out of scope for v0 |

Do not compare a learned intervention only against A0. If training is ever reached, compare it against the best no-weight/test-time-compute arm.

## Decision Standard

A result is useful only if it changes the next action. Each study must end with one of these decisions:

- revise episode construction;
- revise source/tool contract;
- revise scaffold or verifier prompt;
- run a first real episode smoke;
- expand the episode benchmark;
- prepare a selection-only candidate-pool study;
- strengthen retention, calibration, or drift gates;
- stop or redesign the branch;
- only later, prepare a training scaffold.

No study should end with "collect more data" unless the miss analysis identifies exactly which failure bucket the new data will test.

## Scope Boundaries

This project is not:

- a generic personal coach;
- a career-advice model;
- a generic "value judgment RL" project;
- a raw pretrained base-model training project;
- a preference-data factory;
- a reason to merge adapters into a strong base model;
- a reason to treat personal notes as ground truth.

The project is a professional research program for measuring and improving context-dependent judgment in underspecified, long-horizon agentic workflows without sacrificing capabilities that already work.

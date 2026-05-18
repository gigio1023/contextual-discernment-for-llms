---
date: 2026-05-18
type: research-process-review
status: active-v1
purpose: "Review the current research process after resetting the agenda toward long-horizon agentic contextual judgment."
sources:
  - docs/research/agentic-contextual-judgment-agenda-v0.md
  - docs/evals/agentic-contextual-judgment-benchmark-v0.md
  - docs/research/research-goal-prompt-v0.md
  - docs/training/ml-intern-harness-adaptation-v0.md
  - docs/research/hypothesis-registry-v0.md
  - docs/research/current-research-state-v0.json
---

# Research Process Review v0

## Verdict

The project still has the right conservative research discipline, but the operating center needed a reset.

The prior APD/no-weight work was a useful static evidence loop. It showed that structured scaffolds, self-context expansion, multi-sample generation, and verifier-guided selection can improve narrow public-synthetic static slices. It did not answer the larger question the project is meant to study:

```text
Can LLM systems make better context-dependent judgments in underspecified, long-horizon agentic workflows?
```

The current operating center is therefore:

```text
Build the first long-horizon agentic episode benchmark and run the no-weight/test-time-compute ceiling before any learned intervention.
```

## Correct Research Hierarchy

Use this hierarchy:

1. Project goal: context-dependent judgment under underspecification in long-horizon agentic workflows.
2. Benchmark target: public-synthetic multi-step episodes with state, tool/source capture, rubrics, and failure labels.
3. Static slices: APD, Brain Insight, Counterframe, Retention, and Personal Drift as controls and probes.
4. No-weight ceiling: A0, A1a, A1b, A2, A2-k, and A3.
5. Residual failure registry: only failures that survive the ceiling become training candidates.
6. Learned interventions: scaffold distillation, preference reranking, or reward modeling only after residual clusters justify them.

Do not invert this hierarchy by starting with a model refresh, training scaffold, or static dataset expansion.

## What Is Already Strong

The repo already has:

- a conservative integrated thesis that blocks RL-first work;
- static public-synthetic eval seeds;
- no-weight baseline runners and reporting patterns;
- prompt-contract and artifact-gate precedent from APD;
- a completed real T4 no-weight ceiling mini-study;
- retention and personal-drift boundaries;
- ML Intern-style evidence discipline;
- Ralph-lite state continuation.

These should now support the episode benchmark rather than pull the project back into APD-only iteration.

## Main Process Risks

### High: Static Slice Completion Can Masquerade As Project Completion

APD completion does not mean the project is complete. It only proves that one static failure slice can be measured and partially improved.

Required correction:

```text
Treat APD as prior evidence. Move the active objective to agentic episodes.
```

### High: Model Selection Can Displace Research Design

The user wants modern models, but model choice is downstream of the research unit. Without an episode benchmark, a newer model only gives a stronger answer to the wrong question.

Required correction:

```text
Define the episode benchmark first; then choose the smallest runtime that can answer it honestly.
```

### High: Training Can Hide The Real Question

Training too early would confound measurement, diagnosis, and adaptation. If A1b or A3 solves an episode, the bottleneck may be source/tool policy or verifier selection rather than model weights.

Required correction:

```text
No A4/A5/A6 until residual episode failures survive A0/A1a/A1b/A2/A2-k/A3.
```

### Medium: False Precision Can Hide Judgment Quality

Many target episodes involve partly normative decisions. A single aggregate score can be useful only when the row design supports it.

Required correction:

```text
Pair metrics with rubric dimensions, pairwise preferences, manual failure codes, and reviewer-risk notes.
```

### Medium: Runtime Constraints Can Distort The Benchmark

T4 is useful for smoke runs, but long-context, multi-sample agentic evaluation may exceed what a T4 can run credibly.

Required correction:

```text
Record T4 as a smoke path when necessary; use provider-backed or A100-class runtime for decision-quality long-context runs when required.
```

## Revised Operating Loop

Use this loop for the next phase:

1. Read `docs/research/agentic-contextual-judgment-agenda-v0.md`.
2. Read `docs/evals/agentic-contextual-judgment-benchmark-v0.md`.
3. Read `docs/research/current-research-state-v0.json`.
4. Register or update the long-horizon episode hypotheses.
5. Author 10 public-synthetic episode specs.
6. Audit schema, hidden labels, source/tool contract, privacy level, and failure labels.
7. Run a tiny no-weight smoke with A0/A1a/A1b/A2/A2-k/A3 when runtime is available.
8. Score item-level and episode-level outputs.
9. Manually label residual misses.
10. Run critique and reviewer-risk checks.
11. Write a study record.
12. Decide exactly one next action and update the state packet.

## Immediate Experiment

The next useful experiment is not another APD-first study.

It is:

```text
Agentic Contextual Judgment Benchmark Design v0
```

Required preflight:

- define 10 public-synthetic episodes;
- validate episode schema;
- define A1b source capture and allowed tool policy;
- define A2/A2-k/A3 episode output contracts;
- define a gate for the first real episode smoke package.

## What Counts As Progress

Progress is not row count, number of scripts, or training readiness. Progress is one of:

- a clearer episode hypothesis;
- a cleaner episode item;
- a stronger source/tool contract;
- a reproduced no-weight baseline on episode data;
- a labeled residual failure cluster;
- a falsified branch;
- a decision that changes the next experiment;
- a paper-ready result paragraph.

## Current Decision Policy

After the first episode smoke:

| Evidence | Decision |
|----------|----------|
| Weak episode construction dominates | Repair episodes before adding models or rows. |
| A1b fixes most failures | Focus on source/tool policy, not training. |
| A2 improves but remains verbose or brittle | Consider scaffold repair first; distillation only after repeated evidence. |
| A2-k produces good answers but A3 misses them | Prepare a verifier/reranker selection study. |
| State drift dominates | Build state-tracking and episode-memory controls before training. |
| Retention or mode-routing failures appear | Pause target optimization and strengthen retention gates. |
| No stable pattern appears | Reassess hypothesis and episode construction. |

## Research Bar

A professional result in this repo should be able to answer:

- What exact hypothesis was tested?
- What would have falsified it?
- What model and arms were compared?
- What episode data was used and how was it audited?
- What metrics and item-level results were produced?
- What failed?
- What critique remains unresolved?
- What is the next experiment, and why?

If a note cannot answer these questions, it should be treated as planning material rather than research evidence.

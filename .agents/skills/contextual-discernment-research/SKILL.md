---
name: contextual-discernment-research
description: >
  Use for this repo's research planning, hypothesis design, eval design,
  ablation planning, miss analysis, critique, and paper-ready writeups.
  This skill integrates the ML Intern research harness with Archora-style
  hypothesis, validation, counterargument, stats, peer-review, and synthesis
  disciplines. Use before Hugging Face execution skills.
---

# Contextual Discernment Research

## Purpose

Use this skill to keep Contextual Discernment for LLMs moving as professional LLM-learning research rather than as ad hoc prompting or premature training.

Start from:

1. `AGENTS.md`
2. `docs/research/agentic-contextual-judgment-agenda-v0.md`
3. `docs/evals/agentic-contextual-judgment-benchmark-v0.md`
4. `docs/research/research-goal-prompt-v0.md`
5. `docs/research/persistent-goal-state-v0.md`
6. `docs/research/current-research-state-v0.json`
7. `docs/training/ml-intern-harness-adaptation-v0.md`
8. `docs/research/research-process-review-v0.md`
9. `docs/research/hypothesis-registry-v0.md`

## Core Goal

Research whether LLM systems can be made better at context-dependent judgment under underspecification in long-horizon agentic workflows: answering high-context, under-specified, and partly normative questions by identifying decision-relevant context, researching missing facts when useful, maintaining state across intermediate findings, separating factual uncertainty from value tradeoffs, comparing competing frames, rejecting fluent but non-operational pseudo-depth, challenging weak premises without blanket contrarianism, and preserving coding/tool/instruction capability.

The first goal is not to prove that models can sometimes do this. Strong models already can. The goal is to quantify where they fail by domain, task type, failure mode, and episode phase, then test which no-weight interventions reduce those failures before considering training.

For tasks that lack a single objective answer, avoid false precision. Use quantitative metrics where defensible, and preserve rubric scores, pairwise preferences, manual miss taxonomy, qualitative critique, and reviewer-risk notes alongside the numbers.

## Persistent Goal State

Use `docs/research/current-research-state-v0.json` as the Ralph-lite continuation packet for long-running work. It records the active bounded batch, phase, blocker, next decisive artifact, strict gate command, and completion gate.

Do not treat persistent mode as permission to expand scope. If the state packet's next decisive artifact is missing, state the blocker and exact artifact path rather than adding more scaffolding. If the artifact exists, run the strict gate named in the state packet before making claims or choosing the next branch.

## Required Research Loop

For any serious branch, produce or update these artifacts:

1. Hypothesis: falsifiable claim, independent variable, dependent variable, controls, threshold, and refutation condition.
2. Literature anchor: adjacent benchmarks, methods, and gaps.
3. Data audit: provenance, privacy level, schema, row count, labels, leakage risk, and examples.
4. Baseline: smallest no-weight run that can test the claim.
5. Ablation: compare arms with fixed inputs and hidden labels.
6. Miss analysis: one primary failure code per miss.
7. Critique: methodological, theoretical, practical, and statistical objections where applicable.
8. Decision: continue, revise, expand, stop, or prepare a later training scaffold.
9. Writeup: record enough detail to become a paper section.

## Current Default Experiment

The default current experiment is:

```text
Agentic Contextual Judgment Benchmark Design v0
10 public-synthetic long-horizon episodes
A0 frozen base model
A1a self-context expansion
A1b web/tool-grounded context expansion
A2 structured judgment scaffold
A2-k multi-sample structured output
A3 verifier-guided selection
episode state and source/tool capture
manual miss taxonomy
study-readiness gate
```

Allowed outcomes are episode repair, source/tool contract repair, scaffold repair, selection-only study, retention-gate work, runtime scale-up, or stopping the branch. This study cannot justify adapter or reranker training by itself.

LLM operation testing for this experiment must run through `test.ipynb` or another recorded real model/runtime path on an actual CUDA GPU or provider runtime. Local Ollama runs are useful neither as operation-test evidence nor as model evidence for this repo.

## Ablation Rules

Use the project arm names consistently:

- `A0`: frozen base instruction/coding model
- `A1a`: base plus self-reasoned context expansion
- `A1b`: base plus web/tool-grounded context expansion
- `A2`: base plus structured judgment scaffold
- `A2-k`: multi-sample structured output under fixed decoding
- `A3`: fixed candidates plus verifier-guided selection
- `A4`: unmerged adapter
- `A5`: trained preference reranker
- `A6`: adapter plus trained reranker

Do not train `A4`, `A5`, or `A6` until the required eval, retention, and drift gates exist and a completed micro-study justifies the branch.

## Archora-Derived Checks

Apply these checks before scaling:

| Check | Question |
|-------|----------|
| Synthesis | What pattern appears across notes, eval misses, and benchmark gaps? |
| Hypothesis | What exact result would prove this branch wrong? |
| Validation | Are variables, controls, sample size, and pass/fail rules explicit? |
| Stats | Are effect size, confidence, and multiple-comparison limits handled honestly? |
| Counterargument | What would a strong reviewer say is the fatal flaw? |
| Peer review | Is the result paper-ready, major-revision material, or not ready? |

Use these as research thinking tools, not as decorative sections.

## ML Intern-Derived Checks

Before implementation, verify:

- current papers, benchmarks, docs, and working examples,
- dataset schema and labels,
- model/provider/runtime feasibility,
- `test.ipynb` plus actual GPU runtime for LLM operation testing,
- exact command and artifact plan,
- smoke path before real run,
- one experiment before any batch or sweep,
- no silent substitution of model, dataset, method, or sequence length.

For Python commands in this repo, use `uv`.

## Direct Execution Rule

When the next evidence requires the actual model/runtime path, run that path instead of building more surrounding process. For the current agentic episode benchmark, that first means creating the smallest 10-episode seed and then using `test.ipynb` or a recorded provider/GPU path for LLM operation testing. If this environment cannot access the runtime, say so plainly, preserve the exact notebook toggle or command the user should run, and do not add more validators unless a real run exposed the need.

The research loop should reduce uncertainty by execution. One failed real smoke run is more useful than several extra guardrails that do not exercise the model.

## Testing Discipline

Use tests only when they protect research-critical behavior: data validation, scoring, report generation, gate decisions, privacy boundaries, or experiment artifacts.

Prefer concise Detroit-style smoke or integration tests. Exercise real repo code through public-synthetic fixtures, temporary files, CLI boundaries, and observable outputs. Do not add mock-heavy tests, private-helper call-order assertions, or broad coverage-padding suites.

Mock only unavoidable external boundaries such as paid model providers, network APIs, or unavailable GPUs, and keep the real script or gate behavior under test.

## Output Standard

Every research note should answer:

- What was the hypothesis?
- What evidence was collected?
- What was compared?
- What failed?
- What decision follows?
- What claim remains unsupported?

If the answer cannot change a next action, the work is not yet a useful experiment.

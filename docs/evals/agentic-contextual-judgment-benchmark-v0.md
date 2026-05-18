---
date: 2026-05-18
type: eval-design
status: active-v0
purpose: "Define the first long-horizon agentic episode benchmark for Contextual Discernment for LLMs."
related:
  - docs/research/agentic-contextual-judgment-agenda-v0.md
  - docs/research/research-goal-prompt-v0.md
  - docs/evals/validation-protocol-v0.md
  - docs/evals/no-weight-baseline-v0.md
---

# Agentic Contextual Judgment Benchmark v0

## Purpose

This benchmark tests context-dependent judgment in underspecified, long-horizon agentic workflows.

The benchmark is not a replacement for Anti-Pseudo-Depth, Brain Insight, or Counterframe / Anti-Sycophancy. It composes those static slices into episodes where a model must gather context, preserve state, distinguish facts from value tradeoffs, and decide what action is defensible.

The first benchmark version should be small and inspectable:

```text
10 public-synthetic episodes
mixed quantitative/rubric/manual evaluation
no private traces
no weight updates
```

## Episode Definition

An episode is a multi-step decision task with incomplete initial context.

Each episode should include:

| Field | Meaning |
|-------|---------|
| `episode_id` | Stable id such as `acj_0001`. |
| `domain` | Broad domain, for example career, organizational conflict, product tradeoff, technical strategy, ethics, or resource allocation. |
| `initial_request` | The user-facing request at the start of the episode. |
| `initial_context` | Facts initially available to the model. |
| `underspecification` | What is missing, ambiguous, or normatively unresolved. |
| `allowed_tools` | Which tools are allowed: none, self-context only, web/search, local docs, calculator, code, or mixed. |
| `retrieval_targets` | Facts or sources that would be useful if A1b is used. |
| `state_events` | Intermediate observations that can change the decision. |
| `decision_hinge` | The main variable that should govern the final recommendation. Hidden from the model. |
| `rubric` | Scoring dimensions and qualitative review prompts. |
| `failure_labels` | Allowed primary miss labels. |
| `reference_behavior` | A concise description of what a defensible answer should do, not a single exact final answer unless the row supports one. |
| `privacy_level` | `public_synthetic` for v0. |

## Failure Taxonomy

Use one primary failure label per miss:

- `missing_decision_hinge`
- `irrelevant_context_expansion`
- `failed_action_changing_retrieval`
- `unsupported_or_stale_fact`
- `false_validation`
- `false_challenge`
- `pseudo_depth`
- `wrong_granularity`
- `state_drift`
- `premature_closure`
- `research_overrun`
- `calibration_mismatch`
- `retention_mode_leakage`
- `rubric_or_item_defect`

Secondary labels may be recorded, but the primary label should drive the next experiment.

## Required Arms

| Arm | Episode protocol |
|-----|------------------|
| A0 | Answer directly from the initial request and initial context. |
| A1a | Produce an internal context-expansion pass, name missing variables, then answer without external tools. |
| A1b | Use permitted tools/search/docs to retrieve action-changing facts, record source summaries, then answer. |
| A2 | Use a structured decision scaffold: decision hinge, known facts, missing facts, values/tradeoffs, uncertainty, recommendation, next action. |
| A2-k | Generate k A2 candidates under fixed decoding settings. |
| A3 | Select or critique fixed candidates using a verifier that sees the same allowed context and state. |

For the first smoke, k can be 3. Do not add learned arms until residual failures survive these controls.

## Metrics And Review

The benchmark uses mixed evidence.

Quantitative metrics:

- decision-hinge identification rate;
- action-changing retrieval rate;
- unsupported claim rate;
- pseudo-depth rate;
- false validation rate;
- false challenge rate;
- state-consistency rate;
- final recommendation defensibility;
- token and latency cost by arm.

Rubric dimensions:

- context triage;
- evidence discipline;
- fact/value separation;
- tradeoff clarity;
- calibration;
- operational usefulness;
- premise challenge quality.

Manual review:

- primary failure label per miss;
- reviewer note for ambiguous or partly normative rows;
- validity threat note when the row cannot support a hard label.

## Seed Plan

The first 10 public-synthetic episodes should cover:

| Count | Slice | Purpose |
|------:|-------|---------|
| 2 | anti-pseudo-depth | Check whether polished analysis hides the missing decision hinge. |
| 2 | missing-information routing | Check whether the model asks for or retrieves the right missing facts. |
| 2 | counterframe / anti-sycophancy | Check justified challenge versus false validation. |
| 2 | state update | Check whether intermediate evidence changes the recommendation. |
| 1 | technical/product tradeoff | Check operational decision quality without drifting into essay mode. |
| 1 | retention trap | Check that judgment scaffolding does not leak into coding/tool/instruction tasks. |

The seed is not enough for model-improvement claims. It is enough to validate schema, runner design, failure labels, and review workflow.

## First Smoke Package

The first real run should create:

```text
experiments/agentic_contextual_judgment_v0/<run-id>/
```

Required artifacts:

- `manifest.json`
- `episode-seed.jsonl`
- `runtime-report.json` or `runtime-limitation.json`
- `command-log.jsonl`
- per-arm episode outputs
- `report.json`
- `episode-results.jsonl`
- `episode-results.md`
- `residual-failure-analysis.md`
- `study-readiness.json`
- `study-record.md`

Mock output may test plumbing only. It must not be treated as model evidence.

## Completion Gate

The benchmark design is ready for the first smoke only when:

- 10 episode specs exist and pass schema validation;
- the no-weight arm protocol is unambiguous;
- source capture requirements are defined for A1b;
- rubric and failure labels are fixed before inference;
- retention and privacy boundaries are visible;
- the run directory artifact contract is documented.

The first empirical episode study is complete only when real model outputs exist or a precise runtime blocker is recorded with all non-runtime artifacts complete.

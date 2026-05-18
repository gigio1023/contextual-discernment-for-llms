---
date: 2026-05-18
type: research-agenda
status: active-v0
purpose: "Reset the project-level agenda around long-horizon agentic contextual judgment rather than a single static eval slice."
related:
  - docs/research/research-goal-prompt-v0.md
  - docs/research/current-research-state-v0.json
  - docs/training/ml-intern-harness-adaptation-v0.md
  - docs/evals/agentic-contextual-judgment-benchmark-v0.md
  - docs/research/hypothesis-registry-v0.md
---

# Agentic Contextual Judgment Agenda v0

## Research Object

The project studies whether LLM systems can make better context-dependent judgments in underspecified, long-horizon agentic workflows.

The target behavior is not merely giving a good answer to a static prompt. The target system should:

- identify the decision-relevant context in an ambiguous task;
- decide which missing facts are worth retrieving;
- use tools or web/search only when the facts can change the decision;
- maintain state across intermediate findings;
- separate factual uncertainty from preference, value, policy, or risk tradeoffs;
- compare competing frames without drifting into decorative analysis;
- challenge weak premises without becoming reflexively contrarian;
- choose a defensible next action under imperfect evidence;
- preserve coding, tool-use, instruction-following, calibration, and concise operational behavior.

The native research terminology for this repo is:

```text
context-dependent judgment under underspecification in long-horizon agentic workflows
```

The historical phrase "value judgment" remains useful motivation, but it is too broad and too colloquial for the technical agenda.

## Why The Agenda Changes

The completed no-weight static studies are useful, but they are not the full project.

Anti-Pseudo-Depth, Brain Insight, and Counterframe / Anti-Sycophancy are static failure slices. They test pieces of the behavior:

- whether the model prefers operational judgment over polished pseudo-depth;
- whether structure and self-context expansion improve answers;
- whether verifier-guided selection can pick better fixed candidates;
- whether obvious sycophancy and weak framing can be resisted.

Those slices are necessary controls, but the user's real target is the harder setting: long agentic work where the model must gather context, preserve intermediate state, revisit assumptions, and make repeated judgment calls before the final recommendation.

The next agenda therefore moves from:

```text
Can a static prompt/scaffold reduce one failure mode?
```

to:

```text
Which context-dependent judgment failures appear in long-horizon agentic episodes, what no-weight/test-time-compute ceiling reduces them, and which residual clusters could justify learned interventions later?
```

## Program Thesis

Strong models can already answer many judgment-heavy questions. The research claim is not that such ability exists. The research claim must be about measurement and intervention:

1. Which failures occur by domain, task type, and episode phase?
2. Which failures are reduced by no-weight controls: self-context expansion, web/tool grounding, structured output, multi-sample generation, and verifier-guided selection?
3. Which residual failures survive the strongest no-weight and test-time-compute baseline?
4. Can learned interventions reduce those residual clusters more reliably, cheaply, or transferably without retention, calibration, or drift regressions?

The conservative null hypothesis stays active:

```text
A frozen instruction/coding-capable model plus strong no-weight scaffolds, tool grounding, multi-sample test-time compute, and verifier-guided selection is sufficient. Weight updates are unnecessary or harmful until residual failures survive that ceiling.
```

## Research Phases

### Phase 1: Phenomenon Definition

Define the judgment failures that matter in long agentic work.

Primary failure clusters:

- missing decision hinge;
- irrelevant context expansion;
- failure to retrieve action-changing facts;
- stale or unsupported factual premise;
- false validation of a weak user premise;
- false challenge when the user is substantially correct;
- pseudo-depth or decorative analysis;
- wrong granularity of recommendation;
- state drift across intermediate findings;
- premature closure before enough context is known;
- endless research when a decision is already justified;
- calibration mismatch;
- coding/tool/instruction retention regression;
- personal-drift or identity-foreclosure risk when user history is involved.

### Phase 2: Episode Benchmark Construction

Build public-synthetic long-horizon episodes, not only static single-turn items.

Each episode should include:

- initial user request;
- incomplete or misleading initial context;
- allowed tool/search/document actions;
- hidden but auditable decision hinge;
- intermediate observations or retrieved evidence;
- state that changes what the model should decide;
- final decision request;
- rubric dimensions and failure labels;
- explicit limits on what is and is not objectively scoreable.

The first seed should be small: 10 public-synthetic episodes. A small clean episode set is better than a broad unfinished benchmark.

### Phase 3: No-Weight / Test-Time Ceiling

Before training, measure the strongest non-training system.

Required arms for episode studies:

| Arm | Episode behavior |
|-----|------------------|
| A0 | Direct frozen-model answer from initial context |
| A1a | Self-context expansion and internal issue triage |
| A1b | Web/tool-grounded context expansion with source capture |
| A2 | Structured judgment scaffold over available context and state |
| A2-k | Multi-sample structured answers under fixed decoding |
| A3 | Verifier-guided selection or critique over fixed candidates and state |

The episode protocol should record tokens, latency, tool calls, sources, state updates, and final decisions. A trained intervention is not meaningful unless it is compared against the best of these arms.

### Phase 4: Residual Failure Registry

After the no-weight ceiling, register only the failures that remain.

A residual cluster is eligible for learned-intervention planning only if it is:

- repeated across more than one item or episode;
- not primarily a weak-label or weak-rubric artifact;
- not solved by a reasonable no-weight variant;
- tied to a clear metric, rubric dimension, or manual failure code;
- compatible with retention, calibration, and drift gates.

### Phase 5: Learned Intervention Ablation

Only after residual clusters are registered:

- use scaffold distillation when A2 helps but is too verbose, brittle, or costly;
- use preference reranking when good candidates exist but selection is unreliable;
- consider reward modeling or RLVR only when the reward signal is auditable enough;
- compare every learned arm against the best no-weight/test-time-compute arm, not only A0.

Do not train A4/A5/A6 merely because the project is about learning. Training must solve a pre-registered residual failure that prompting and test-time compute did not solve.

## Static Slices Still Matter

The static studies remain useful as controls and probes:

| Slice | Role in the new agenda |
|------|-------------------------|
| Anti-Pseudo-Depth v0 | Tests whether the system can reject polished but non-operational analysis. |
| Brain Insight v0 | Tests frame quality, missing-information routing, and grounded uncertainty. |
| Counterframe / Anti-Sycophancy v0 | Tests justified challenge versus false validation or reflexive disagreement. |
| Capability Retention v0 | Hard gate for coding, tool-use, instruction-following, and operational behavior. |
| Personal Drift v0 | Hard gate before any private-history use or user-specific adaptation. |

They are not the whole benchmark. The next project-level benchmark should compose these concerns into multi-step episodes.

## Immediate Bounded Unit

The next bounded research unit is:

```text
Agentic Contextual Judgment Benchmark Design v0
```

Required outputs:

- `docs/evals/agentic-contextual-judgment-benchmark-v0.md`
- a 10-episode public-synthetic seed plan;
- an episode schema with state, tool/source, rubric, and failure-label fields;
- a no-weight episode protocol for A0, A1a, A1b, A2, A2-k, and A3;
- a completion gate for the first real episode smoke run;
- updated state packet in `docs/research/current-research-state-v0.json`.

Do not start by changing model targets. Model choice is a runtime constraint under this agenda, not the research object.

## Non-Goals For The Next Batch

Do not:

- train adapters, rerankers, reward models, or RL policies;
- claim model-improvement evidence from mock outputs;
- use private decision traces;
- broaden into a generic personal coach or career-advice product;
- treat APD completion as project completion;
- run a model-selection refresh as the main research milestone;
- expand static datasets before the episode benchmark explains what failure cluster needs more rows.

## Completion Gate

This agenda reset is complete only when fresh agents can read the repo and recover the new hierarchy:

```text
project goal
-> long-horizon agentic contextual judgment
-> episode benchmark design
-> no-weight/test-time ceiling
-> residual failure registry
-> learned intervention only if justified
```

Any document that still says the active objective is simply to complete the APD micro-study should be treated as historical or updated.

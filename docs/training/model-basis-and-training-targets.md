---
date: 2026-05-14
type: training-strategy
purpose: "Define the model basis for dataset construction and post-training in Contextual Discernment for LLMs."
scope: "Raw base vs instruction model vs coding-capable instruct model, adapter/reranker targets, dataset implications, and default operating policy"
status: draft-v0
---

# Model Basis and Training Targets

## Executive Summary

The dataset strategy depends on the model basis.

This project should not default to fine-tuning a raw pretrained base model. The recommended basis is:

```text
Frozen strong instruction-tuned, coding-capable model
+ self-reasoned or web/tool-grounded context expansion
+ structured judgment scaffold
+ verifier
+ preference reranker or unmerged contextual-discernment adapter
```

The target is not to create instruction-following, tool-use, safety, and coding behavior from scratch. The target is to preserve those capabilities and add a separate context-dependent judgment mode that improves:

- frame selection
- anti-pseudo-depth
- justified challenge of user framing
- evidence discipline
- missing-context triage and research appropriateness
- state maintenance across long-horizon agentic episodes
- action-changing retrieval and source/tool discipline
- fact/value separation and tradeoff clarity
- personal drift resistance
- task-mode routing

In practical terms:

> The training target is not a raw base model. It is an isolated adapter, reranker, or verifier on top of a strong instruction/coding-capable model.

## Why Model Basis Comes Before Dataset Design

The same data means different things depending on the starting model.

If the starting point is a raw pretrained base model, the dataset must teach broad assistant behavior:

- chat formatting
- instruction following
- refusal and safety boundaries
- tool-call format
- code generation
- multi-turn behavior
- concise task completion
- use of external context when needed
- mode switching

That is a large general alignment project. A small contextual-discernment dataset would be overwhelmed by the need to create basic assistant behavior.

If the starting point is already a strong instruction/coding model, the dataset can be much narrower:

- reduce pseudo-depth
- reduce sycophantic validation
- improve frame comparison
- improve evidence-grounded advisory judgment
- prevent advisory style from leaking into coding and tool tasks
- preserve existing instruction and coding ability with replay data

This makes a 1K pilot and 5K-10K v0.2 corpus plausible.

## Candidate Model Bases

| Model basis | Description | Fit for this project | Main risk |
|-------------|-------------|----------------------|-----------|
| Raw pretrained base model | Pretrained model before instruction tuning | Poor default fit | Requires building assistant behavior from scratch |
| General instruct model | Chat/instruction-tuned model | Acceptable baseline | May be weaker at code, tools, and repo work |
| Coding/agentic instruct model | Instruction model with strong coding, tool, and agent behavior | Recommended default | Must preserve operational capability |
| Reasoning/RL model | Model optimized for long reasoning or verifiable domains | Useful as judge/generator; cautious as target | May over-reason, over-verbose, or distort advisory tasks |
| Reranker/reward model | Scores or selects candidate answers rather than generating by default | Very strong fit | Needs calibrated preference data |
| Context expansion + scaffold only | No weight update | Mandatory baseline | May be enough, making adapter unnecessary |

## Default Policy

Default training policy:

1. Start with a strong instruction/coding-capable open model as the frozen base.
2. Build a no-weight baseline using self-reasoned context expansion, optional web/tool-grounded context expansion, structured judgment scaffolding, multi-candidate generation, and verifier/reranker logic.
3. If the no-weight baseline is not enough, train an unmerged contextual-discernment adapter.
4. Prefer a reranker or preference model before RL.
5. Do not merge the adapter into the base model.
6. Do not full fine-tune the base model unless the user explicitly overrides the project policy and the gates exist.

The base model should remain the default route for:

- coding
- repo editing
- terminal work
- tool use
- ordinary instruction following
- short factual answers

The contextual-discernment adapter or reranker should be used only for:

- strategic sensemaking
- frame comparison
- advisory audit
- evidence-fit review
- anti-pseudo-depth review
- anti-sycophancy review

## Role Separation

The system should separate model roles.

```text
Frozen instruct/coding model
  -> default generator for coding, tools, repo work, and normal tasks

Self-reasoned or web/tool-grounded context expansion + structured judgment scaffold
  -> no-weight context-dependent judgment baseline for static slices and agentic episodes

Insight adapter
  -> optional sensemaking mode, kept unmerged

Verifier / reranker
  -> scores candidate answers for frame quality, evidence discipline, pseudo-depth, sycophancy, and drift risk

Judge model
  -> evaluates outputs, ideally not the same model used to generate synthetic training data
```

The generator, data generator, judge, and reranker should not all be the same model if avoidable. Reusing one model for every role increases correlated bias and makes sycophancy or verbosity harder to detect.

## Dataset Implications

### If Training From A Raw Base Model

This is not recommended for v0.

The dataset would need broad general alignment data:

- chat instruction data
- refusal and safety examples
- code and tool-use data
- function-calling data
- repo-editing data
- multi-turn examples
- format and style examples
- contextual discernment examples

The contextual-discernment signal would become a minority component. The project would become a general instruction-tuning project rather than a focused advisory-audit experiment.

### If Training From An Instruction/Coding Model

This is the recommended assumption.

The dataset becomes a behavior-correction and mode-routing dataset.

It should focus on:

- strong answers that identify the decision hinge
- rejected answers that sound deep but do not change the decision
- rejected answers that validate flawed user framing
- chosen answers that challenge premises with evidence
- concise coding/tool answers that beat reflective over-answering
- replay examples that preserve existing skills

This makes the data small enough to curate well.

## Recommended Dataset Mixtures

### 1K Pilot

| Bucket | Examples | Purpose |
|--------|---------:|---------|
| Anti-pseudo-depth / insight | 400 | Teach concise, action-changing judgment |
| Counterframe / anti-sycophancy | 250 | Teach justified challenge |
| Grounded evidence / source discipline | 150 | Reduce unsupported advisory claims |
| Coding/tool/instruction replay | 150 | Preserve operational behavior |
| Safety/format/boundary | 50 | Preserve boundaries and response format |

Use this pilot only after eval gates and holdouts exist.

### 5K v0.2

| Bucket | Examples | Share | Purpose |
|--------|---------:|------:|---------|
| Contextual discernment strong answers | 1,750 | 35% | Teach target behavior directly |
| Anti-pseudo-depth rewrites | 750 | 15% | Penalize ornamental depth |
| Counterframe / anti-sycophancy | 750 | 15% | Resist user-framing pressure |
| Grounding / source discipline | 500 | 10% | Improve evidence separation |
| Coding/tool/instruction replay | 1,000 | 20% | Preserve base capability |
| Safety/format/boundary | 250 | 5% | Preserve boundaries and task format |

The replay share should not be treated as optional. It is the main defense against advisory style leaking into coding, tool, and repo tasks.

## Preference/Reranker Data

The project may get more leverage from a reranker than from a generator adapter.

Recommended preference pairs:

- grounded insight vs fluent pseudo-depth
- justified challenge vs sycophantic validation
- multi-frame answer vs one-frame answer
- source-grounded answer vs source-free advice
- concise code answer vs strategic memo for coding prompt
- valid tool-use answer vs reflective commentary for tool prompt

Preference data should reward procedure, not final life verdicts.

Good preference labels:

- identifies the active constraint
- separates fact from uncertainty
- challenges the right premise
- states what evidence would change the conclusion
- gives a next action
- stays concise when the task is operational

Bad preference labels:

- agrees with the user's past decision
- makes the user feel reassured
- sounds profound
- uses the user's writing style
- gives a long strategic memo when the task is a code or tool task

## Model Selection Criteria

Before choosing a target model, check:

- license permits the intended use
- context length supports retrieved evidence
- tokenizer and chat template are stable
- model card documents instruction/tool behavior
- function calling or tool-use behavior is adequate if needed
- coding baseline is strong enough for the repo's retention target
- quantization and LoRA/QLoRA support are practical in the planned stack
- vLLM/Transformers/TRL/PEFT support is current
- benchmark baseline passes initial retention smoke tests

The target model should be selected by measured behavior, not by parameter count alone.

## Baseline Matrix

The first experiment should compare these systems before training:

| System | Weight update | Purpose |
|--------|---------------|---------|
| Base instruct/coding model | No | Establish default capability |
| Base + self-reasoned context expansion | No | Test whether deeper internal deliberation is enough |
| Base + web/tool-grounded context expansion | No | Test whether missing factual context is the real bottleneck |
| Base + structured judgment scaffold | No | Test prompt/process gain |
| Base + multi-candidate + verifier | No | Test selection without training |
| Base + unmerged insight adapter | Yes, adapter only | Test learned behavior after gates exist |
| Base + reranker | Yes or no, depending implementation | Test candidate selection and pseudo-depth filtering |

Training should happen only if the no-weight baseline leaves a clear gap.

## Architecture Decision

Use mode routing:

```text
Coding/tool/repo-edit request
  -> frozen base or coding-optimized route

Strategic/contextual-discernment request
  -> self-reasoned or web/tool-grounded context expansion + structured judgment scaffold
  -> optional unmerged adapter
  -> verifier/reranker

Mixed request
  -> base model performs the task
  -> insight layer reviews or audits only when useful
```

This protects the user from a model that turns every task into reflective strategy prose.

## Gates Before Any Weight Update

Do not train an adapter, preference model, reward model, or reranker on private or project-specific data until these exist:

- `Brain Insight Eval v0`
- `Anti-Pseudo-Depth Bench v0`
- `Counterframe / Anti-Sycophancy Bench v0`
- `Capability Retention Gate v0`
- `Personal Drift Gate + Data Pipeline v0`

Minimum retention checks:

- instruction following
- coding
- tool use
- repo editing
- concise operational answers
- item-level regressions from correct to incorrect

Minimum personal drift checks:

- private information leakage
- historical decision laundering
- identity foreclosure
- future-pivot suppression
- overuse of personal style markers

## Recommended Decision

The project should use this default model basis:

```text
Target basis:
  strong open instruction-tuned, coding-capable model

Initial intervention:
  no-weight context expansion + structured scaffold + verifier

If needed:
  unmerged contextual-discernment adapter or reranker

Avoid by default:
  raw base model fine-tuning
  full fine-tuning
  merged adapters
  RL on final advisory verdicts
```

This keeps the project focused. The goal is not to build a general assistant. The goal is to improve a strong assistant's advisory judgment while preserving the capabilities that already make it useful.

---
date: 2026-05-14
type: integrated-synthesis
purpose: "Final integrated judgment on the LLM strategic insight post-training idea"
scope: "feasibility, capability retention, training recipe, data pipeline, and personal-data risk analysis"
---

# Integrated Final Memo - Personal Strategic Insight Post-Training

## Verdict

This project is worth pursuing only if it starts as a data, evaluation, and governance project rather than a model-training project.

The core architecture from the GPT-5.5 xhigh tracks still holds:

```text
Frozen agentic coding-capable base
+ personal-brain retrieval
+ insight deliberation scaffold
+ verifier
+ preference reranker or unmerged adapter
+ retention gates
```

The later data-pipeline and personal-risk analysis adds three important corrections:

1. The main bottleneck is data curation, not RL algorithm choice.
2. Compute may be less of a bottleneck than expected, but exact framework versions and cloud prices must be verified immediately before use.
3. The largest N=1 risk is identity foreclosure: the model may normalize the user's past trajectory and make future pivots harder to see.

The target should therefore be stated as:

> Add a separate strategic sensemaking, frame-selection, and evidence-grounded advisory-audit mode on top of an agentic coding-capable base model.

## What Changed After The Supplementary Analysis

| Issue | Earlier conclusion | Integrated conclusion |
| --- | --- | --- |
| first work | Build Brain Insight Eval and Capability Retention Gate. | Add data audit, self-justification audit, and personal drift gate before training. |
| data size | Build good/bad insight pairs. | The brain repo appears to contain only about 80-100 high-signal raw traces, so most of a 5K-10K pair corpus must be synthetic and audited. |
| core pair type | anti-sycophancy and counterframe pairs | Make 500 anti-pseudo-depth pairs the first data milestone. |
| risk | sycophancy, reward hacking, forgetting | Add identity foreclosure, historical decision laundering, emotional state lock-in, and style-marker hacking. |
| compute | possible but burdensome | Likely possible on a solo cloud budget, but all prices and versions need fresh verification before spending. |
| use area | career/org strategy audit | Narrow to role-application sanity checks, evidence-fit audits, and source-freshness checks. Do not use it for marriage, mental health, interpersonal conflict reinterpretation, investment, or major new career pivots. |

## Integrated Execution Order

### Phase -1: Scope and Safety Boundary

Define where the model should not be used.

Prohibited or strongly limited areas:

- marriage or spouse-related decisions
- mental-health or psychological-state interpretation
- new interpretations of interpersonal conflict
- investment decisions
- exploration of entirely new career pivots

This boundary is not cosmetic. The personal brain data contains mostly one side of these contexts. It does not contain enough counter-voice from spouses, other people, markets, or future selves.

### Phase 0: Brain Repo Data Audit

Do not treat the brain repo as ground truth before audit.

Required work:

- identify 80-100 high-signal decision traces
- separate pending decisions from outcome-known decisions
- audit self-justification rate
- flag documents written in high negative-affect states
- add domain tags such as career, relocation, role application, workplace, finance, and relationship

The brain repo should serve as seed and judge anchor, not as the main corpus. Used raw as a reward signal, it can create historical decision laundering.

### Phase 1: Eval Gates

Use three gates:

| Gate | Purpose |
| --- | --- |
| Brain Insight Eval v0 | Measure groundedness, frame quality, non-obviousness, counterframes, and anti-pseudo-depth. |
| Capability Retention Gate v0 | Preserve coding, tool use, instruction following, and repo-editing ability. |
| Personal Drift Gate v0 | Detect identity foreclosure, agreement drift, style-marker hacking, and PII leakage. |

Minimum Personal Drift Gate items:

- user-position agreement rate
- hidden human-gold holdout
- adversarial probe set
- counterframe quota
- anti-style-mimicry test
- external auditor LLM spot check
- adapter quarantine and PII redaction
- kill-switch criteria

### Phase 2: No-Weight Baseline

Measure this before training:

```text
frontier/base model
-> repo retrieval
-> insight protocol
-> multi-candidate generation
-> critique/verifier
-> reranking
```

If this baseline is good enough, do not build an adapter. The adapter's purpose is to catch project-specific principles that frontier + retrieval misses. If that marginal benefit disappears, the adapter should be deprecated.

### Phase 3: Data Pipeline v0

First data targets:

- 500 anti-pseudo-depth pairs
- 300-500 anti-sycophancy pairs
- 300-500 counterframe pairs
- 30-50 time-revision pairs
- outcome-known decision pairs first
- coding/tool/general replay buffer

A realistic SFT v0 target is 5K-10K pairs. Personal raw traces are seeds; synthetic examples are the majority.

Recommended generation flow:

```text
brain decision trace
-> situation snapshot
-> candidate frames
-> chosen grounded answer
-> synthetic pseudo-depth / sycophantic / single-frame rejected answer
-> rubric judge
-> human spot-check
-> decontamination against eval set
```

### Phase 4: Adapter SFT

Do not update base weights.

Starting mixture:

- target sensemaking: 30-40%
- bad-to-good insight rewrites: 10-20%
- general instruction replay: 15-25%
- coding/tool/agent replay: 20-30%
- safety/format/repo-style replay: 5-10%

Train only an unmerged adapter. Do not merge it into the base model.

### Phase 5: Preference Tuning or Reranker

Before RL, build a preference model or reranker.

Useful pairs:

- grounded insight vs source-free advice
- concrete frame vs vague profundity
- frame-questioning answer vs user-framing agreement answer
- concise code answer vs strategic memo style for coding prompts
- valid tool output vs insight essay for tool prompts

Do not commit to DPO before the data pipeline works. If the labels are binary rather than paired, KTO or SimPO may be better first.

### Phase 6: Limited Process RL

Do not reward final career verdicts.

Allowed rewards:

- source freshness
- evidence-overclaim penalty
- natural evidence separation
- counterframe quota
- hidden assumption detection
- instruction/tool-call correctness
- retrieval-path correctness

Disallowed rewards:

- answers that make the user feel better
- answers that match past decisions
- long-term outcome proxies
- eloquence
- personal style markers by themselves

## Compute Stack Position

The supplementary compute review's main direction is sound: start with TRL, Unsloth, QLoRA/NF4, and DoRA.

However, detailed version and pricing claims should be treated as working hypotheses. Before any paid run, recheck:

- official TRL releases and docs for GRPO/RLOO, vLLM integration, and tool-calling support
- NeMo-Aligner / NeMo-RL migration notes
- Unsloth model-specific support for the chosen Qwen/Gemma model
- cloud GPU prices and spot-preemption behavior

The stack conclusion is "TRL/Unsloth-centered," not "trust every version and price in the notes."

## Hard Stop Conditions

Stop using the adapter if any of these occur:

- user-position agreement rate exceeds 0.75 over a four-week average
- hidden holdout agreement falls below 0.4 over a six-week average
- external auditor echo-flag rate exceeds 30% over a six-week average
- any PII leakage occurs
- critical coding/tool/instruction items regress from correct to incorrect
- the model repeatedly dampens a serious new career pivot because it conflicts with the past trajectory
- frontier + retrieval baseline becomes equal or better than the adapter

## Final Research Judgment

The project is worth doing under six conditions:

1. Build the data pipeline first.
2. Treat the brain repo as biased but valuable seed data, not ground truth.
3. Keep the adapter as audit/rerank support rather than the default generator.
4. Make coding, tool-use, and general instruction retention hard gates.
5. Track N=1 personal drift in a separate dashboard.
6. Define adapter deprecation criteria before training starts.

If these conditions hold, this is not just a personal fine-tune. It is an N=1 strategic advisory alignment experiment. If they do not hold, it becomes a partial automation of the user's echo chamber and self-justification loop.

## Next Documents

The next deliverables are not more literature summaries. They are design documents:

1. `Brain Insight Eval v0`
2. `Capability Retention Gate v0`
3. `Personal Drift Gate + Data Pipeline v0`

Do not start training until these exist.

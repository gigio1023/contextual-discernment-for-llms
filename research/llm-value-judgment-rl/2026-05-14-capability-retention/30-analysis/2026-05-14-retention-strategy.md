---
date: 2026-05-14
type: analysis
scope: "training strategy for adding strategic insight while preserving existing capability"
---

# Retention Strategy - Do Not Trade Away Agentic Coding

## Verdict

To preserve programming, agentic coding, tool use, and instruction following, strategic insight should be attached as a mode rather than baked directly into the base model.

The safest first architecture is:

```text
frozen coding-capable instruct model
+ personal-brain retrieval
+ insight deliberation scaffold
+ post-hoc verifier
+ preference-tuned reranker or unmerged adapter
```

Full fine-tuning, merged LoRA, and GRPO/RL all belong later. The first experiment should focus on baseline measurement, evaluation, and adapter isolation.

## Non-Negotiable Principle

Existing capability preservation is a hard gate, not an auxiliary metric.

Treat the run as a failure if any of the following clearly regresses, even when insight scores improve:

- coding test pass rate
- repository-level edit quality
- tool/function-calling schema adherence
- long instruction following
- compliance with `AGENTS.md` operating rules
- discipline under bilingual instructions, source-of-truth boundaries, and index-first navigation

The goal is not a model that merely sounds strategic. The goal is to preserve the search, decomposition, and verification behavior of an agentic coding model while improving frame generation and insight selection for human or organizational contexts.

## Training Architecture

### Stage 0 - No Training

First build no-training baselines:

1. frozen base alone
2. frozen base plus personal-brain retrieval
3. frozen base plus retrieval plus insight scaffold
4. frozen base plus retrieval plus scaffold plus verifier/reranker

If this stage produces a large gain, delay model training. Problems solved by context assembly, prompts, scaffolds, or verification should not be turned into weight-update risk.

### Stage 1 - SFT Adapter

The target is not a "wiser" final answer. The target is a repeatable reasoning procedure.

Training units:

- observed-event summary
- candidate frames
- counterframes
- what each frame explains and misses
- selected insight
- action implications
- disconfirming evidence
- natural separation of sourced facts, estimates, and recommendations

Operating rules:

- freeze base weights
- train an unmerged LoRA/QLoRA adapter
- save it as a separate `insight-sft` adapter
- keep adapter-on/off comparisons easy
- do not merge

A reasonable starting SFT mixture:

| Data type | Share |
| --- | --- |
| target abductive/sensemaking traces | 30-50% |
| general instruction following | 20-30% |
| coding/agent/tool-use retention | 20-30% |
| safety/refusal/format retention | 5-10% |

When target data is weak, increasing epochs is the wrong first move. Improve data quality and rejected anti-patterns first.

### Stage 2 - Preference Tuning or Reranker

After SFT, use DPO/IPO/KTO-style preference tuning or a separate reranker.

The chosen/rejected pairs should make the preference boundary explicit:

| Chosen | Rejected |
| --- | --- |
| insight tied to observed evidence | polished but unsupported abstraction |
| a frame that changes action | advice that feels reassuring but changes no decision |
| an answer that tests counter-hypotheses | an answer that only refines the user's framing |
| calibrated uncertainty and falsification conditions | confident closure without evidence |
| direct, correct answers to coding/tool prompts | strategic-memo treatment of every prompt |

Style containment matters. Include pairs where a concise, correct coding answer beats a strategic memo so the model does not overapply the insight style.

### Stage 3 - Process RL Only If Necessary

RL should be the last step, and if used, it should reward process quality rather than final verdicts.

Allowed reward:

- source freshness
- citation consistency
- evidence-overclaim penalty
- counterframe generation
- anti-pseudo-depth
- uncertainty calibration
- project instruction adherence
- coding/tool/instruction retention gates

Disallowed reward:

- final outcome reward for whether the conclusion was "right"
- standalone user-satisfaction reward
- a single LLM judge rating an answer as "more insightful"
- proxies such as length, tone, or philosophical vocabulary

For this project, RL should be treated as a way to reduce defined process errors, not as the mechanism that creates insight.

## Retention Mechanisms

| Mechanism | Use | Assessment |
| --- | --- | --- |
| adapter isolation | required | Keeps the base recoverable. |
| replay/mix-in | required | Mix coding, tool-use, and instruction-following examples into every training run. |
| KL to reference | required | Anchor to the instruct checkpoint before adapter training. |
| early stopping | required but insufficient | Stop when retention gates degrade; do not treat this as a complete defense. |
| model averaging/HMA | second-pass candidate | There is evidence for alignment-tax mitigation, but it adds complexity. |
| model merging | avoid operationally | Use only after the release retention gate passes; it is not a forgetting defense. |
| EWC/importance regularization | research candidate | Implementation complexity is high relative to first-experiment value. |
| router/MoE adapter | later candidate | Requires stable task routing evaluation. |

## Model Choice

Start small.

| Stage | Candidates |
| --- | --- |
| fast experiments | `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it` |
| Qwen comparison | Qwen3 4B/8B or Qwen3.5 4B family |
| scale-up | `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, `google/gemma-4-26B-A4B-it`, `google/gemma-4-31B-it` |

`Qwen/Qwen3.6-35B-A3B` should be treated as a strong frozen baseline or evaluator candidate because its value lies in agentic coding and thinking preservation.

## Operating Rule

Do not enable the insight adapter by default.

- Coding, tool, and repo-edit requests should use the base model or a coding-optimized mode.
- Career, organization, or strategy requests can use the sensemaking adapter plus retrieval and verifier.
- Mixed tasks should let the base model do the work, then call the insight adapter only for a separate review or reranking step.

This prevents strategic insight style from spreading into every task.

## Bottom Line

Preserving existing capability is not solved by one training trick. It is mostly an operating structure:

1. Keep the base frozen.
2. Add insight through adapters, rerankers, and scaffolds.
3. Use replay and KL to reduce drift.
4. Pass public benchmarks and project-specific custom evaluations at every checkpoint.
5. Track item-level 1->0 regressions, not only averages.
6. Delay merging and full RL until the end.

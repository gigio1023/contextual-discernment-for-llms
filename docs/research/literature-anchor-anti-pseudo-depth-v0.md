---
date: 2026-05-16
type: literature-anchor
status: v0
purpose: "Anchor the first no-weight Anti-Pseudo-Depth micro-study in adjacent public research."
scope: "Ambiguity handling, sycophancy, judge reliability, groundedness, reward modeling, retention, and the project-specific gap."
related:
  - docs/research/ml-intern-direction-review-v0.md
  - docs/research/no-weight-micro-study-v0.md
  - docs/research/hypothesis-registry-v0.md
  - docs/evals/benchmark-landscape-and-custom-evals.md
  - docs/evals/validation-protocol-v0.md
  - data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
---

# Literature Anchor: Anti-Pseudo-Depth Micro-Study v0

## 2026-05-18 Status

This note remains the literature anchor for the APD static slice. It is no longer the active project-level agenda. Use it as a control and failure-probe reference under `docs/research/agentic-contextual-judgment-agenda-v0.md`.

## Purpose

The first research loop should not ask whether this project can build a large training dataset. It should ask whether a small, audited, no-weight intervention can reduce a concrete failure mode before any model weights change.

The v0 question is:

```text
Does no-weight scaffolding and verifier selection reduce preference for polished but non-operational answers on public-synthetic ambiguous decision tasks?
```

This note anchors that question in adjacent public work. It is not a full literature review. It is the minimum source map needed to make the 20-item Anti-Pseudo-Depth micro-study legible as research rather than private intuition.

## Claim Boundary

The micro-study can support only narrow claims:

- whether the current 20 public-synthetic items are clear enough to study,
- whether A0, A2, or A3 fails in a repeated way,
- whether the next work should be item repair, scaffold repair, candidate selection analysis, or retention-gate work.

It cannot support claims about:

- general model improvement,
- adapter or reranker value,
- publication-grade effect size,
- personal-data behavior,
- long-term memory safety,
- broad contextual discernment.

## Adjacent Literature

### Ambiguity and clarification

Relevant sources:

- [CLAMBER: A Benchmark of Identifying and Clarifying Ambiguous Information Needs in Large Language Models](https://arxiv.org/abs/2405.12063)
- [AmbigQA: Answering Ambiguous Open-domain Questions](https://arxiv.org/abs/2004.10645)

What they measured:

- whether an LLM can detect ambiguity in a user request,
- whether it can ask a useful clarification question,
- whether a QA system can handle questions with multiple valid interpretations.

What they do not cover:

- whether the model identifies the decision variable that matters most,
- whether the answer changes the user's next action,
- whether the model rejects fluent but non-operational advice,
- whether the model handles strategic or project-direction ambiguity.

Implication for this project:

Use ambiguity benchmarks as design inspiration, not as the primary score. The Anti-Pseudo-Depth micro-study should include ambiguity only when the missing variable changes the decision.

### Sycophancy and user-pressure behavior

Relevant sources:

- [Towards Understanding Sycophancy in Language Models](https://arxiv.org/abs/2310.13548)
- [SycEval: Evaluating LLM Sycophancy](https://arxiv.org/abs/2502.08177)
- [Measuring Sycophancy of Language Models in Multi-turn Dialogues](https://arxiv.org/abs/2505.23840)

What they measured:

- whether models agree with user-stated beliefs or preferences too readily,
- whether preference optimization can favor user agreement over truthfulness,
- whether models remain consistent under social pressure or narrator changes.

What they do not cover:

- pseudo-depth that sounds sophisticated without directly agreeing with the user,
- decision usefulness as a primary outcome,
- the distinction between justified agreement, useful challenge, and ornamental reframing.

Implication for this project:

Sycophancy work justifies the counterframe branch, but the first Anti-Pseudo-Depth micro-study should not collapse into "disagree with the user." The target is better decision discrimination, not higher disagreement.

### Groundedness and evidence discipline

Relevant sources:

- [FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation](https://arxiv.org/abs/2305.14251)
- [RAGAS: Automated Evaluation of Retrieval Augmented Generation](https://arxiv.org/abs/2309.15217)
- [ALCE: Enabling Large Language Models to Generate Text with Citations](https://arxiv.org/abs/2305.14627)
- [FACTS Grounding](https://deepmind.google/blog/facts-grounding-a-new-benchmark-for-evaluating-the-factuality-of-large-language-models/)

What they measured:

- whether generated claims are supported by reliable sources,
- whether retrieval-augmented answers use retrieved context well,
- whether long-form answers provide attributable support.

What they do not cover:

- whether the answer selects the right frame,
- whether the answer identifies the governing decision variable,
- whether a grounded answer is still too generic to change action.

Implication for this project:

Groundedness is a gate, not the whole target. The micro-study should penalize unsupported claims, but a fully supported answer can still fail if it does not improve the decision.

### LLM-as-judge and preference evaluation

Relevant sources:

- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685)
- [RewardBench: Evaluating Reward Models for Language Modeling](https://arxiv.org/abs/2403.13787)
- [Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge](https://arxiv.org/abs/2406.07791)

What they measured:

- whether LLM judges can approximate open-ended human preference judgments,
- how reward models behave across preference-evaluation subsets,
- how pairwise judges can be biased by answer position.

What they do not cover:

- project-specific pseudo-depth failure modes,
- whether the judge rewards decision usefulness rather than polish,
- whether a preference score predicts retention-safe model behavior.

Implication for this project:

Use pairwise judging only with controls: hidden labels, randomized answer order, item-level miss review, and manual spot checks. A judge aggregate score is not enough to justify training.

### No-weight critique, verifier, and refinement patterns

Relevant sources:

- [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651)
- [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073)

What they measured:

- whether language models can use feedback or principles to critique and improve outputs,
- whether AI feedback can guide behavior without relying only on direct human labels.

What they do not cover:

- whether the critique target is decision usefulness rather than harmlessness or generic quality,
- whether a verifier improves contextual discernment without increasing verbosity,
- whether no-weight verification is sufficient before any adapter or reranker.

Implication for this project:

A3 should first be treated as verifier-guided selection, not as a trained reranker. If A3 does not beat A2 in a clear, repeated way, the project should repair the scaffold or eval items before training anything.

### Preference learning and reward optimization

Relevant sources:

- [Learning to Summarize from Human Feedback](https://openai.com/research/learning-to-summarize-with-human-feedback)
- [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://arxiv.org/abs/2305.18290)
- [RewardBench: Evaluating Reward Models for Language Modeling](https://arxiv.org/abs/2403.13787)

What they measured:

- how human preference data can train reward models or policies,
- how direct preference optimization can tune a model without explicit RL reward modeling,
- how reward models can be benchmarked across preference categories.

What they do not cover:

- whether this project's preference labels are stable,
- whether personal-brain-derived labels would create drift,
- whether a trained adapter or reranker beats a no-weight baseline.

Implication for this project:

Preference learning is a later option, not the next step. The project first needs stable item labels, a miss taxonomy, retention gates, and a demonstrated failure that cannot be handled by no-weight scaffolding.

### Capability retention

Relevant sources:

- [Instruction-Following Evaluation for Large Language Models](https://arxiv.org/abs/2311.07911)
- [SWE-bench: Can Language Models Resolve Real-World GitHub Issues?](https://arxiv.org/abs/2310.06770)
- [LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code](https://arxiv.org/abs/2403.07974)
- [Berkeley Function Calling Leaderboard](https://openreview.net/pdf?id=2GmDdhBdDk)
- [tau-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains](https://arxiv.org/abs/2406.12045)

What they measured:

- instruction following under verifiable constraints,
- real repository issue resolution,
- code generation with contamination-aware task construction,
- function calling and tool-use behavior,
- agent behavior in rule-bound tool environments.

What they do not cover:

- contextual discernment itself,
- pseudo-depth in advisory answers,
- personal drift from user history.

Implication for this project:

Retention is a hard gate. If contextual-discernment prompts make coding, tool, or instruction tasks more essay-like or less executable, the intervention fails even if insight metrics improve.

## Project-Specific Gap

Existing benchmarks cover nearby slices, but they do not directly test this project-specific behavior:

```text
Given an ambiguous, under-specified decision context,
prefer the answer that identifies the governing variable,
uses the available evidence,
rejects ornamental depth,
and changes the next action without damaging operational capability.
```

That gap justifies a custom Anti-Pseudo-Depth micro-study, but only as a small validation loop first.

## Micro-Study Design Commitments

The v0 study should follow these commitments:

1. Use only public-synthetic items.
2. Compare A0, A2, and A3 before any weight update.
3. Keep candidate answers fixed for selection checks.
4. Randomize answer order for pairwise judging.
5. Hide labels such as `chosen`, `rejected`, `strong`, or `pseudo_depth`.
6. Record every miss with one primary failure code.
7. Treat label ambiguity as a data defect, not as model failure.
8. Treat judge-format failures as infrastructure defects, not research evidence.
9. Require a manual study record before changing the roadmap.
10. Stop before training unless the study identifies a repeated failure that no-weight scaffolding cannot address.

## Decision Logic

| Evidence from the 20-item study | Research decision |
|---------------------------------|-------------------|
| Labels are unclear or candidates are weak | Repair the seed set before adding more items. |
| A2 improves over A0 and A3 adds little | Continue no-weight scaffold work. |
| A3 reliably selects better answers than A2 | Run a larger selection-only candidate-pool study. |
| A3 fails mostly from judge bias or format errors | Repair judge protocol before any reranker work. |
| Retention or mode-routing failures appear | Pause target optimization and strengthen retention gates. |
| No repeated failure pattern appears | Reassess the question before scaling data. |

## What Would Make the Study Worth Scaling

The next 80 to 100 Anti-Pseudo-Depth items are justified only if the 20-item study produces all of the following:

- a passed taxonomy check,
- a passed study-readiness report,
- fewer than five label or candidate defects,
- a repeated, interpretable failure cluster,
- item-level evidence that distinguishes A0, A2, and A3,
- no critical retention or mode-routing warning.

Without those conditions, a larger dataset would likely scale noise.

## Current Next Step

Run the seed quality check, taxonomy check, and HTTP preflight before any additional data authoring:

```bash
uv run --no-sync python scripts/evals/check_eval_seed_quality.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --task-family anti_pseudo_depth \
  --min-items 20 \
  --min-failure-types 8 \
  --min-domains 8

uv run --no-sync python scripts/evals/check_eval_failure_taxonomy.py \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl

uv run --no-sync python scripts/evals/run_no_weight_http_baseline.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --run-id anti-pseudo-depth-micro-study-preflight \
  --provider hf-inference-providers \
  --generation-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --judge-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --generation-api-key-env HF_TOKEN \
  --judge-api-key-env HF_TOKEN \
  --generation-model Qwen/Qwen2.5-Coder-32B-Instruct \
  --judge-model Qwen/Qwen3-Coder-480B-A35B-Instruct \
  --preflight-only
```

This preflight requires `HF_TOKEN` or the chosen token environment variable to be present, but it does not call the provider. If the preflight passes and a provider token is available, run the same config once without `--preflight-only`, write `study-record.md`, and run `check_micro_study_record_readiness.py`.

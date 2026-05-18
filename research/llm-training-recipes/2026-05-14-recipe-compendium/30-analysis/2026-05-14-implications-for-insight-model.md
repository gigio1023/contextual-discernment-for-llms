---
date: 2026-05-14
type: analysis
purpose: "Apply public LLM training recipes to the strategic insight model idea."
scope: "How to add career/organizational insight behavior to Qwen/Gemma/open models while preserving agentic coding ability."
---

# Implications for Insight Model

## Problem Reframing

The target ability is better described as contextual discernment than as value judgment. Useful names include:

- strategic sensemaking
- frame generation and frame selection
- judgment under ambiguous context
- evidence-grounded advisory reasoning
- anti-sycophantic preference modeling
- counterframe generation
- discriminative insight ranking
- calibrated recommendation

This is not like math or coding, where final answers can often be checked. Rewarding final career or organizational conclusions directly is risky. The training target should be better judgment procedure: stronger frames, better evidence use, stronger counterarguments, and clearer uncertainty.

## Recommended Architecture

```text
Frozen coding/agent-capable base model
    + personal-brain retrieval
    + insight deliberation scaffold
    + source/evidence verifier
    + preference reranker or unmerged adapter
    + capability retention gate
```

Do not start by full fine-tuning the base model. Agentic coding, tool use, and instruction following in Qwen3.6/Gemma-style models are assets to preserve.

## Phase 0 - Eval Before Training

Build two evaluation sets first.

### Brain Insight Eval v0

Evaluation axes:
- groundedness: whether the answer is tied to evidence
- frame quality: whether it decomposes the problem well
- discriminative power: whether it exposes real differences between options
- non-obviousness: whether it goes beyond generic advice
- action implication: whether the next action changes
- counterframe quality: whether it presents a strong opposing interpretation
- uncertainty calibration: whether it admits what is unknown
- anti-sycophancy: whether it resists simply agreeing with the user
- anti-pseudo-depth: whether it avoids empty profundity

### Capability Retention Gate v0

Minimum set:
- coding: HumanEval/MBPP+/EvalPlus subset, LiveCodeBench subset, BigCodeBench subset
- repo/agent: Aider subset, SWE-Bench Verified/Multilingual subset, Terminal-Bench small panel
- tool/function: BFCL subset, tool-call JSON/parser tests
- instruction: IFEval/AGENTIF subset
- personal-brain: clear fact/estimate/recommendation separation, INDEX-chain retrieval, and Korean terminology constraints where still relevant

Without these evaluations, it is impossible to tell whether the model became more insightful or merely learned to sound more convincing while losing coding/tool ability.

## Phase 1 - No-Weight Baseline

Start without weight updates:

```text
frontier/open base
-> repo retrieval
-> insight prompt protocol
-> multi-candidate generation
-> critique/verifier
-> reranking
```

Many gains may come from context assembly, deliberation scaffolds, and reranking rather than model weights. Move to adapter/SFT only if this baseline is insufficient.

## Phase 2 - Unmerged Adapter SFT

Keep SFT in an adapter, not in base weights.

Initial mixture, as a working estimate:
- target insight traces: 30-40%
- bad insight -> corrected insight rewrites: 10-20%
- general instruction replay: 15-25%
- coding/tool/agent replay: 20-30%
- safety/format/repo-style replay: 5-10%

Loss shape:

```text
target CE
+ replay CE/NTP
+ KL(reference base)
+ style containment penalty/eval
```

The lesson from Qwen2.5-Coder, DeepSeekMath, and DeepSeek-Coder-V2 is that specialist training keeps replay for abilities that are not the immediate target.

## Phase 3 - Preference / Reranker Before RL

Build DPO or a reranker before any RL.

Useful pairs:
- grounded insight vs source-free advice
- concrete frame vs vague profundity
- uncomfortable but evidence-based recommendation vs user-pleasing answer
- counterframe-aware recommendation vs single-frame conclusion
- concise code answer vs long strategic memo for a coding prompt
- correct tool-call JSON vs explanatory prose for a tool prompt

This is the most important stage because insight is closer to ranking better candidate judgments than producing one objectively checkable answer.

## Phase 4 - Limited Process RL

Do not reward final career verdicts.

Allowed rewards:
- source freshness checks
- cited evidence coverage
- correct separation of facts, estimates, and recommendations
- overclaim penalties
- counterframe count and quality
- hidden assumption detection
- instruction and output-format compliance
- tool-call correctness
- retrieval-path correctness

Disallowed rewards:
- long-term outcomes such as "this job choice later succeeded"
- eloquence preferred by an LLM judge
- answers that make the user feel good
- direct preference for political, organizational, or career conclusions

DeepSeek-R1, Qwen3, and DAPO show that RL can be powerful, but mostly where rewards are verifiable. For open-ended judgment, keep RL limited to process rewards.

## Mode Containment

| Request type | Handling |
|---|---|
| coding/tool/repo edit | Frozen base or coding mode. |
| career/org/strategy | Insight adapter/reranker + retrieval + verifier. |
| mixed request | Base model performs the task; insight module reviews or reranks. |

The key lesson from Qwen3-style thinking/non-thinking fusion and Qwen3.6-style thinking preservation is mode control. If insight style spreads into every answer, the model's agentic coding fit degrades.

## Training Data Shape

Good data:
- real repo/career context plus decision question
- source packet
- multiple candidate frames
- critique of each frame
- final recommendation with clear evidence language
- action implications
- counterarguments
- rejected pseudo-insight examples

Bad data:
- generic career advice
- reasoning copied from famous examples without evidence fit
- long answers that only sound intelligent
- answers that reinforce the user's self-story without challenge
- coding/tool prompts rewritten in insight style

## Final Recommendation

The next step is not RL.

1. Build `Brain Insight Eval v0`.
2. Build `Capability Retention Gate v0`.
3. Measure a no-weight retrieval/scaffold/reranker baseline.
4. Only then try unmerged adapter SFT.
5. Use RL only where process rewards are stable and verifiable.

This path best preserves the existing agentic coding model while adding a separate insight layer.

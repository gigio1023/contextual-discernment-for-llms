---
date: 2026-05-14
type: synthesis
scope: "adding strategic insight while preserving agentic coding and instruction-following capability"
---

# Final Memo - Preserve Capabilities While Adding Insight

## Verdict

The central answer is simple: do not retrain the whole model first. Add strategic insight as a separate mode if the project wants to preserve existing capability.

The best first architecture is:

```text
Frozen agentic coding-capable base
+ personal-brain retrieval
+ insight deliberation scaffold
+ verifier
+ preference-tuned reranker or unmerged adapter
```

Applying RL directly to `Qwen/Qwen3.6-*` or `Gemma 4` for organizational or career insight is risky. The agentic coding, tool use, and thinking-preservation strengths of Qwen3.6 are assets to protect, not behavior to overwrite.

## Why Plain Fine-Tuning Is Not Enough

The literature as of 2026-05 is mixed rather than simple. SFT, DPO, and RL can add capability when used well, but they can also destabilize existing behavior.

LoRA is not a safety guarantee. [The Effectiveness of Approximate Regularized Replay](https://arxiv.org/abs/2512.22337) reports that LoRA SFT can degrade capabilities even with small data and few steps, and that KL penalty plus replay can help preserve capability. [LoRA vs Full Fine-tuning](https://arxiv.org/abs/2410.21228) reports that LoRA can create weight-space changes associated with forgetting.

RLHF-style methods also carry alignment-tax risk. [Mitigating the Alignment Tax of RLHF](https://arxiv.org/abs/2309.06256) reports that RLHF can produce pretrained ability forgetting. [Mapping Post-Training Forgetting](https://arxiv.org/abs/2510.17776) argues for tracking 1->0 item transitions rather than relying only on averages.

The operational conclusion is that "train carefully" is not enough. The base should be preserved, adapters should stay isolated, and retention gates should be hard constraints.

## Recommended Training Plan

### 1. Build a no-training baseline first

Measure a `frontier/base model + repo retrieval + insight protocol + verifier` system before any weight update. Many problems may be context assembly, deliberation, or reranking problems rather than training problems.

### 2. Build Brain Insight Eval v0

Create a case set that distinguishes real insight from pseudo-insight.

Core axes:

- groundedness
- frame quality
- non-obviousness
- discriminative power
- action implication
- counterframe quality
- anti-pseudo-depth
- anti-sycophancy

### 3. Use unmerged-adapter SFT

Keep base weights frozen and train only an `insight-sft` adapter.

A reasonable initial mixture is target sensemaking at 30-50%, general instruction following at 20-30%, coding/tool/agent retention at 20-30%, and safety/format retention at 5-10%.

The loss should be closer to `target CE + replay CE/NTP + KL(reference)` than plain cross-entropy.

### 4. Prefer DPO or a reranker before RL

Before RL, build preference tuning or a separate reranker. The pair data should include not only "good insight versus bad insight" but also style-containment examples, such as "for coding prompts, concise correct code beats strategic memo prose."

### 5. Use RL only for process rewards

If GRPO/PPO is used, do not reward final verdicts.

Acceptable reward targets:

- source freshness
- evidence-overclaim penalty
- counterframe generation
- anti-pseudo-depth
- uncertainty calibration
- natural evidence separation
- tool/coding/instruction retention gates

## Retention Gates

Existing capability preservation should be checked at every checkpoint, not only at release time.

| Cadence | Evaluation |
| --- | --- |
| every checkpoint | EvalPlus subset, IFEval/AGENTIF subset, BFCL subset, project instruction eval, Brain Insight Eval subset |
| nightly | BigCodeBench-Hard subset, recent LiveCodeBench window, Aider Polyglot subset, tau-bench small, 10-15 Terminal-Bench tasks |
| release | Aider Polyglot full, broader/full BFCL, Terminal-Bench panel, SWE-Bench/SWE-Bench Pro public subset, WebArena/OSWorld small panel, hidden Brain Insight Eval |

Per-item 1->0 regressions must be reviewed alongside averages. A coding, API, tool, or instruction item that was correct before training and breaks afterward should not be hidden by aggregate score movement.

## Architecture Decision

The default operating policy should be:

- coding/tool/repo-edit requests: frozen base or coding-optimized mode
- career/org/strategy insight requests: sensemaking adapter plus retrieval and verifier
- mixed requests: base model performs the task, then the insight adapter reviews or reranks in a separate step

This prevents strategic insight style from leaking into every answer.

## What Not To Do

- Do not start by full fine-tuning `Qwen/Qwen3.6-27B` or `Qwen/Qwen3.6-35B-A3B`.
- Do not run GRPO with a single insight reward.
- Do not use the same LLM judge as both reward model and final evaluator.
- Do not merge adapters before the retention gate passes.
- Do not claim capability retention from public benchmark averages alone.
- Do not put preference examples into the dataset that reward strategic memo prose for coding or tool prompts.

## Bottom Line

The practical rule is:

> Keep the base model intact. Add insight through adapters, rerankers, and scaffolds. Use replay, KL, and item-level retention gates as hard constraints in the training loop.

The next step is not RL. The next step is to build `Brain Insight Eval v0` and `Capability Retention Gate v0`. Without both, the project cannot tell whether the model became more discerning or merely learned to sound more insightful while trading away coding, tool-use, or instruction-following behavior.

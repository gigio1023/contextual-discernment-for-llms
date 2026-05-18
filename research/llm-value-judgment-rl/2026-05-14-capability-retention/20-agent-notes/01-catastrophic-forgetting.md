---
date: 2026-05-14
type: agent-note
lane: A
scope: "catastrophic forgetting and capability retention in SFT/continued post-training"
model: "gpt-5.5 xhigh subagent"
---

# Lane A - Catastrophic Forgetting and Retention

## Verdict

If the goal is to add abductive sensemaking or strategic insight while preserving coding, agentic coding, and instruction following, the first experiment should not be full fine-tuning. It should use a separable LoRA or QLoRA adapter, retention replay, KL anchoring, and item-level evaluation gates.

LoRA lowers operational risk, but it does not prove that capabilities are preserved. Model merging is also a secondary experiment, not a retention guarantee.

## Key Findings

Catastrophic forgetting is observed in LLM continual instruction tuning. [An Empirical Study of Catastrophic Forgetting in LLMs](https://arxiv.org/abs/2308.08747) reports forgetting in domain knowledge, reasoning, and reading comprehension for 1B-7B LLMs, and finds that general instruction tuning can reduce later forgetting.

LoRA can damage less than full fine-tuning, but "less damaging" is not the same as safe. [LoRA vs Full Fine-tuning](https://arxiv.org/abs/2410.21228) reports that LoRA can create intruder dimensions associated with worse pretraining-distribution modeling and forgetting. Adapters should not be merged without evaluation.

The most practical mitigation stack is replay or mix-in data plus KL regularization. [The Effectiveness of Approximate Regularized Replay](https://arxiv.org/abs/2512.22337) reports that LoRA SFT can degrade capabilities in Qwen instruction-tuned models even with small datasets and few steps. The same work reports that KL to the initial model and pretraining-like next-token replay help preserve general knowledge.

When the original instruction data is unavailable, synthetic rehearsal becomes a practical option. [Improved SFT to Mitigate Catastrophic Forgetting](https://arxiv.org/abs/2506.09428) proposes reconstructing the base model's instruction distribution, screening synthetic general-purpose data with multiple models, and mixing that data with the target set.

EWC and importance-regularization methods matter conceptually, but they are not the first implementation path here. The first version should use replay, KL, adapter isolation, and early stopping before adding heavier regularization methods.

## Actionable Recipe

1. Keep the original instruct or coding model as the frozen base.
2. Train the `sensemaking` behavior only in an unmerged adapter.
3. Use a loss closer to `target CE + replay CE/NTP + KL(reference)` than plain cross-entropy.
4. Include code, tool calling, strict instruction following, concise answers, and refusal-boundary examples in the replay mix.
5. A reasonable starting mixture is target abductive/sensemaking traces at 30-50%, general instruction following at 20-30%, coding/agent/tool-use retention at 20-30%, and safety/refusal/format retention at 5-10%.
6. A reasonable first LoRA grid is `r=8/16/32`, `alpha=2r`, and learning rate `5e-5` to `2e-4`, starting with one epoch.
7. Save checkpoints frequently and stop when target gain stalls while retention drops.
8. Merge adapters only after the release retention suite passes.

## Failure Modes

- The "strategic memo" style spreads into unrelated answers.
- Coding answers start adding abductive framing, increasing latency and reducing correctness.
- Tool-call JSON, concise instructions, or refusal boundaries get displaced by target-domain prose.
- Benchmark averages stay stable while specific API, coding, or tool-use items regress from correct to incorrect.
- Merging a LoRA adapter makes rollback harder than necessary.

## Implication

The project should treat strategic insight as a mode before trying to bake it into the base model. Coding and agentic coding should continue to use the base instruct model. The sensemaking adapter should only be active in human, organizational, or strategic contexts where it helps.

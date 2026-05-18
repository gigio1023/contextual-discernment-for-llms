---
date: 2026-05-14
type: agent-note
lane: E
scope: "architecture alternatives to full model training"
model: "gpt-5.5 xhigh subagent"
---

# Lane E - Architecture Critique

## Verdict

Full model training is not the right first architecture for this goal. To preserve agentic coding while adding strategic insight, the project should avoid large weight updates and start with:

```text
Frozen agentic coding base
+ personal-brain retrieval / case base / dated source of truth
+ deliberation scaffold: frames -> counterframes -> action implications
-> N candidate insight memos
-> post-hoc verifier: evidence, freshness, overclaim, sycophancy, evidence discipline
-> preference-tuned reranker / small insight adapter
-> final memo
```

The core idea is to keep coding, tool use, and verification behavior in the base model, then attach strategic insight as an external judgment layer.

## Options

| Option | Assessment |
| --- | --- |
| full model training | Last resort. Capability regression, evaluation leakage, and retraining cost are too high for the first milestone. |
| separate insight adapter | Good second step. Base weights stay frozen, and the trainable component is easy to disable or roll back. |
| router/MoE adapter | Too early. It needs a stable task taxonomy and routing evaluation; bad routing can damage coding tasks. |
| frozen base + RAG + reranker | First priority. Knowledge, personal context, and current documents are better handled through retrieval and context construction than through weights. |
| post-hoc verifier | Required. The project needs a way to catch pseudo-insight, unsupported claims, and sycophancy before optimizing a generator. |
| deliberation scaffold | Immediately useful. Generating frames, counterframes, and action implications targets the insight behavior directly. |
| distillation | Useful later for latency and cost reduction. Without stable traces and evaluations, it compresses teacher bias. |
| preference-tuned reranker | The most realistic training target. It can learn from good insight versus plausible pseudo-insight pairs. |
| multi-agent composition | Useful for high-value or broad research, but too expensive to make the default first architecture. |

## Why Full Training Is Weak Here

The first problem is capability preservation. The model must keep coding, tool use, repository navigation, and test-based verification. Full fine-tuning or RL can acquire an insight style while destabilizing those behaviors.

The second problem is data. Strategic insight does not have closed-form unit tests. Early datasets such as 30-50 `Brain Insight Eval` cases and 100-300 pairwise labels can support a reranker or adapter experiment, but they are too thin for full model training.

The third problem is evaluation leakage. Personal repository cases can resemble one another and reuse the same decision principles. Training the whole model on those cases makes holdout contamination harder to interpret. A verifier or reranker is easier to evaluate with time splits, adversarial traps, and blind pairwise review.

## Recommended Order

1. Build `Brain Insight Eval v0` with cases for frame quality, non-obviousness, action implication, anti-pseudo-depth, and evidence discipline.
2. Run a no-training baseline: frozen base plus personal-brain retrieval, deliberation scaffold, and verifier.
3. Train a preference reranker on chosen/rejected insight pairs.
4. Add a separate insight adapter only if generation quality remains insufficient.
5. Use distillation later, after the workflow is stable, to reduce latency or cost.
6. Consider full training or RL only when the verifier and hidden holdout are strong and repeated failures remain unsolved by scaffold, retrieval, reranking, or adapters.

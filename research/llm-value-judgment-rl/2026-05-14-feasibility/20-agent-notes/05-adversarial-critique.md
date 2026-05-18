---
date: 2026-05-14
agent: "GPT-5.5 xhigh native subagent"
lane: "E - adversarial critique"
type: research-note
---

# Lane E - Adversarial Critique

## Conclusion

The broad goal of training an open model with RL to outperform GPT-5.5 or Claude Opus 4.7 on personal career, politics, or role-fit judgment is poorly aimed. RL is more promising as a narrow preference predictor, auditor, or reranker than as a generator of personal judgment.

Within this repo, the important work is already procedural: separating resume fit from career value, using implementation ownership / evaluation-loop ownership / product-system outcome as gates, and checking evidence fit.

## Strongest Pro Case

- RLHF/InstructGPT shows that post-training can matter more than base-model size for human preference. OpenAI reports that 1.3B InstructGPT was preferred to 175B GPT-3 in human evaluation. [InstructGPT](https://arxiv.org/abs/2203.02155)
- Personalized alignment is a real research direction. A 2025 survey covers training-time, inference-time, and user-modeling approaches. [Survey](https://arxiv.org/abs/2504.07070)
- Reward factorization work reports inferring user-specific reward from roughly 10 user responses and a 67% human-eval win rate over default GPT-4o. [Reward Factorization](https://arxiv.org/abs/2503.06358)
- The user's judgment axes recur: ownership, evaluation loop, organizational risk, relationship risk, evidence fit, and career recovery. A preference model can learn which analysis better follows these principles.
- A pairwise preference model that detects violations of the user's decision-log principles could be more consistent than a general frontier model on that narrow task.

## Strongest Con Case

- DeepSeek-R1, the strongest RL success reference, depends on verifiable math/code reasoning. The Nature paper notes broader writing/open-domain QA limitations. [DeepSeek-R1](https://www.nature.com/articles/s41586-025-09422-z)
- Career judgment rewards are delayed, confounded, and counterfactual. "What if I had applied?" or "Would that organization have been politically safe?" is not a clean reward signal.
- RLHF and preference optimization can reward-hack outside the fixed preference distribution. [Mitigating Preference Hacking](https://arxiv.org/abs/2503.06810)
- The largest risk is optimizing familiar, pleasing answers rather than better judgment. That can reinforce sycophancy, overgeneralized past injuries, and avoidance biases around companies or people.

## Category Errors

- **Judgment quality vs preference match**: the answer the user likes is not necessarily the answer that supports a better decision.
- **RL vs retrieval**: company politics, JD reliability, and relationship risk are often retrieval and freshness problems, not weight-update problems.
- **Model vs procedure**: this repo's good judgments come from evidence fit, value gates, and procedural discipline more than hidden model disposition.
- **Single score vs multi-axis judgment**: "better than GPT-5.5" is not one score. Role fit, company value, ownership, process cost, and relationship risk must be evaluated separately.
- **Personal values vs situational constraints**: even stable values interact with changing constraints such as spouse contracts, European runway, emotional state, and cash flow.

## Better Narrower Formulation

The better question is:

> Can a frontier model plus repo retrieval and a decision protocol be audited by an open model or small preference model that catches analyses that violate my prior decision-log principles?

That is plausible. The open model is better used as:

- candidate-answer reranker
- personal-principle violation detector
- follow-up question selector
- case-base retriever
- role-apply sanity-pass checker

## Better Design

1. **Build the case base first.** Structure prior application decisions, relationship-risk gates, NAVER ownership gaps, and repeated-posting risks.
2. **Use retrieval and context engineering.** Treat the work as selecting the minimum high-signal context, with just-in-time retrieval and compaction. [Anthropic context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
3. **Create a personal constitution.** Encode principles such as "do not overtrust AI-agent labels," "separate resume fit from career value," and "relationship risk is a gate, not a small weight." Constitutional AI is the relevant precedent. [Constitutional AI](https://arxiv.org/abs/2212.08073)
4. **Collect pairwise preference data.** Ask which analysis is better and why. DPO is the simpler first optimization method. [DPO](https://arxiv.org/abs/2305.18290)
5. **Use active learning.** Ask the user for labels on uncertain or high-value cases instead of collecting labels blindly.

## Recommended Experiment Path

1. Create a benchmark set of 30-50 past career decisions, separating inputs, JDs, context, final verdict, decisive fault line, and later-known outcome.
2. Compare vanilla frontier model, repo retrieval + role-apply protocol, and open model + retrieval under blind review.
3. Measure decisive-fault-line recall, ownership-gap detection, hype resistance, evidence citation, unsafe inference count, and useful follow-up questions, not verdict agreement.
4. Prototype without training: retrieval + case base + personal constitution + adversarial audit.
5. Collect roughly 100-300 pairwise labels and test a small reranker or LoRA/DPO model.
6. Leave RL for last, after clear rewards and holdout evaluation exist.

Success should mean that the system catches frontier-model failures against the repo context and user principles more often, not that an open model becomes generally smarter than a frontier model.

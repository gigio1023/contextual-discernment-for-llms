---
date: 2026-05-14
agent: "GPT-5.5 xhigh native subagent"
lane: "A - fundamentals"
type: research-note
---

# Lane A - RLHF/PRM Fundamentals

## Core Conclusion

There is a plausible path, but not by directly rewarding "good value judgment." The realistic path is to decompose good judgment into smaller behaviors that can be evaluated: evidence retrieval, uncertainty handling, counterframe generation, overclaim control, and tool/instruction correctness.

RL has its strongest evidence in domains with verifiable answers, such as math, coding, and scientific reasoning. Career decisions, organizational positioning, and high-context subjective judgment do not have stable ground-truth labels. For this project, `RLHF/RLAIF + rubric reward + process reward + verifier` is a better frame than pure RLVR.

For Qwen/Gemma-style open models, the safer sequence is `SFT or distillation -> DPO/KTO-style preference optimization -> limited RL`. Build good judgment examples and evaluation criteria first. RL should only make the model follow those criteria more consistently.

## Key Sources

| Source | Date | Core point | Reliability |
|---|---:|---|---|
| [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155) | 2022-03-04 | InstructGPT formalizes SFT -> reward model -> PPO-style RLHF. | OpenAI primary paper; classic baseline, with limited operational detail. |
| [Constitutional AI](https://arxiv.org/abs/2212.08073) | 2022-12-15 | RLAIF using written principles, AI critique, and AI preferences. | Anthropic primary paper; important precedent for principle-based feedback. |
| [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) | 2023-05-29 | Directly optimizes chosen/rejected pairs without a separate reward model or PPO. | Widely reproduced preference-optimization baseline. |
| [Training Verifiers to Solve Math Word Problems](https://arxiv.org/abs/2110.14168) | 2021-10-27 | Generate multiple answers and use an outcome verifier to select. | Strong in verifiable domains such as math. |
| [Solving math word problems with process- and outcome-based feedback](https://arxiv.org/abs/2211.14275) | 2022-11-25 | Outcome feedback improves final correctness; process feedback helps locate reasoning errors. | Early DeepMind reference for process/outcome tradeoffs. |
| [Let's Verify Step by Step](https://arxiv.org/abs/2305.20050) | 2023-05-31 | PRM800K shows step-level rewards can outperform outcome supervision on MATH. | Strong evidence, but human step labels are expensive. |
| [Rewarding Progress](https://arxiv.org/abs/2410.08146) | 2024-10-10 | Process rewards should measure whether a step increases the probability of success. | ICLR 2025; useful for PRM design. |
| [Qwen2.5-Math Technical Report](https://arxiv.org/abs/2409.12122) | 2024-09-18 | Combines RM, SFT, RL, and self-improvement. | Major open-model math reference. |
| [The Lessons of Developing Process Reward Models in Mathematical Reasoning](https://arxiv.org/abs/2501.07301) | 2025-01-13; v2 2025-06-05 | Shows limits of MC-based PRM labeling, LLM judges, human annotation, and BoN evaluation bias. | Strong source on PRM failure modes. |
| [DeepSeek-R1](https://arxiv.org/abs/2501.12948) | 2025-01-22; v2 2026-01-04 | Large-scale RL with rule-based accuracy and format rewards induces reasoning behavior. | Strong but not fully reproducible. |
| [Does RL Really Incentivize Reasoning Capacity Beyond the Base Model?](https://arxiv.org/abs/2504.13837) | 2025-04-18; v5 2025-11-24 | RLVR may improve pass@1 by sampling existing base-model paths rather than creating new reasoning capacity. | Important counterpoint. |
| [Rubrics as Rewards](https://arxiv.org/abs/2507.17746) | 2025-07-23; v2 2025-10-03 | Uses rubric rewards for answerless medical/scientific judgment. | Directly relevant but still preprint-stage. |
| [From Verifiable Dot to Reward Chain](https://arxiv.org/abs/2601.18533) | 2026-01-26 | Decomposes open-ended generation into reward chains for content/style. | ICLR 2026; relevant to reward decomposition. |
| [Outcome Rewards Do Not Guarantee Verifiable or Causally Important Reasoning](https://arxiv.org/abs/2604.22074) | 2026-04-23 | RLVR can raise accuracy without making reasoning tokens causally important. | Very recent; needs replication but highlights a serious risk. |

## Technical Structure

RLHF does not train "value" directly. It shifts token probabilities toward outputs that a reward model scores highly. DPO/KTO-style methods remove the explicit reward model and instead increase the relative likelihood of preferred answers.

There are four relevant reward types:

1. **Outcome reward**: final correctness, test pass, or human preference. Strong for math/code, but sparse and vulnerable to bad reasoning that reaches the right answer.
2. **Process reward**: scores intermediate reasoning steps. Better credit assignment, but expensive to label and vulnerable to reward hacking.
3. **Preference/rubric reward**: evaluates "better memo," "safer advice," or "better-grounded judgment." Necessary for subjective judgment, but evaluator bias and rubric drift matter.
4. **Verifier/tool reward**: checks computation, tests, citation consistency, policy constraints, or source grounding. It covers only part of complex judgment but is the safest reward class.

Process rewards work when intermediate steps can be independently evaluated: first math error, test failure, citation/source match, fact-vs-recommendation separation, and tool-call validity. They fail when "good-looking reasoning" diverges from actual judgment quality.

## Project Implications

Career and organizational judgment should not reward the final choice directly. Rewardable units should include:

- whether relevant documents were retrieved
- whether facts, estimates, and recommendations were separated
- whether user constraints and long-term goals were represented
- whether opposing options and failure modes were handled fairly
- whether uncertainty and verification needs were explicit
- whether the conclusion led to a practical next step

The realistic open-model path is:

1. Create good and bad decision-memo pairs.
2. Use SFT to learn format and baseline procedure.
3. Use DPO/KTO to learn pairwise preferences.
4. Use a separate judge/verifier for rubric and process checks.
5. Add GRPO/PPO-style RL only if the reward is stable on held-out cases.

The first likely improvements are procedural: better document search, evidence consistency, option comparison, risk decomposition, and uncertainty language. Those improvements may still raise subjective judgment quality, but they are not the same as training a model to know the right life decision.

## Remaining Uncertainty

- It is not yet strongly proven that RL beats SFT+DPO for subjective judgment.
- A reward model may not separate long-term user values from short-term preferences.
- Process reward can improve written reasoning without proving that the reasoning is causally used internally.
- Qwen-family RLVR results need contamination checks and cross-family replication.
- Career outcomes arrive months or years later and lack counterfactuals, making outcome rewards noisy.
- The main bottleneck is reward and evaluation design, not the RL algorithm. A shallow reward creates a model that satisfies shallow criteria more skillfully.

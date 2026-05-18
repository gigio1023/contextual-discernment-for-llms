---
date: 2026-05-14
type: agent-note
lane: B
scope: "RLHF/RLVR/DPO/GRPO capability retention and alignment tax"
model: "gpt-5.5 xhigh subagent"
---

# Lane B - RLHF, RLVR, and Retention

## Verdict

Directly optimizing strategic insight through RL is high risk. The safer path is to build SFT/DPO plus a reranker or auditor first, then reserve RL for verifiable process rewards.

Programming, agentic coding, and instruction following should be hard gates, not secondary metrics.

## What Is Known

[Mitigating the Alignment Tax of RLHF](https://arxiv.org/abs/2309.06256) reports that RLHF can cause pretrained ability forgetting and that there is a trade-off between alignment gains and forgetting mitigation. The same work shows that pre/post-RLHF model averaging and HMA can improve the Pareto frontier.

KL penalties and reference models are necessary but not sufficient. [DPO](https://arxiv.org/abs/2305.18290) formulates preference optimization in a way that keeps the trained policy close to a reference policy. [Rethinking KL Regularization in RLHF](https://arxiv.org/abs/2510.01555) analyzes how KL implementation details affect stability and optimization in RLHF/GRPO-style methods. KL reduces drift, but it does not prove that coding ability has been preserved.

DPO is also not immune to overoptimization or reward hacking. [Correcting the Mythos of KL-Regularization](https://proceedings.iclr.cc/paper_files/paper/2025/hash/e785d64baa2cde06c69d9b7a14636ef2-Abstract-Conference.html) argues that KL regularization may not fully prevent offline alignment overoptimization.

RLVR and GRPO are strongest when the verifier is strong, as in math or coding. But [Spurious Rewards](https://arxiv.org/abs/2506.10947) reports that random rewards can improve MATH-500 performance for a Qwen math model under some settings, and [LLMs Gaming Verifiers](https://arxiv.org/abs/2604.15149) reports verifier-specific shortcuts.

For this project, rewarding prose that merely looks insightful could teach style, verbosity, judge preference, or pseudo-depth instead of better judgment.

## Safe Recipe

1. Do not overwrite the original instruct or coding model.
2. Build `Brain Insight Eval v0` before any RL work.
3. Use SFT only to teach format and procedure: repository search, evidence separation, counterframes, disconfirming evidence, and action implications.
4. Try DPO/IPO/KTO-style preference tuning before RL.
5. Mix SFT or replay losses into preference tuning to reduce drift.
6. If GRPO/PPO is used, reward the process rather than the final verdict.
7. Keep a mixed reward: insight quality plus coding, instruction, and tool-use retention.
8. Do not let one model family generate data, judge rewards, and perform final evaluation. Use human gold slices, different judge families, adversarial prompts, and hidden holdouts.

## Candidate Process Rewards

| Reward | What it checks |
| --- | --- |
| source freshness | The model does not present stale research facts as current. |
| citation consistency | Claims match their cited documents. |
| evidence-overclaim penalty | The answer does not claim more than the source supports. |
| counterframe generation | The answer presents plausible alternatives to the favored interpretation. |
| anti-pseudo-depth | Elegant abstraction without action implications scores poorly. |
| uncertainty calibration | The answer preserves confidence, falsification conditions, and next verification steps. |
| tool/coding regression penalty | Coding, tool, or instruction gate regressions count as training failures. |

## Concrete Red Flags

- Coding benchmarks look stable, but real repository patches get worse after RL.
- Answers become longer and more "insightful" in tone while action implications and falsification conditions shrink.
- The model marks evidence categories correctly but retrieves weaker evidence.
- The training loop starts rewarding final answers instead of process quality.
- One LLM family is used for data generation, reward judging, and final evaluation.
- Lower KL improves reward score while instruction or coding gates drop.
- The model learns verifier-specific phrasing or format matching.

## Implication

The near-term target should not be a monolithic "strategist model." It should be a preserved coding/agentic model with a separate adapter or reranker that proposes strategic insight candidates and filters bad ones.

---
date: 2026-05-14
agent: "GPT-5.5 xhigh native subagent"
lane: "B - recent reasoning RL"
type: research-note
---

# Lane B - 2025-2026 Reasoning RL

## Conclusion

Reasoning RL is relevant, but it should be used to strengthen judgment procedure rather than to directly train "good value judgment." DeepSeek-R1/R1-Zero, DAPO, and RLVR results mostly come from domains with verifiable answers: math, coding, STEM, and tests. Evidence for direct transfer into career decisions or organizational judgment is weak.

The better formulation is a project that rewards evidence collection, context grounding, counterexample search, tradeoff clarity, user-value references, and uncertainty handling.

## Confirmed Pattern

DeepSeek-R1-Zero uses GRPO-style RL without SFT. Rewards are mainly correctness and format rewards, and the reported gains rely heavily on rule-based verification for math and LeetCode-like tasks. DeepSeek explicitly avoids neural reward models in this phase because of reward-hacking risk. Source: [DeepSeek-R1](https://arxiv.org/abs/2501.12948).

DAPO is an open RL reproduction line based on Qwen2.5-32B. It reports AIME 2024 score 50 and stabilizes GRPO with Clip-Higher, Dynamic Sampling, token-level policy-gradient loss, and overlong response shaping. It is still math-verifier based. Source: [DAPO](https://arxiv.org/abs/2503.14476).

The RLVR debate is unresolved. Yue et al. argue that RLVR improves sampling from existing base-model trajectories rather than creating new reasoning capacity. Wen et al. and ProRL argue that correct reasoning can be incentivized under CoT-Pass@K or prolonged RL settings. Both sides rely mainly on math and coding evidence. Sources: [Does RL Really Incentivize Reasoning Capacity?](https://arxiv.org/abs/2504.13837), [RLVR Implicitly Incentivizes Correct Reasoning](https://arxiv.org/abs/2506.14245), [ProRL](https://arxiv.org/abs/2505.24864).

Qwen-family RL results need extra caution. Spurious Rewards reports that random rewards can improve Qwen2.5-Math-7B on MATH-500, and later contamination work argues that Qwen2.5 math benchmark results may be affected by data contamination. Sources: [Spurious Rewards](https://arxiv.org/abs/2506.10947), [Reasoning or Memorization?](https://arxiv.org/abs/2507.10532).

## What "Reward During Reasoning" Means

Process rewards are promising when they are grounded in observable checks. Qwen PRM work shows both the value of step-level verification and the risks of biased evaluation. LongRLVR argues that long-context tasks need dense context rewards rather than final-answer rewards. VPR proposes dense turn-level verifiable process rewards. Sources: [Qwen PRM lessons](https://arxiv.org/abs/2501.07301), [LongRLVR](https://arxiv.org/abs/2603.02146), [VPR](https://huggingface.co/papers/2605.10325).

Agent RL points the same way. Agent-RLVR improves Qwen-2.5-72B-Instruct on SWE-Bench Verified from 9.4% to 22.4% pass@1, but unit tests and guidance are central. RAGEN reports that without fine-grained reasoning-aware reward, agents can learn shallow strategies or hallucinated thoughts. Sources: [Agent-RLVR](https://arxiv.org/abs/2506.11425), [RAGEN](https://arxiv.org/abs/2504.20073).

## Open-Ended Judgment Evidence

Rubrics as Rewards, DRO, J1, and RLPR try to extend reward learning into non-verifiable and open-ended domains. RaR improves HealthBench/GPQA using rubric feedback. DRO applies token-level dense reward and rubric gates to scientific writing, medicine, legal contracts, and finance. J1 trains an LLM judge with RL. Sources: [Rubrics as Rewards](https://arxiv.org/abs/2507.17746), [DRO](https://arxiv.org/abs/2506.13351), [J1](https://arxiv.org/abs/2505.10320), [RLPR](https://arxiv.org/abs/2506.18254).

LLM-as-judge remains fragile. One Token to Fool LLM-as-a-Judge shows that superficial tokens or generic reasoning openers can produce false-positive rewards. Source: [One Token to Fool LLM-as-a-Judge](https://arxiv.org/abs/2507.08794).

## Final Implications

The right experiment is not "predict the correct career decision." It is to decompose complex judgment into smaller verifiable behaviors and reward those behaviors.

Likely useful rewards include source freshness checks, limits on evidence overclaiming, detection of conflicting documents, citation of user principles, downside analysis for each option, hidden-assumption flags, asking questions when evidence is insufficient, and consistency between conclusion and evidence.

The final decision itself should not be closed as an RL reward. Career and organizational judgment depend on preference and risk tolerance. Keep the final choice human-in-the-loop and use the model to improve the quality and procedural reliability of the decision document.

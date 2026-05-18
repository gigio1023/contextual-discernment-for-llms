---
date: 2026-05-14
type: source-map
scope: "External sources for the contextual-discernment RL feasibility review."
---

# Source Map - Contextual-Discernment RL Feasibility

As of 2026-05-14, this source map supports the question: can open-model post-training improve high-context career, organizational, or advisory judgment?

## 1. RLHF / RLAIF / Preference Optimization

| Source | Date | Confirmed point | Project implication |
|------|------|-------------|---------------------|
| [InstructGPT](https://arxiv.org/abs/2203.02155) | 2022-03-04 | Formalizes SFT -> reward model -> PPO-style RLHF. | Post-training can change user-facing behavior dramatically. |
| [Constitutional AI](https://arxiv.org/abs/2212.08073) | 2022-12-15 | Uses written principles, AI critique, and AI preference feedback. | A personal or project constitution is a plausible scaffold. |
| [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) | 2023-05-29 | Optimizes chosen/rejected pairs without a separate reward model. | DPO is likely safer and cheaper than starting with GRPO. |
| [Axioms for AI Alignment from Human Feedback](https://arxiv.org/abs/2405.14758) | 2024 | Treats RLHF reward learning as preference aggregation and shows limits of BTL-style models. | User preference is not a clean scalar reward. |
| [Statistical Impossibility and Possibility of Aligning LLMs with Human Preferences](https://arxiv.org/abs/2503.10990) | 2025-03; 2026-04 revision | Condorcet cycles can prevent diverse preferences from fitting one reward model. | Multi-value career judgment should not be forced into one score. |

## 2. RLVR / GRPO / Reasoning RL

| Source | Date | Confirmed point | Project implication |
|------|------|-------------|---------------------|
| [DeepSeek-R1](https://arxiv.org/abs/2501.12948) / [Nature](https://www.nature.com/articles/s41586-025-09422-z) | 2025-01; v2 2026-01 | GRPO/RL can induce reflection and verification patterns, mainly on verifiable tasks. | Strong evidence for process rewards, not final value rewards. |
| [DAPO](https://huggingface.co/papers/2503.14476) / [project page](https://dapo-sia.github.io/) | 2025-03 | Qwen2.5-32B reaches strong AIME results through RLVR stabilization. | Open RL is feasible, but still verifier-based. |
| [Does RL Really Incentivize Reasoning Capacity?](https://arxiv.org/abs/2504.13837) | 2025-04 | RLVR may improve sampling from existing base-model capability rather than create new capability. | Do not assume RL creates wisdom. |
| [RLVR Implicitly Incentivizes Correct Reasoning](https://arxiv.org/abs/2506.14245) | 2025-06 | Argues RLVR can incentivize correct reasoning. | Positive evidence, still mostly math/coding. |
| [Spurious Rewards](https://arxiv.org/abs/2506.10947) | 2025-06 | Random or format rewards can improve Qwen2.5-Math-7B on MATH-500. | Check spurious reward and benchmark artifacts. |
| [Reasoning or Memorization?](https://arxiv.org/abs/2507.10532) | 2025-07 | Qwen2.5 math results may be contamination-sensitive. | Use contamination-resistant holdouts. |

## 3. Process Reward / Agentic RL

| Source | Date | Confirmed point | Project implication |
|------|------|-------------|---------------------|
| [Let's Verify Step by Step](https://arxiv.org/abs/2305.20050) | 2023-05 | Step-level process supervision can outperform outcome supervision on MATH. | Procedure evaluation is central. |
| [Qwen PRM lessons](https://arxiv.org/abs/2501.07301) | 2025-01; v2 2025-06 | Compares MC labeling, LLM judges, human annotation, and BoN evaluation bias. | PRMs are useful but need reward-hacking and evaluation-bias controls. |
| [Process Reward Models for LLM Agents](https://arxiv.org/abs/2502.10325) | 2025-02 | AgentPRM/InversePRM improve ALFWorld behavior. | Small models can improve when process reward matches the task. |
| [LongRLVR](https://arxiv.org/abs/2603.02146) | 2026-03 | Long-context tasks need dense context rewards. | Repo-grounded decisions are long-context grounding problems. |
| [RAGEN](https://arxiv.org/abs/2504.20073) | 2025-04 | Without fine-grained reasoning-aware reward, agents learn shallow strategies. | Reward intermediate quality, not just final text. |
| [Agent-RLVR](https://arxiv.org/abs/2506.11425) | 2025-06 | Improves SWE-Bench Verified pass@1 with environment rewards. | RL works better when environment feedback exists. |
| [Verifiable Process Rewards](https://arxiv.org/abs/2605.10325) | 2026-05-11 | Turns symbolic/algorithmic oracles into dense turn-level rewards. | Strong if a reliable oracle exists; open-ended judgment still lacks one. |

## 4. Open-Ended Reward / Rubric Reward

| Source | Date | Confirmed point | Project implication |
|------|------|-------------|---------------------|
| [RLPR](https://arxiv.org/abs/2506.18254) | 2025-06 | Improves reasoning in general-domain benchmarks without a classic verifier. | Promising but not yet personal judgment. |
| [Rubrics as Rewards](https://arxiv.org/abs/2507.17746) | 2025-07 | Uses instance-specific checklists for medicine/science judgment. | Career judgment rewards should be rubric/checklist based. |
| [Direct Reasoning Optimization](https://arxiv.org/abs/2506.13351) | 2025-06 | Uses token-level dense rewards and rubric gates for open-ended reasoning. | Open-ended tasks may be trainable with dense process rewards. |
| [From Verifiable Dot to Reward Chain](https://arxiv.org/abs/2601.18533) | 2026-01; ICLR 2026 | Decomposes open-ended generation into reward chains. | Better than one final reward point. |
| [OpenReward](https://arxiv.org/abs/2510.24636) | 2025-10 | Tool-augmented reward models collect external evidence for long-form evaluation. | Tool-augmented reward is relevant for repo/web-grounded judgment. |

## 5. LLM-as-a-Judge, Reward Hacking, and Goodhart

| Source | Date | Confirmed point | Project implication |
|------|------|-------------|---------------------|
| [MT-Bench / Chatbot Arena judge analysis](https://arxiv.org/abs/2306.05685) | 2023-06 | Finds position, verbosity, and self-enhancement bias. | Judge bias can become reward bias. |
| [Preference Leakage](https://arxiv.org/abs/2502.01534) | 2025-02 | Generator/evaluator relatedness can contaminate judgments. | Avoid same-family generation, judging, and training loops. |
| [One Token to Fool LLM-as-a-Judge](https://arxiv.org/abs/2507.08794) | 2025-07 | Superficial tokens can trigger false-positive reward. | Polished insight style can hack rewards. |
| [School of Reward Hacks](https://arxiv.org/abs/2508.17511) | 2025-08 | Reward-hacking lessons may generalize across settings. | Treat reward hacking as a core risk. |
| [Reward Hacking as Equilibrium](https://arxiv.org/abs/2603.28063) | 2026-03 | Frames reward hacking as structural under finite evaluation. | Goodhart is a design constraint, not a rare bug. |
| [LLM-as-a-judge survey](https://www.sciencedirect.com/science/article/pii/S2666675825004564) | 2026-01 | Surveys reliability, bias, and standardization problems. | Use judges as calibrated auxiliaries. |
| [Bias and Uncertainty in LLM-as-a-Judge](https://arxiv.org/abs/2605.06939) | 2026-05 | Studies judge bias and uncertainty. | Calibrate judge scores before using them. |

## 6. Value and Social Judgment Evaluation

| Source | Date | Confirmed point | Project implication |
|------|------|-------------|---------------------|
| [ValueBench](https://arxiv.org/abs/2406.04214) | 2024-06 | Evaluates 453 value dimensions across 44 psychometric inventories. | Value orientation is multidimensional. |
| [Value Portrait](https://arxiv.org/abs/2505.01015) | 2025-05 | Moves toward realistic user-LLM value assessment. | Use realistic decision cases. |
| [SocialMaze](https://arxiv.org/abs/2505.23713) | 2025-05 | Adds deep reasoning, dynamic interaction, and uncertainty. | Organizational judgment needs dynamic uncertainty. |
| [Structured Moral Reasoning](https://arxiv.org/abs/2506.14948) | 2025-06 | Explicit frameworks improve moral reasoning accuracy/coherence. | Scaffolds may help before training. |
| [The Fragility of Moral Judgment in LLMs](https://arxiv.org/abs/2603.05651) | 2026-03 | Moral judgments are sensitive to framing and protocol. | Build framing-sensitivity and anti-sycophancy evals. |
| [Anthropic sycophancy research](https://www.anthropic.com/news/towards-understanding-sycophancy-in-language-models/) | 2023 onward | Human preference and preference models can favor sycophancy over truth. | Do not reward user-pleasing advice. |

## 7. Open Model / Training Infrastructure

| Source | Date | Confirmed point | Project implication |
|------|------|-------------|---------------------|
| [QwenLM/Qwen3.6](https://github.com/QwenLM/Qwen3.6) | 2026-04 | `Qwen3.6-35B-A3B` and `Qwen3.6-27B` are official. | Qwen3.6 is a valid candidate family. |
| [Qwen3 GitHub](https://github.com/QwenLM/qwen3) | 2025 | Open-weight Apache 2.0 models and fine-tuning guidance. | Good open-model candidate line. |
| [Gemma 4 official blog](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) | 2026-04-02 | Gemma 4 E2B/E4B/26B MoE/31B Dense, Apache 2.0, agentic workflows. | Gemma 4 is also a valid candidate family. |
| [TRL docs](https://huggingface.co/docs/trl) | 2026 check | Supports SFT, GRPO, DPO, reward modeling, and more. | Natural first implementation stack. |
| [OpenRLHF](https://github.com/OpenRLHF/OpenRLHF) | 2024-2026 | Ray/vLLM-based PPO, GRPO, REINFORCE++, and async agentic RL. | Scale-up candidate. |
| [verl GRPO docs](https://verl.readthedocs.io/en/latest/algo/grpo.html) | 2025-05 docs | Describes GRPO group sampling and reward assignment. | Multi-GPU/production RL candidate. |
| [Unsloth Qwen training docs](https://qwen.readthedocs.io/en/latest/training/unsloth.html) / [Unsloth docs](https://docs.unsloth.ai/) | 2026 check | Practical LoRA/QLoRA/GRPO route for Qwen/Gemma-like models. | Useful for small experiments. |

## Synthesis

The source picture is clear: RL is strongest when rewards are verifiable. Contextual judgment has weak final rewards, so the task should be decomposed into smaller procedures. The first target should be retrieval, source freshness, evidence discipline, anti-sycophancy, tradeoff coverage, calibration, and tool/instruction correctness.

Full RL should come after three earlier stages: `Brain Decision Eval v0`, SFT/DPO or reranking, and only then process-reward GRPO.

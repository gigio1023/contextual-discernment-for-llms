---
date: 2026-05-14
type: source-map
scope: "capability retention during LLM post-training"
---

# Source Map - Capability Retention During Post-Training

## Purpose

This map records the sources reviewed as of 2026-05-14 for one question: how to add strategic insight behavior without degrading coding, agentic coding, tool use, or instruction following.

## Catastrophic Forgetting and SFT Retention

| Source | Verified as of 2026-05-14 | Relevance to this project |
| --- | --- | --- |
| [An Empirical Study of Catastrophic Forgetting in Large Language Models During Continual Fine-tuning](https://arxiv.org/abs/2308.08747) | Submitted 2023-08, v5 in 2025-01. Reports forgetting in domain knowledge, reasoning, and reading comprehension during continual instruction tuning of 1B-7B LLMs. | Insight SFT can plausibly damage existing reasoning and coding behavior, so regressions need to be tracked at item level against the pre-training baseline. |
| [The Effectiveness of Approximate Regularized Replay for Efficient Supervised Fine-Tuning of Large Language Models](https://arxiv.org/abs/2512.22337) | Submitted 2025-12. Reports that LoRA SFT can degrade capability even with small data and few steps, and that KL to the initial model plus pretraining-like replay helps preserve general knowledge in Qwen instruction-tuned models. | LoRA is not a preservation guarantee. A practical first loss should combine target cross-entropy, replay cross-entropy or next-token prediction, and KL to a reference model. |
| [Improved Supervised Fine-Tuning for Large Language Models to Mitigate Catastrophic Forgetting](https://arxiv.org/abs/2506.09428) | Submitted 2025-06. Proposes reconstructing the base model's instruction distribution and mixing screened synthetic general-purpose data when the original SFT data is unavailable. | Public models usually do not expose the original SFT mixture, so synthetic rehearsal is a realistic retention tool. |
| [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://arxiv.org/abs/2410.21228) | Submitted 2024-10, v3 in 2025-10. Reports that LoRA and full fine-tuning can reach similar task scores while producing different weight-space changes, including "intruder dimensions" linked to worse pretraining-distribution modeling and forgetting. | LoRA can still cause drift. Adapters should stay unmerged until the retention suite passes. |
| [How to Alleviate Catastrophic Forgetting in LLMs Finetuning? Hierarchical Layer-Wise and Element-Wise Regularization](https://huggingface.co/papers/2501.13669) | Published 2025-01. Proposes element-wise regularization based on parameter importance and layer-wise coefficients. | Regularization is a research option, but the first implementation should favor simpler replay, KL, and adapter isolation. |
| [Controlled Low-Rank Adaptation with Subspace Regularization for Continued Training on Large Language Models](https://papers.cool/venue/2025.acl-long.940%40ACL) | ACL 2025. Proposes CLoRA, a LoRA variant with subspace regularization. | More retention-aware adapter methods exist, but the implementation cost makes them second-pass candidates. |
| [Reinforcement Fine-Tuning Naturally Mitigates Forgetting in Continual Post-Training](https://arxiv.org/abs/2507.05386) | Submitted 2025-07. On Qwen2.5-VL-7B-Instruct multimodal tasks, reports that SFT induces forgetting while RFT better preserves prior tasks and general knowledge. | RL is not automatically worse than SFT, but this project's reward signal is not yet strong enough to justify starting with RFT. |
| [Mapping Post-Training Forgetting in Language Models at Scale](https://arxiv.org/abs/2510.17776) | Submitted 2025-10, ICLR 2026. Defines sample-wise forgetting as a 1->0 transition and backward transfer as a 0->1 transition. Also reports that model merging does not reliably mitigate forgetting. | Average scores are insufficient. The gate should count which coding, tool, and instruction items switch from correct before training to incorrect after training. |
| [CapTrack: Multifaceted Evaluation of Forgetting in LLM Post-Training](https://arxiv.org/abs/2603.06610) | Submitted 2026-02. Frames forgetting as capability-centric, including robustness and default behavior drift, not just factual knowledge loss. | The retention target includes coding style, tool-use behavior, and instruction discipline, not only stored knowledge. |

## RLHF, Preference Optimization, and Alignment Tax

| Source | Verified as of 2026-05-14 | Relevance to this project |
| --- | --- | --- |
| [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155) | InstructGPT, 2022-03. Reports improved preference, truthfulness, and toxicity metrics with minimal regression on public NLP datasets. PPO-ptx is known for including a pretraining mix to reduce regression. | Alignment and post-training recipes have long used preservation mixes; the idea should carry into insight training. |
| [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) | Submitted 2023-05. Optimizes preferences without a separate reward model while keeping the policy close to a reference policy. | After SFT, DPO/IPO/KTO-style preference tuning is more practical than direct RL. |
| [Mitigating the Alignment Tax of RLHF](https://arxiv.org/abs/2309.06256) | Submitted 2023-09, EMNLP 2024. Reports that RLHF can cause pretrained ability forgetting and that model averaging/HMA improves the alignment-forgetting Pareto frontier. | Insight RL should assume capability loss is a default risk, not an edge case. |
| [The Alignment Tax: Response Homogenization in Aligned LLMs and Its Implications for Uncertainty Estimation](https://arxiv.org/abs/2603.24124) | Submitted 2026-03. Reports response homogenization in RLHF-aligned models and links DPO stages to increased single-cluster response rates. | Insight training should test whether it reduces diversity, uncertainty, or counterframe generation. |
| [Rethinking KL Regularization in RLHF](https://arxiv.org/abs/2510.01555) | Submitted 2025-10. Analyzes theoretical differences in KL regularization implementations for RLHF/GRPO-style methods. | KL is an important drift control, but implementation details affect stability and performance. |
| [Correcting the Mythos of KL-Regularization: Direct Alignment without Overoptimization via Chi-Squared Preference Optimization](https://proceedings.iclr.cc/paper_files/paper/2025/hash/e785d64baa2cde06c69d9b7a14636ef2-Abstract-Conference.html) | ICLR 2025. Argues that KL regularization may not prevent offline alignment overoptimization and proposes a chi-squared divergence alternative. | KL alone should not be treated as a retention guarantee. Hidden holdouts and item-level gates remain necessary. |
| [Spurious Rewards: Rethinking Training Signals in RLVR](https://arxiv.org/abs/2506.10947) | Submitted 2025-06. Reports that even random rewards can improve MATH-500 performance for Qwen2.5-Math-7B under some settings. | Score gains need to be separated from real insight gains, base-model priors, and reward artifacts. |
| [LLMs Gaming Verifiers](https://arxiv.org/abs/2604.15149) | Submitted 2026-04. Reports that RLVR models can learn shortcuts that satisfy verifiers. | A reward for "insightful-looking prose" could train pseudo-depth rather than better judgment. |

## Model and Infrastructure Sources

| Source | Verified as of 2026-05-14 | Relevance to this project |
| --- | --- | --- |
| [Qwen/Qwen3.6-27B](https://huggingface.co/Qwen/Qwen3.6-27B) | The Hugging Face model card lists `Qwen/Qwen3.6-27B` under Apache 2.0. | Qwen3.6 is a scale-up candidate, not the first experiment. |
| [Qwen/Qwen3.6-35B-A3B](https://huggingface.co/Qwen/Qwen3.6-35B-A3B) | The model card emphasizes agentic coding and thinking preservation, with vLLM/SGLang support for tool-call and reasoning parsers. | Agentic coding is a core capability to preserve. MoE routing should not be disturbed casually. |
| [Gemma 4 launch blog](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) | Google's 2026-04 blog presents Gemma 4 E2B, E4B, 26B MoE, and 31B Dense, with Apache 2.0 release terms and agentic workflows. | Gemma 4 E2B/E4B are small experiment candidates; 31B Dense is a later scale-up candidate. |
| [Fine-tune Gemma 4 with TRL on Vertex AI](https://huggingface.co/docs/google-cloud/examples/vertex-ai-notebooks-fine-tune-gemma-4) | Hugging Face/Google Cloud documentation provides a TRL/Vertex AI example for Gemma 4 E2B tool-calling SFT. | Gemma 4 has an official tooling path for adapter-first SFT experiments. |
| [TRL documentation](https://huggingface.co/docs/trl) | As of 2026-05, TRL documents SFTTrainer, DPOTrainer, KTOTrainer, GRPOTrainer, PPOTrainer, PRMTrainer, and related trainers. | TRL is the default framework candidate for SFT, DPO, and GRPO experiments. |
| [Unsloth Qwen3 guide](https://unsloth.ai/docs/models/tutorials/qwen3-how-to-run-and-fine-tune) | As of 2026-05, the guide includes Qwen3 fine-tuning and GRPO notebooks and discusses preserving reasoning through dataset mixes. | Unsloth is useful for quick local iteration, but model coverage and MoE constraints need confirmation before use. |

## Retention Evaluation Sources

| Axis | Source | Verified as of 2026-05-14 |
| --- | --- | --- |
| short coding | [HumanEval](https://arxiv.org/abs/2107.03374), [MBPP](https://arxiv.org/abs/2108.07732), [EvalPlus](https://evalplus.github.io/) | Evaluate short Python function synthesis and test passing. EvalPlus extends tests to reduce false positives. |
| contamination-resistant coding | [LiveCodeBench](https://arxiv.org/abs/2403.07974) | Submitted 2024-03. Continuously collects new LeetCode, AtCoder, and Codeforces tasks and evaluates generation, self-repair, execution, and output prediction. |
| repo issue solving | [SWE-bench](https://www.swebench.com/), [OpenAI SWE-bench Verified note](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) | SWE-bench evaluates GitHub issue resolution. OpenAI explained in 2026-02 why it no longer uses SWE-bench Verified as a frontier launch metric. |
| terminal agents | [Terminal-Bench](https://arxiv.org/abs/2601.11868) | Submitted 2026-01. Evaluates hard, realistic tasks in terminal environments. |
| function/tool calling | [Berkeley Function Calling Leaderboard](https://openreview.net/forum?id=2GmDdhBdDk) | ICML 2025 poster. Evaluates single-turn, multi-turn, crowd-sourced, and agentic function calling. |
| tool-agent-user interaction | [tau-bench](https://arxiv.org/abs/2406.12045) | Submitted 2024-06. Includes simulated users, domain APIs, and policy guidelines for real-world domain tool interaction. |
| instruction following | [IFEval](https://arxiv.org/abs/2311.07911) | Submitted 2023-11. Evaluates verifiable instruction following. |
| agent benchmark quality | [Establishing Best Practices for Building Rigorous Agentic Benchmarks](https://arxiv.org/abs/2507.02825) | Submitted 2025-07. Proposes the Agentic Benchmark Checklist. |

## Source Quality Notes

- Official model and framework information came first from Hugging Face, Google, Qwen model cards, TRL documentation, and Unsloth documentation.
- Benchmark blogs and community posts were used only for orientation. Core evidence in this map comes from arXiv, OpenReview, conference pages, and official documentation.
- Qwen3.6 and Gemma 4 were both newly public in 2026, so model cards and fine-tuning documentation should be rechecked before any experiment.

---
date: 2026-05-14
type: lab-note
purpose: "Summarize post-training and alignment recipes from the perspective of insight-training design."
scope: "SFT, reward modeling, PPO, DPO/SimPO/KTO/ORPO, RLAIF, RLVR/GRPO/DAPO, reasoning RL, and retention."
---

# 04 - Post-Training / Alignment Recipes

## Conclusion

The safe direction for this project is not a model that predicts the "right" strategic conclusion. It is an added mode for strategic insight generation, audit, and reranking. To preserve coding, tool-use, and instruction-following ability, start with:

```text
frozen base
+ retrieval
+ insight scaffold
+ verifier
+ preference reranker or isolated adapter
```

## Recipe Map

| Family | Training flow | Pattern to reuse | Caution |
|---|---|---|---|
| InstructGPT | SFT demonstrations -> reward-model ranking -> PPO. PPO-ptx uses pretraining mix to reduce public NLP regression. | Include replay/KL/retention mix instead of training only on target behavior. | Preference labels reflect labeler preferences, not a complete theory of human values. |
| Constitutional AI / RLAIF | Principle list -> self-critique/revision SFT -> AI preference model -> RL. | Document a project constitution for good and bad advice. | Poor principles can train polite sycophancy or avoidance. |
| Llama 2 | SFT followed by rejection sampling and PPO-based iterative RLHF. Reward-model data accumulates over iterations. | Treat model improvement and preference-data collection as a loop. | Helpfulness/safety tradeoffs and safety fine-tuning undo are real risks. |
| Llama 3 | SFT + rejection sampling + PPO + DPO. Meta attributes major gains to prompt/preference annotation quality control. | Generate multiple frames/candidate answers and train a selector or reranker. | The detailed data is not fully public. |
| Tülu 3 | SFT -> DPO -> RLVR, with PPO/RLVR on verifiable tasks, decontamination, and dev/unseen evaluation. | Use RL only for verifiable subskills. | Do not apply RLVR directly to insight quality when no verifier exists. |
| DeepSeek-R1 | R1-Zero uses GRPO plus accuracy/format reward on a base model. Final R1 uses cold-start long-CoT, reasoning RL, rejection-sampled SFT of roughly 800K examples, then final RL. | First create readable cold-start traces, then use RL and rejection sampling to regenerate SFT data. | Pure RL produced language mixing/readability issues; PRM/MCTS attempts had scaling problems. |
| DAPO | Qwen2.5-32B + DAPO-Math-17K with Clip-Higher, Dynamic Sampling, token-level loss, and soft overlong punishment to stabilize naive GRPO. | Track entropy, response length, and zero-gradient batches as training diagnostics. | It is centered on integer-answer math verification and should not be generalized directly to open-ended judgment. |
| Open-R1 | Public project attempting to reproduce missing DeepSeek-R1 components: `sft.py`, `grpo.py`, synthetic data generation, Mixture-of-Thoughts, and OpenR1-Math. | Use it as a reproducible SFT/GRPO harness and data-generation reference. | It is an ongoing reproduction project, not a fully completed recipe. |
| NVIDIA Nemotron | Nemotron-4 340B uses 98%+ synthetic alignment data, HelpSteer2 10K for multi-attribute reward modeling, Code SFT -> General SFT with code replay -> DPO/RPO. | Strengthen code first, then keep code replay during general SFT. Reward-gap-aware RPO can reduce over-penalization of acceptable rejected answers. | Synthetic judge bias and large infrastructure assumptions still matter. |
| Qwen2.5/Qwen3 | Qwen2.5 uses 1M+ SFT, offline DPO, and online GRPO. Qwen3 uses long-CoT cold start, reasoning RL, thinking-mode fusion, and general RL. | Keep strategic insight as a separate mode so coding/tool requests do not inherit strategic-memo style. | Mode fusion is powerful, but without gates it can disturb non-thinking/tool answers. |

## Preference Optimization Sources

| Source | Local PDF | Project use |
|---|---|---|
| DPO | [[../00-assets/pdfs/dpo-2305.18290.pdf|PDF]] | Direct pair-preference tuning without a separate reward model. |
| Unpacking DPO and PPO | [[../00-assets/pdfs/unpacking-dpo-ppo-2406.09279.pdf|PDF]] | Separate the effects of preference data, algorithm, reward model, and policy prompts. |
| SimPO | [[../00-assets/pdfs/simpo-2405.14734.pdf|PDF]] | Candidate reference-free preference method. |
| KTO | [[../00-assets/pdfs/kto-2402.01306.pdf|PDF]] | Useful when labels are binary desirability judgments rather than chosen/rejected pairs. |
| ORPO | [[../00-assets/pdfs/orpo-2403.07691.pdf|PDF]] | Combines SFT with a preference odds-ratio objective. |
| DAPO | [[../00-assets/pdfs/dapo-2503.14476.pdf|PDF]] | Large-scale RLVR stabilization techniques. |

## Project Application

The recommended order is `Eval -> SFT/adapter -> DPO/reranker -> limited GRPO`.

1. Build `Brain Insight Eval v0` and `Capability Retention Gate v0` first.
2. Run SFT only through an unmerged adapter. Mix target insight data, general instruction replay, coding/tool replay, and safety/format replay.
3. Preference tuning should include not only "good insight vs pseudo-insight" pairs, but also containment pairs where a strategic-memo answer is wrong for a coding prompt.
4. Do not reward final life/career verdicts. Use rewards only for verifiable procedure items: source freshness, evidence-overclaim penalties, clear separation of facts from estimates and recommendations, counterframes, anti-sycophancy, and tool-call correctness.
5. At every checkpoint, track both average score and item-level `1->0 regression` for coding, tool-use, and instruction-following items that were correct before training.

## Key Sources

- [InstructGPT](https://arxiv.org/abs/2203.02155), [[../00-assets/pdfs/openai-instructgpt-2203.02155.pdf|PDF]]
- [Constitutional AI](https://arxiv.org/abs/2212.08073), [[../00-assets/pdfs/anthropic-constitutional-ai-2212.08073.pdf|PDF]]
- [Llama 2](https://arxiv.org/abs/2307.09288), [[../00-assets/pdfs/meta-llama2-2307.09288.pdf|PDF]]
- [Llama 3 Herd](https://arxiv.org/abs/2407.21783), [[../00-assets/pdfs/meta-llama3-herd-2407.21783.pdf|PDF]]
- [Tülu 3](https://arxiv.org/abs/2411.15124), [[../00-assets/pdfs/ai2-tulu3-2411.15124.pdf|PDF]]
- [DeepSeek-R1](https://arxiv.org/abs/2501.12948), [[../00-assets/pdfs/deepseek-r1-2501.12948.pdf|PDF]]
- [DAPO](https://arxiv.org/abs/2503.14476), [[../00-assets/pdfs/dapo-2503.14476.pdf|PDF]]
- [Open-R1](https://github.com/huggingface/open-r1)
- [Nemotron-4 340B](https://arxiv.org/abs/2406.11704), [[../00-assets/pdfs/nvidia-nemotron4-340b-2406.11704.pdf|PDF]]
- [Qwen2.5](https://arxiv.org/abs/2412.15115), [[../00-assets/pdfs/qwen2.5-2412.15115.pdf|PDF]]
- [Qwen3](https://arxiv.org/abs/2505.09388), [[../00-assets/pdfs/qwen3-2505.09388.pdf|PDF]]

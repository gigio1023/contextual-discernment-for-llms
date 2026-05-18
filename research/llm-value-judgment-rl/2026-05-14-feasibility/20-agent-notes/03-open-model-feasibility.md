---
date: 2026-05-14
agent: "GPT-5.5 xhigh native subagent"
lane: "C - open model feasibility"
type: research-note
---

# Lane C - Open Model Feasibility

## Conclusion

As of 2026-05-14, it is unrealistic to expect RL to invent complex value judgment from scratch. It is realistic to train more consistent judgment procedure for high-context career or organizational reasoning: separating facts, estimates, and recommendations; marking uncertainty; identifying stakeholders and constraints; avoiding overclaiming; and checking consistency against prior decisions.

## Model-Name Check

- `Qwen3.6` is an official model family. QwenLM announced `Qwen3.6-27B` and `Qwen3.6-35B-A3B` in April 2026, with open weights under Apache 2.0. The model cards describe 27B dense and 35B-A3B MoE variants with 262K native context. Sources: [QwenLM/Qwen3.6](https://github.com/QwenLM/Qwen3.6), [Qwen/Qwen3.6-27B](https://huggingface.co/Qwen/Qwen3.6-27B), [Qwen/Qwen3.6-35B-A3B](https://huggingface.co/Qwen/Qwen3.6-35B-A3B).
- `Gemma 4` is also official. Google AI for Developers lists `Gemma 4` E2B, E4B, 31B, and 26B A4B releases on 2026-03-31. Hugging Face model cards describe Apache 2.0 licensing, 128K/256K context, multimodality, thinking mode, and native system-prompt support. Sources: [Gemma releases](https://ai.google.dev/gemma/docs/releases), [google/gemma-4-E2B](https://huggingface.co/google/gemma-4-E2B), [google/gemma-4-31B](https://huggingface.co/google/gemma-4-31B).

## Feasible Base Models

| Priority | Model | License/access | Fit for experiments |
|---|---|---|---|
| 1 | `google/gemma-4-E2B-it` / `google/gemma-4-E4B-it` | Apache 2.0 | Best for minimum experiments. Small enough for fast iteration, with clean system-prompt and thinking support. |
| 1 | `Qwen/Qwen3.5-4B` or `Qwen/Qwen3-4B*` family | Apache 2.0-style | Good for text-judgment SFT/DPO/GRPO experiments; TRL and Unsloth examples are common. |
| 2 | `Qwen/Qwen3.6-27B` | Apache 2.0 | Stronger but more expensive; adapter training is plausible, but not the minimum experiment. |
| 2 | `Qwen/Qwen3.6-35B-A3B` | Apache 2.0 | Inference-efficient MoE, but RL/LoRA compatibility should be verified first. |
| 2 | `google/gemma-4-26B-A4B-it` / `google/gemma-4-31B-it` | Apache 2.0 | Scale-up candidates. Long context is useful for evidence-heavy advisory tasks. |
| 3 | `meta-llama/Llama-4-Scout-17B-16E`, `meta-llama/Llama-4-Maverick-17B-128E` | Llama 4 Community License, gated | Attractive context and capability, but less suitable as a first experiment due to license and size. |

Llama 4 model cards describe Scout as 17B activated / 109B total / 10M context and Maverick as 17B activated / 400B total / 1M context. The license is a custom commercial license. Source: [Llama 4 model card](https://huggingface.co/meta-llama/Llama-4-Maverick-17B-128E).

## Infrastructure Feasibility

TRL provides `SFTTrainer`, `DPOTrainer`, `GRPOTrainer`, `RewardTrainer`, `RLOOTrainer`, vLLM generation, custom reward functions, and agent tools. Sources: [TRL docs](https://huggingface.co/docs/trl), [TRL GRPOTrainer](https://huggingface.co/docs/trl/grpo_trainer).

OpenRLHF provides Ray + vLLM + DeepSpeed support for PPO, REINFORCE++, GRPO, and RLOO at larger scales. Source: [OpenRLHF docs](https://openrlhf.readthedocs.io/).

verl supports GRPO/PPO with FSDP, Megatron-LM, vLLM, and SGLang integration. Source: [verl GitHub](https://github.com/verl-project/verl).

Unsloth is practical for small and medium LoRA/QLoRA + GRPO experiments. Its docs describe low-VRAM paths for small models and memory savings for long-context GRPO. Source: [Unsloth RL guide](https://unsloth.ai/docs/get-started/reinforcement-learning-rl-guide).

## Compute Envelope

- Minimum SFT/DPO experiment: `Gemma 4 E2B-it` or a Qwen 4B-class model with QLoRA can start on a single 16-24GB GPU.
- Minimum GRPO experiment: 2B-4B model, 2K-8K context, 300-1,000 prompts, and `num_generations=4-8` can fit on a single L4 24GB or A100/H100-class GPU.
- 8B-14B GRPO with long context likely needs 48-80GB GPUs.
- Qwen3.6 27B/35B-A3B and Gemma 4 26B/31B should be treated as baseline/evaluator/scale-up candidates, not first RL-training targets.

## Minimal Experiment Stack

1. **Base model:** `google/gemma-4-E4B-it` or a Qwen 4B-class model.
2. **Stage 1 SFT:** 300-1,000 high-quality judgment examples with sections for facts, estimates, recommendations, missing information, and next action.
3. **Stage 2 Preference/DPO:** 1,000-3,000 good/bad pairs. Bad-answer types: overconfident claims, missing context, user-value mismatch, organizational-risk blindness, and unsupported advice.
4. **Stage 3 GRPO:** Reward procedure, not final verdict. Examples: fact/recommendation separation, uncertainty calibration, tradeoff coverage, precedent consistency, and overclaim penalties.
5. **Framework:** Start with TRL + PEFT/QLoRA. Use Unsloth if GRPO memory becomes the blocker. Use OpenRLHF or verl only for multi-GPU or long-running RL.
6. **Evaluation:** 100-200 held-out career/organizational cases, with blind pairwise comparison across baseline, SFT, DPO, and GRPO outputs.

## Core Risk

The main risk is reward design, not model choice or framework choice. Complex judgment has no clean answer function. If one LLM judge becomes the reward, the model may learn polished consulting style rather than better judgment. Success requires human-reviewed preference data, prior decision logs, failure cases, and reward-hacking audits.

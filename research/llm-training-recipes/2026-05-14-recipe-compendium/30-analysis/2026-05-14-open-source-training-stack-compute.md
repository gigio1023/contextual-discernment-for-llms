---
date: 2026-05-14
type: research-note
model: claude-opus-4-7
scope: "2026 Q1-Q2 open-source LLM training/RL stack and compute economics for personal-scale post-training"
parent: research/llm-training-recipes/2026-05-14-recipe-compendium/30-analysis/INDEX.md
related:
  - research/llm-value-judgment-rl/2026-05-14-feasibility/90-synthesis/2026-05-14-final-memo.md
  - research/post-training-rl/2026-03-21-vllm-vs-sglang-rl-comparison.md
---

# 2026 Q1-Q2 Open-Source Training Stack and Compute Economics

## Summary

This is a 2026-05 briefing for an experienced MLOps/LLM engineer who has been away from hands-on training for one to two years. Prices and framework details should be rechecked quarterly.

The largest changes are:

1. TRL has become a unified post-training stack for SFT, reward modeling, DPO, GRPO, RLOO, and Online DPO. GRPO no longer requires a custom OpenRLHF/Ray setup for first experiments.
2. PyTorch-native FSDP2 is now the clean distributed-training primitive. FSDP1 is effectively the legacy path.
3. NF4 + QLoRA + DoRA + Unsloth make 27B-35B adapter training realistic on a single high-memory GPU.
4. Blackwell-generation hardware adds native FP4 tensor cores, but FP4 training is still less mature than BF16/FP8.
5. NeMo-Aligner is deprecated in favor of NeMo-RL, and torchtune is no longer a good default for new projects.

For this project, the practical default is TRL + PEFT/QLoRA + DoRA + Unsloth for fast iteration, with vLLM rollout integration when RL is eventually needed.

## 1. Framework Landscape

### TRL v1.x

TRL v1.0 was announced on 2026-04-01 as a unified post-training stack. By v1.4.0, dated 2026-05-09 in the source note, the important features were:

- chunked cross-entropy loss via `loss_type="chunked_nll"` to reduce SFT peak VRAM
- GRPO Liger kernel integration
- Qwen 3.6 / Gemma 4 chat-template and response-schema support
- speculative decoding support through vLLM integration
- vLLM server and colocated modes as first-class paths

For a solo operator, TRL should be the first framework to try.

### LlamaFactory

LlamaFactory remains useful for YAML-driven training and recipe exploration. It supports a broad set of fine-tuning methods and backends, but the long-term engineering path is less direct than TRL for this project. Treat it as a recipe reference and fallback, not the primary stack.

### Unsloth

Unsloth is the main single-GPU memory-efficiency path:

- Dynamic GGUF quantization
- long-context GRPO optimizations
- Qwen3.6 fine-tuning guides
- low-VRAM Qwen3 GRPO examples
- integration benefits through TRL and related libraries

Use Unsloth for local or single-card experiments. Use TRL + FSDP2 when the project moves to multi-card training.

### Axolotl

Axolotl is closer to production configuration management:

- async GRPO with vLLM integration
- replay buffers and streaming partial-batch training
- native LoRA weight sync to vLLM
- FSDP, DeepSpeed ZeRO-3, and multimodal support

Axolotl is a strong option for larger YAML-configured jobs or multi-node work, but it is more complex than TRL for the first month.

### torchtune, OpenRLHF, verl, and DeepSpeed-Chat

- torchtune is useful as a reference, but not as a new default because active maintenance has ended.
- OpenRLHF and verl are the right places to go when TRL is insufficient for large-scale RL. verl has broader algorithm coverage and large-model scaling.
- DeepSpeed core remains valuable as a backend, but DeepSpeed-Chat itself is legacy for new work.

## 2. Parameter-Efficient Training Defaults

The practical default for 27B-35B models is QLoRA with NF4 base quantization and DoRA enabled where supported.

| Method | Core idea | Memory | Recommendation |
| --- | --- | --- | --- |
| LoRA | low-rank adapter | moderate | baseline and fallback |
| QLoRA | 4-bit NF4 base plus BF16 adapters | low | default for 27B+ single-card SFT |
| DoRA | split magnitude and direction; adapt direction | moderate | enable when stable; often improves quality without inference overhead |
| rsLoRA | alpha/sqrt(r) scaling | moderate | useful for higher ranks |
| PiSSA | singular-vector initialization | moderate | useful for low-data starts, but requires lower learning rates |

Training base choice:

- NF4 is the training default for QLoRA.
- AWQ is more relevant for inference quality.
- GPTQ is less attractive after AWQ.
- plain bitsandbytes int4 is usually inferior to NF4 for QLoRA.

For this project, start with QLoRA + DoRA, `r=16` or a small rank sweep, and `target_modules="all-linear"` unless model-specific documentation says otherwise.

## 3. Distributed Training Primitives

FSDP2 is the main PyTorch-native distributed primitive. It uses DTensor-based per-parameter sharding and composes better with tensor, context, and expert parallelism than FSDP1.

HSDP is the standard multi-node pattern: shard inside the node and replicate across nodes to reduce inter-node communication.

DeepSpeed ZeRO-3 and ZeRO-Infinity still matter, especially for offload-heavy or very large-model fallback paths.

MoE models such as `Qwen/Qwen3.6-35B-A3B` require more care than dense models. Expert parallelism becomes relevant quickly, and single-card inference does not imply easy single-card training.

Liger Kernel should be treated as an "on by default" optimization for compatible SFT and preference-training runs.

## 4. RL and Rollout Infrastructure

For `Qwen/Qwen3.6-27B`, QLoRA + DoRA + GRPO is plausible on one H100 80GB under constrained settings, but rollout memory is the pressure point.

Estimated single-GPU colocated GRPO memory budget:

- 4-bit base: about 14GB for a 27B model
- LoRA adapter: under 1GB
- activations with gradient checkpointing: about 8-16GB
- vLLM rollout KV cache: about 16-24GB for 4K-ish sequence settings and several generations
- total: roughly 40-50GB before overhead

Start with standard reference-based GRPO. Move to reference-free variants such as DAPO/RLOO only if memory forces it; removing or weakening KL raises collapse risk.

For rollout backend:

- vLLM is the default when staying inside TRL.
- SGLang becomes more natural if the project moves to verl or related RL stacks.

## 5. Hardware and Cloud Economics

All prices are 2026-05 estimates or cited marketplace observations and should be rechecked before spending money.

| GPU | VRAM | On-demand low point | Spot/community low point | Notes |
| --- | ---: | ---: | ---: | --- |
| H100 PCIe | 80GB | about $1.38/hr | about $1.5/hr | strong default rental card |
| H100 SXM5 | 80GB | about $2.5/hr | about $1/hr | better bandwidth, higher price |
| H200 | 141GB | about $2.3/hr | about $1.5-2/hr estimated | strong for large adapters and GRPO |
| B200 SXM6 | 192GB | about $5/hr | about $2.1/hr | Blackwell, useful but newer stack |
| B300 | 288GB | about $5-6/hr estimated | about $2.45/hr in some reports | best capacity when available |
| A100 80GB | 80GB | about $1.07/hr | about $0.60/hr | still good value |
| RTX 5090 | 32GB | about $0.6-1/hr estimated | about $0.3-0.5/hr estimated | good local/small-model option |

Self-owned options:

- RTX 5090 32GB: good local experimentation, but limited for long-context 27B+ training.
- RTX 6000 Ada 48GB: workable medium-scale workstation card.
- RTX PRO 6000 Blackwell 96GB: plausible long-lived solo workstation card, but expensive.
- Apple Silicon: useful for inference/eval split workflows, not serious training.

Buying a multi-GPU workstation is not recommended for this project unless expected usage exceeds roughly 1,500-2,000 GPU-hours per year and the operator is willing to own hardware obsolescence risk.

## 6. Cost Scenarios

### Scenario A: LoRA SFT on `google/gemma-4-31B-it`

Assume 30K instructions, 3 epochs, 4096 sequence length, about 280M-310M effective packed tokens.

| Environment | Estimated wall-clock | Estimated cost |
| --- | ---: | ---: |
| single H200 141GB | 18-26 hours | $41-60 |
| single H100 80GB with 4-bit QLoRA | 24-34 hours | $33-47 |
| 8x H100 SXM spot | 3-5 hours | $24-60 |
| self-owned RTX 5090 | 36-60 hours, constrained context | power only |
| self-owned RTX PRO 6000 96GB | 22-30 hours | power only |

Single H100 rental is likely the best value for early serious training.

### Scenario B: DPO on 5K pairs

Expected size is roughly 15M effective tokens. This is small compared with SFT.

| Environment | Estimated wall-clock | Estimated cost |
| --- | ---: | ---: |
| single H100 80GB | 2-4 hours | $3-7 |
| single H200 141GB | 1.5-3 hours | $4-10 |

### Scenario C: GRPO on `Qwen/Qwen3.6-27B`

Assume 1K prompts, 16 rollouts, and about 1024 generated tokens per rollout.

| Environment | Estimated wall-clock | Estimated cost |
| --- | ---: | ---: |
| single H100 80GB, TRL colocate, QLoRA | 18-30 hours | $25-45 |
| single H200 141GB | 14-22 hours | $32-50 |
| 2x H100 SXM, server mode split | 8-14 hours | $20-35 |
| 8x H100 spot, Axolotl async-GRPO | 3-6 hours | $24-72 |

The 2-GPU server-mode split is probably the best cost-performance point for 27B GRPO.

### Scenario D: GRPO on `Qwen/Qwen3.6-35B-A3B`

MoE GRPO is not the entry point. Learn the loop on a dense 27B model first.

Estimated options:

- single H200 141GB with LoRA + Unsloth and colocated vLLM rollout: 25-40 hours, $57-92
- 4x H100 SXM with tensor parallel 2 and data parallel 2: 12-20 hours, $60-100
- 8x H100 SXM with verl plus expert parallel: 6-10 hours, $48-120

### Total Project Budget

For SFT + DPO + GRPO across 27B and 31B/35B-scale experiments:

- SFT x2: $60-100
- DPO x2: $10-20
- GRPO x2: $80-200
- debugging, failed runs, and evaluation: 1.5-2x buffer
- total estimated cloud spend: USD 250-650 over roughly eight months

Compute is financially plausible. The harder problems are data quality, reward design, and retention evaluation.

## 7. Evaluation Infrastructure

- [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness): good for MMLU, GPQA, AIME, BIG-Bench-Hard, and general academic evaluation.
- BFCL: separate setup for function/tool calling.
- tau-bench: separate simulator for multi-turn tool/user interactions.
- LiveCodeBench: useful for coding, often run through separate wrappers.

Estimated one-run costs:

- lm-eval MMLU 5-shot on 27B: 1-2 H100 hours, $1-3
- BFCL: 30-60 minutes, $1-2
- LiveCodeBench: 2-4 hours, $3-8
- AGENTIF or tau-bench: 6-12 hours, $8-20

Run cheap proxy evals often and full evals only at major milestones. The project-specific decision eval of 30-50 cases will matter more than generic academic scores for the target behavior.

## 8. Cost-Saving Practices

- Use sequence packing. It usually improves throughput and reduces wasted padding.
- Use gradient accumulation for larger effective batches. The major 2024 gradient-accumulation correctness issues have been patched in the main stacks.
- Use BF16 by default on H100/H200/Blackwell. Consider FP8 only when the framework path is stable. Treat FP4 training as experimental for now.
- Use checkpoint streaming and frequent checkpoints for spot instances. RunPod-style spot preemption can be abrupt.
- Keep LoRA adapters separate during experimentation. Merge only for stable single-adapter deployment; use vLLM multi-LoRA when testing multiple adapters.

## 9. Minimum Viable Kit

| Tier | Setup | Use |
| --- | --- | --- |
| Tier 0 | RTX 5090 or cheap cloud card, 4B-7B models, TRL + Unsloth | cheapest SFT/DPO entry |
| Tier 1 | single H100/H200 rental or RTX PRO 6000 96GB, 27B-31B models | recommended solo-operator path |
| Tier 2 | 2-4x H100/H200 or larger, Axolotl/verl | MoE and long-horizon RL experiments |

The best practical setup is hybrid: local RTX 5090-class hardware for small experiments and evaluation, with H100/H200 cloud spikes for serious training.

## 10. Project Recommendation

The compute picture supports the "personal decision-audit model" direction from the feasibility memo.

Recommended order:

1. Start with 4B-7B models to validate data and evaluation.
2. Move to 27B once the baseline and eval gates are stable.
3. Use SFT with 20-30% coding/tool/agent replay, then DPO/IPO/KTO or SimPO, then process-reward GRPO only if needed.
4. Start GRPO with TRL colocate mode; switch to a 2-GPU server-mode split at 27B.
5. Budget roughly USD 250-650 in cumulative cloud spend across the first serious pipeline.
6. Use lm-eval MMLU/GPQA as cheap proxies, but make the personal decision eval and capability-retention suite the true gates.

The user's one-to-two-year training gap is not the main blocker. The stack is more approachable than it was. The real blockers are the personal decision eval, reward design that resists sycophancy, and retention measurement.

## Links

- [TRL v1.0 announcement](https://www.marktechpost.com/2026/04/01/hugging-face-releases-trl-v1-0-a-unified-post-training-stack-for-sft-reward-modeling-dpo-and-grpo-workflows/)
- [TRL vLLM Integration docs](https://huggingface.co/docs/trl/vllm_integration)
- [TRL Releases](https://github.com/huggingface/trl/releases)
- [LlamaFactory releases](https://github.com/hiyouga/LlamaFactory/releases)
- [Axolotl releases](https://github.com/axolotl-ai-cloud/axolotl/releases)
- [Unsloth GRPO blog](https://unsloth.ai/blog/grpo)
- [Unsloth RL Guide](https://unsloth.ai/docs/get-started/reinforcement-learning-rl-guide)
- [Unsloth Qwen3.6 docs](https://unsloth.ai/docs/models/qwen3.6)
- [torchtune releases](https://github.com/meta-pytorch/torchtune/releases)
- [verl](https://github.com/verl-project/verl)
- [OpenRLHF vs verl deep dive](https://langcopilot.com/posts/2025-11-06-openrlhf-vs-verl-ray-framework-deep)
- [Learning Rate Matters](https://arxiv.org/html/2602.04998v1)
- [Advanced LoRA Fine-Tuning](https://kaitchup.substack.com/p/advanced-lora-fine-tuning-how-to)
- [LLM Quantization Explained](https://vrlatech.com/llm-quantization-explained-int4-int8-fp8-awq-and-gptq-in-2026/)
- [vLLM LoRA Adapters](https://docs.vllm.ai/en/latest/features/lora/)
- [SGLang](https://github.com/sgl-project/sglang)
- [PyTorch FSDP fully_shard](https://docs.pytorch.org/docs/stable/distributed.fsdp.fully_shard.html)
- [Liger Kernel](https://github.com/linkedin/Liger-Kernel)
- [Qwen3.6-35B-A3B single-GPU note](https://www.yottalabs.ai/post/how-to-run-qwen3-6-35b-a3b-on-a-single-gpu-rtx-pro-6000-guide)
- [RTX 5090 LLM benchmarks](https://quantized.fyi/hardware/rtx-5090-32gb-ai-llm-performance-guide-2026-benchmarks/)
- [Thunder H100 pricing](https://www.thundercompute.com/blog/nvidia-h100-pricing)
- [Thunder H200 pricing](https://www.thundercompute.com/blog/nvidia-h200-pricing)
- [Spheron 2026 cloud pricing](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-2026/)
- [Vast.ai pricing](https://vast.ai/pricing)
- [NVIDIA FP8 introduction](https://developer.nvidia.com/blog/floating-point-8-an-introduction-to-efficient-lower-precision-ai-training/)
- [NeMo Sequence Packing](https://docs.nvidia.com/nemo-framework/user-guide/24.12/nemotoolkit/features/optimizations/sequence_packing.html)
- [SkyPilot Managed Jobs](https://docs.skypilot.co/en/latest/examples/managed-jobs.html)
- [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness)

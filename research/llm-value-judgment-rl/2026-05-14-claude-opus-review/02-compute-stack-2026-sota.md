---
date: 2026-05-14
type: research-note
model: claude-opus-4-7
scope: "2026 Q1-Q2 open-source LLM training/RL stack and compute economics for personal-scale post-training"
parent: research/llm-value-judgment-rl/2026-05-14-claude-opus-review/INDEX.md
related:
  - research/llm-value-judgment-rl/2026-05-14-feasibility/90-synthesis/2026-05-14-final-memo.md
  - research/post-training-rl/2026-03-21-vllm-vs-sglang-rl-comparison.md
---

# 2026 Q1-Q2 SOTA Open-Source Training Stack & Real Compute Economics

> 1-2년 hands-on training에서 멀어진 시니어 MLOps/LLM 엔지니어를 위한 2026 Q1-Q2 시점 sober briefing. 검증된 사실, `[추정]`, `[AI 판단]`을 분리해서 표기한다. 가격은 2026-05 기준으로, 분기마다 검증이 필요하다.

## 0. 요약: 1-2년 변한 다섯 가지

`[AI 판단]` 사용자가 떠나 있던 동안 진짜로 바뀐 것은 다음이다.

1. TRL이 v1.0 (2026-04-01) 출시되면서 SFT/Reward/DPO/GRPO/RLOO/Online DPO가 한 라이브러리로 통합되고, Unsloth 커널·vLLM colocate·server mode가 1st-class로 들어왔다. 더 이상 GRPO를 직접 구현할 이유가 거의 없다.
2. FSDP2가 PyTorch native로 안정화되었고, DTensor 기반이라 TP/EP/CP 조합이 깔끔해졌다. FSDP1은 deprecated 경로로 굳어졌다.
3. NF4 + QLoRA + DoRA + Unsloth 조합이 27-35B 모델까지 단일 H100/H200/RTX PRO 6000에서 LoRA-SFT를 굴릴 수 있게 만들었다. 1-2년 전에는 8xA100 80GB가 기본이었다.
4. Blackwell 세대 (B200/B300/RTX 5090/RTX PRO 6000)가 native FP4 tensor core를 들고 들어왔고, 클라우드에서 spot 기준 H100보다 싸지는 구간도 생겼다.
5. NeMo-Aligner는 deprecated (2025-05-15)되어 NeMo-RL로 갈아탔다. torchtune도 2025년 말부터 active maintenance 종료. RL 인프라는 verl, OpenRLHF, TRL v1, Axolotl async-GRPO, NeMo-RL로 빠르게 통합되는 중이다.

이 5가지가 솔로 오퍼레이터에게 가장 중요한 변화다.

## 1. Training Framework Landscape, 2026 Q1-Q2

### TRL (HuggingFace) v1.4.0 (2026-05-09)

TRL v1.0이 2026-04-01에 출시되면서 SFT, Reward Modeling, DPO, GRPO, RLOO를 단일 unified post-training stack으로 정리했다 ([MarkTechPost 2026-04-01](https://www.marktechpost.com/2026/04/01/hugging-face-releases-trl-v1-0-a-unified-post-training-stack-for-sft-reward-modeling-dpo-and-grpo-workflows/)). 최신 v1.4.0 (2026-05-09)에 들어간 변경은 다음이다.

- Chunked Cross-Entropy Loss: `loss_type="chunked_nll"` 옵션이 logits tensor를 fully materialize하지 않아 SFT peak VRAM을 [추정] 최대 50%까지 줄인다.
- GRPO Liger Kernel 0.8.0 통합, delta clipping 및 SAPO/VESPO 파라미터 노출.
- Qwen 3.6 / Gemma 4 chat template 및 response schema 공식 지원 (v1.3.0).
- Speculative decoding을 통한 vLLM 통합: native MTP 헤드와 Eagle3 draft 지원.
- vLLM 공식 지원 버전 0.12.0 ~ 0.18.0, 'separate CUDA devices' 강제, server/colocate mode 모두 1st-class ([TRL vLLM Integration](https://huggingface.co/docs/trl/vllm_integration)).

TRL은 이제 사실상 "혼자 일하는 사람이 가장 먼저 손대야 하는 default stack"이라고 봐도 된다. `[AI 판단]` 1-2년 전과 가장 큰 차이가 여기다. 예전에는 OpenRLHF를 클론하고 코드를 손대야 GRPO 한 번 돌릴 수 있었는데, 지금은 6줄 짜리 `GRPOTrainer(...).train()`이 표준이다.

### LLaMA-Factory v0.9.4 (2025-12-31) "Goodbye 2025"

저장소가 LlamaFactory로 리네임되었고, Python 3.11-3.13만 지원, pip 대신 uv 패키지 매니저로 옮겼다 ([LlamaFactory Releases](https://github.com/hiyouga/LlamaFactory/releases)). 새 트레이닝 기법으로 Orthogonal Fine-Tuning (OFT), Semantic Initialization, MPO, FP8 training이 들어왔다. KTransformers backend, Megatron-LM (MCoreAdapter), DeepSpeed AutoTP까지 옵션이 늘었다.

`[추정]` Qwen3.6/Gemma 4 공식 추가는 0.9.4 시점에서는 명시되어 있지 않고, 2026년 들어 사용자 PR로 들어왔을 가능성이 높다. 별도 검증 필요.

LlamaFactory는 YAML config-driven workflow와 webui가 강점이라 학습 자체를 처음 만져보는 사람한테 좋지만, `[AI 판단]` 솔로 시니어 엔지니어가 long-term으로 쓰기에는 TRL 쪽이 더 단단하다. LlamaFactory는 default recipe 보여주는 reference로 두는 편이 낫다.

### Unsloth Studio + Unsloth library

Unsloth는 single-GPU 메모리 최적화에서 사실상 독점적 위치를 잡았다 ([Unsloth Docs](https://unsloth.ai/docs/)).

- Dynamic 2.0 GGUF quantization (model-specific layer-tailored quant scheme).
- Long-context GRPO: 다른 GRPO 구현 (FA2 포함) 대비 [추정] 10배 긴 context, 90% 적은 VRAM ([Unsloth GRPO blog](https://unsloth.ai/blog/grpo)).
- Qwen3.6 fine-tuning 2x faster, 70% less VRAM, 8x longer context ([Unsloth Qwen3.6](https://unsloth.ai/docs/models/qwen3.6)).
- Qwen3-1.7B GRPO가 5GB VRAM에서 동작 ([Unsloth RL Guide](https://unsloth.ai/docs/get-started/reinforcement-learning-rl-guide)).
- TRL v1.0이 Unsloth 커널을 끌어와 SFT/DPO에서 [추정] 최대 70% VRAM 절감, 2x training speed를 가능하게 함.

`[AI 판단]` 사용자가 27B-35B 급을 단일 카드에서 만지고 싶다면 Unsloth는 우회로가 아니라 main path다. 단점은 multi-GPU FSDP2 통합이 TRL/Axolotl만큼 깔끔하지 않다는 것. Unsloth는 single-card용, TRL+FSDP2는 multi-card용으로 갈라 쓰는 것이 맞다.

### Axolotl v0.29.0 (2026-02-25) → v0.15.x (2026-03)

Axolotl은 production-ready 구성에 가깝다 ([Axolotl Releases](https://github.com/axolotl-ai-cloud/axolotl/releases)).

- Async GRPO + vLLM integration: async data producer, replay buffer, streaming partial-batch training, native LoRA weight sync to vLLM, FP8 호환. multi-GPU FSDP1/FSDP2/DeepSpeed ZeRO-3 지원, [추정] 최대 58% 빠른 step time.
- NVIDIA NeMo Gym 통합 (single-turn / multi-turn RL).
- Multimodal: LLaMA-Vision, Qwen2-VL, Pixtral, LLaVA, SmolVLM2, GLM-4.6V, InternVL 3.5, Gemma 3n, Voxtral 오디오.
- Sequence parallelism, QAT, 풀 reward modeling.

`[AI 판단]` Axolotl은 YAML config로 큰 트레이닝 잡을 돌릴 때 좋다. 사용자가 multi-node로 갈 가능성이 있고 RL을 production-style로 돌릴 거라면 Axolotl이 가장 안전한 선택. 단점은 진입 장벽이 TRL보다 높다.

### torchtune (PyTorch, meta-pytorch/torchtune)

torchtune은 2025년 말부터 active maintenance가 종료되었다 ([torchtune Releases](https://github.com/meta-pytorch/torchtune/releases)). v0.6.0이 마지막 큰 릴리스로 TP + FSDP training, TP inference, multinode, full DPO distributed recipe를 제공한다. `[AI 판단]` 신규 프로젝트에서 torchtune을 default로 잡는 것은 권장하지 않는다. FSDP2 reference 구현을 읽는 용도로만 가치가 있다.

### OpenRLHF v0.8.5 vs verl v0.4.0

대규모 RL은 OpenRLHF / verl이 양대 산맥이다 ([OpenRLHF vs verl](https://langcopilot.com/posts/2025-11-06-openrlhf-vs-verl-ray-framework-deep)).

- OpenRLHF: 코드 8,523 LOC, 1.5B-14B 모델에서 verl 대비 [추정] 1.22-1.68x 빠름. Ray-backed.
- verl: HybridFlow 페이퍼 기반, GRPO/GSPO/ReMax/REINFORCE++/RLOO/PRIME/DAPO/DrGRPO/KL_Cov/Clip_Cov 다 지원. 671B 모델, expert parallelism까지 확장. Qwen3, Gemma, DeepSpeek-LLM 호환 ([verl GitHub](https://github.com/verl-project/verl)).
- NeMo-Aligner: 2025-05-15 deprecated. NVIDIA는 NeMo-RL로 이전. Nemotron-3-Super가 2026-03-11에 NeMo-RL로 post-train됨.

`[AI 판단]` 솔로 운영자 입장에서 OpenRLHF/verl/NeMo-RL은 "TRL이 막힐 때 가는 곳"이다. 초기 1-2개월에는 TRL+Axolotl로 충분하다.

### DeepSpeed-Chat

`[AI 판단]` 2026 시점에 DeepSpeed-Chat은 사실상 legacy다. DeepSpeed core (ZeRO-3, ZeRO-Infinity, AutoTP)는 여전히 백엔드로 쓰지만, DeepSpeed-Chat 그 자체를 새로 시작하는 프로젝트가 default로 선택할 이유는 없다.

## 2. Parameter-Efficient Training: 무엇이 default여야 하는가

`[추정]` 2026 시점 합의는 의외로 단순하다. 학습률만 잘 튜닝하면 LoRA, DoRA, QLoRA, PiSSA, rsLoRA 모두 비슷한 최종 성능에 수렴한다 ([Learning Rate Matters: Vanilla LoRA May Suffice](https://arxiv.org/html/2602.04998v1)). Qwen rank=128에서 모든 방법이 0.43% 이내 정확도 차이를 보였다.

다만 각 방법이 작동하는 학습률 영역이 다르고, 메모리·수렴 속도·이론적 안정성이 다르다.

| 방법 | 핵심 idea | 메모리 | 수렴 속도 | 추천 |
|------|-----------|--------|-----------|------|
| **LoRA** | low-rank adapter | 보통 | 보통 | baseline. 다른 방법이 안 될 때 fallback |
| **QLoRA** | 4-bit NF4 base + LoRA in BF16 | 낮음 (~4x 절약) | 보통 | 27B+ single-card SFT default |
| **DoRA** | weight를 magnitude+direction 분해 후 LoRA를 direction에만 | 보통 | 빠름 | LLaMA-7B에서 +3.7%, +1~4.4% in LLaMA-13B/LLaMA3-8B. inference overhead 없음 |
| **rsLoRA** | alpha/sqrt(r) scaling으로 high-rank 안정 | 보통 | 보통 | high rank (>64) 학습 시 추천 |
| **PiSSA** | singular vector로 init, fast convergence | 보통 | 매우 빠름 | low-data 시나리오에 강함. LR이 10x 낮아야 함 |

[Advanced LoRA Fine-Tuning by kaitchup](https://kaitchup.substack.com/p/advanced-lora-fine-tuning-how-to)에 따르면 2026 시점 production QLoRA 기본 config는 r=16, α=16, target_modules="all-linear", DoRA enabled, 2-3 epochs, lr=2e-4다.

`[AI 판단]` 사용자의 brain decision-audit 시나리오 (`google/gemma-4-31B-it`, `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`)에서 default는 QLoRA + DoRA, r=16, all-linear. 솔로 운영자가 단일 카드 (H100 80GB / H200 141GB / RTX PRO 6000 96GB)에 모델 + adapter + optimizer state + activations를 다 올리려면 4-bit quantization이 필요하다. DoRA는 LoRA 대비 inference overhead가 없고 LoRA보다 일관되게 1-4% 향상되므로 켜는 게 맞다.

### NF4 vs bnb-int4 vs AWQ vs GPTQ (4-bit base 선택)

- **NF4**: NormalFloat 4-bit. 정규분포 가정 하 정보-이론적 optimal. QLoRA가 채택, **training용으로는 NF4가 사실상 표준** ([VRLA Tech 2026 Quantization Guide](https://vrlatech.com/llm-quantization-explained-int4-int8-fp8-awq-and-gptq-in-2026/)).
- **AWQ**: salient channel을 학습된 factor로 scale up, activation을 down. **inference quality 면에서 GPTQ보다 일관되게 우수**.
- **GPTQ**: Hessian 기반 quantization. AWQ 등장 후 점유율 감소.
- **bnb-int4**: bitsandbytes의 plain int4. NF4가 같은 라이브러리 내에서 우월.

`[AI 판단]` 사용자 결정: training base는 NF4 (QLoRA). 학습한 adapter를 inference로 서빙할 때 base를 AWQ로 갈아끼울 수 있다. vLLM이 LoRA adapter dynamic loading을 지원하므로 ([vLLM LoRA Adapters](https://docs.vllm.ai/en/latest/features/lora/)) AWQ-base + LoRA adapter 조합은 단일 서버에서 다수 adapter를 swap하기 좋다.

## 3. Distributed Training Primitives

### FSDP2 (PyTorch native)

FSDP2는 DTensor-based per-parameter sharding으로 재설계되었고, FSDP1 대비 Llama 2 7B에서 평균 7% 낮은 GPU memory 사용 ([PyTorch FSDP Docs](https://docs.pytorch.org/docs/stable/distributed.fsdp.fully_shard.html)).

- DTensor로 sharded state dict를 통신 없이 표현.
- torch.compile, quantization API, frozen/unfrozen weight와 composability 향상.
- TensorParallel, ContextParallel, ExpertParallel과 조합 가능.

### HSDP (Hybrid Sharded Data Parallel)

intra-node에서는 FSDP 샤딩, inter-node에서는 DDP-style replication. TorchTitan이 native 지원. 멀티 노드에서 inter-node bandwidth 절약하는 표준 패턴.

### DeepSpeed ZeRO-3 / ZeRO-Infinity

여전히 유효하다. FSDP2의 `reshard_after_forward=True`가 ZeRO-3에, `False`가 ZeRO-2에 대응. ZeRO-Infinity는 CPU/NVMe offloading용으로 single-GPU 100B+ 모델 학습용 안전망 역할.

### MoE를 위한 Tensor/Expert Parallel

`Qwen/Qwen3.6-35B-A3B`처럼 active 3B / total 35B인 MoE는 TP만으로 부족하다. Expert Parallel (EP)이 표준 ([yotta labs Qwen3.6-35B-A3B](https://www.yottalabs.ai/post/how-to-run-qwen3-6-35b-a3b-on-a-single-gpu-rtx-pro-6000-guide)).

- 256 experts + 1 shared expert, 토큰 당 8개 활성.
- BF16 weight 약 71GB. 96GB GPU 한 장이면 TP 없이 single-GPU inference 가능. 학습은 더 빡빡함.
- Expert offload: 활성 8/256만 매번 GPU에 올리면 CPU RAM에 expert weight을 둘 수 있음. inference에서는 가능, 학습에서는 backward pass 때문에 비현실적.

### Liger Kernel

LinkedIn의 Triton kernel 모음 ([Liger-Kernel GitHub](https://github.com/linkedin/Liger-Kernel)). `use_liger_kernel=True`만 켜면 [추정] throughput +20%, memory -60%. DPO/ORPO/SimPO같은 post-training kernel은 [추정] memory -80%까지.

`[AI 판단]` Liger Kernel은 2026 시점에서 사실상 "always on" 옵션이다. 끄면 안 켰을 때만큼만 잘 학습된다.

## 4. RL / Post-training Infrastructure

### GRPO 메모리 현실: `Qwen/Qwen3.6-27B` 기준

GRPO는 PPO에서 value model을 제거하고, reward model 대신 group reward statistics를 쓰는 알고리즘이라 PPO보다 메모리 효율적이다 ([Unsloth RL Guide](https://unsloth.ai/docs/get-started/reinforcement-learning-rl-guide)).

VRAM 예산 (단일 GPU 가정, `[추정]`):

- 27B BF16 actor: 약 54GB
- 27B BF16 reference (frozen): 약 54GB (LoRA를 쓰면 reference = base, actor = base + adapter여서 base는 공유, adapter만 추가)
- Optimizer state (AdamW BF16): adapter만 학습하면 [추정] 1-2GB
- Activations (gradient checkpointing 후): seq_len 4096, batch 1 기준 [추정] 8-16GB
- vLLM rollout KV cache: prompt+completion 길이 × batch × hidden × 2 (KV) × dtype. seq_len 4096, num_rollouts 8 기준 [추정] 16-24GB

같은 GPU에 actor + reference + rollout을 다 올릴 때 (LoRA + QLoRA): 4-bit base 약 14GB + LoRA adapter <1GB + activations 10GB + KV cache 16GB → 약 40-50GB로 H100 80GB / H200 141GB에 단일 GPU 가능 ([추정]).

Unsloth standby mode는 inference / training phase에서 KV cache와 activation 메모리를 swap해 [추정] 1.2-1.7x 긴 context를 가능하게 한다. TRL v1.4.0의 AsyncGRPO + chunked LM head는 [추정] long sequence에서 44x memory reduction.

`[AI 판단]` 한 줄 요약: 27B QLoRA + DoRA + GRPO는 H100 80GB 한 장에서 가능. 35B-A3B MoE는 더 빡빡해서 H200 141GB 또는 RTX PRO 6000 96GB가 합리적인 minimum.

### Reference-free GRPO 변형

DAPO, DrGRPO, GSPO, ReMax, REINFORCE++, RLOO 같은 변형이 reference model을 줄이거나 없앤다 ([verl GitHub](https://github.com/verl-project/verl)). reference-free는 메모리에서 actor 한 카피만 들고 있으면 되므로 [추정] 30-50% VRAM 절감 가능. 단, KL 정규화가 없거나 약해서 policy collapse 위험이 있다.

`[AI 판단]` 솔로 운영자의 첫 번째 GRPO 실험은 reference 있는 표준 GRPO로 시작, 메모리가 부족하면 reference-free 변형 (DAPO/RLOO)으로 떨어지는 순서가 맞다.

### vLLM vs SGLang for RL rollout

SGLang은 [SGLang README](https://github.com/sgl-project/sglang)에 따르면 AReaL, Miles, slime, Tunix, verl의 native rollout backend로 채택되어 있고, RadixAttention 기반 prefix caching이 vLLM의 prefix caching보다 효율적이라고 주장된다 ([sitepoint vLLM Production 2026](https://www.sitepoint.com/vllm-production-deployment-guide-2026/)).

vLLM은 PagedAttention, prefix caching, multi-LoRA serving, server/colocate 모드 등을 TRL과 가장 깔끔하게 통합 ([TRL vLLM Integration](https://huggingface.co/docs/trl/vllm_integration)).

`[AI 판단]` TRL 안에서 시작하면 vLLM이 default. SGLang은 verl 가는 순간 자연스럽게 따라온다. 둘을 다 만져볼 필요는 없고, 어느 한 쪽을 깊게 알면 다른 쪽도 금방 옮길 수 있다.

## 5. Hardware Reality, 2026 Q1-Q2

가격은 2026-05 기준이고, 검증된 인용은 URL 부착, 그렇지 않은 추정은 `[추정]`.

### 클라우드 인스턴스 시세 (single GPU, on-demand vs spot)

| GPU | VRAM | On-demand 최저 | Spot/Community 최저 | 출처 |
|-----|------|---------------|--------------------|------|
| **H100 PCIe** | 80GB | $1.38/hr (Thunder) | $1.53/hr (Vast.ai marketplace) | [Thunder H100](https://www.thundercompute.com/blog/nvidia-h100-pricing), [Vast.ai Pricing](https://vast.ai/pricing) |
| **H100 SXM5** | 80GB | $2.50/hr (Spheron) | $1.03/hr (Spheron spot) | [Spheron 2026](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-2026/) |
| **H200** | 141GB | $2.29/hr (Vast.ai) | [추정] $1.5-2/hr | [Thunder H200](https://www.thundercompute.com/blog/nvidia-h200-pricing) |
| **B200 SXM6** | 192GB | $4.99/hr (RunPod, Lambda) | $2.12/hr (Spheron spot) | [Spheron 2026](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-2026/) |
| **B300** | 288GB | [추정] $5-6/hr | $2.45/hr (Spheron spot) | [Spheron 2026](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-2026/) |
| **RTX 6000 Ada** | 48GB | $0.67/hr (Spheron) | $0.29/hr (Spheron spot) | [Spheron RTX 6000 Ada](https://www.spheron.network/blog/nvidia-rtx-6000-ada-generation-guide/) |
| **L40S** | 48GB | $0.86/hr | [추정] $0.4-0.5/hr | [Spheron 2026](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-2026/) |
| **A100 80GB** | 80GB | $1.07/hr (Spheron) | $0.60/hr (Spheron spot) | [Spheron 2026](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-2026/) |
| **RTX 5090** | 32GB | [추정] $0.6-1/hr | [추정] $0.3-0.5/hr | [RunPod RTX 5090](https://www.runpod.io/blog/rtx-5090-llm-benchmarks) |

주요 인사이트:

- B300 spot이 H200 spot보다 싸지는 anomaly가 2026-04에 관찰됨. B300의 cost-per-token이 가장 좋음 ($0.42/M tokens on RunPod).
- Hyperscaler (AWS/Azure/GCP)는 H100 기준 $6.88-11.01/hr로 neo-cloud의 [추정] 3-10배. 솔로 운영자가 hyperscaler를 쓸 이유는 없다.
- Scaleway가 8x HGX B300을 GPU당 $1.08/hr에 제공하는 케이스가 보고됨 ([tech-insider.org Blackwell Pricing](https://tech-insider.org/nvidia-blackwell-gpu-pricing/)). spot/preemptible 분류 추정.

### 8xH100 vs 8xH200 vs 8xB200 노드 시세 (`[추정]`)

| 구성 | On-demand | Spot |
|------|-----------|------|
| 8x H100 SXM | [추정] $20-25/hr (Lambda, RunPod) | [추정] $8-12/hr |
| 8x H200 | [추정] $25-32/hr | [추정] $14-18/hr |
| 8x B200 | [추정] $40-50/hr | [추정] $17-25/hr |

CoreWeave 8x H100 인스턴스: $49.24/hr 보고됨. [추정] 이는 enterprise 가격대. ([thundercompute coreweave](https://www.thundercompute.com/blog/coreweave-gpu-pricing-review))

### 솔로 운영자용 워크스테이션 옵션 (2026-05)

- **RTX 5090 32GB**: 미국 MSRP $1,999, FE 단종 가까움. native FP4 tensor core, 1,792 GB/s 메모리 대역폭, GDDR7. Qwen3.6-27B Q4_K_M (16.5GB) + 32K context KV cache가 21-22GB로 들어감. fine-tuning 4,000 chat pairs / 3 epochs / 2048 seq → [추정] 2-3시간 ([RTX 5090 LLM benchmarks 2026](https://quantized.fyi/hardware/rtx-5090-32gb-ai-llm-performance-guide-2026-benchmarks/)).
- **RTX 6000 Ada 48GB**: $6,800-7,500. Ada Lovelace 세대, no FP4. 27B 8-bit가 들어감. medium-scale fine-tuning workstation의 표준.
- **RTX PRO 6000 (Blackwell, 96GB)**: 2025년 출시. native FP4. Qwen3.6-35B-A3B BF16 한 장 운용 가능. [추정] $9,000-12,000 retail. solo 운영자의 "한 번 사면 3-4년 가는" 최상위 옵션.
- **L40S 48GB**: 데이터센터 카드, 200-300W TDP, $7,000-9,000 retail. RTX 6000 Ada보다 throughput 다소 높음. workstation으로 채택하는 사례는 적고 cloud 임대용으로 적합.
- **Apple Silicon M5/M4 Max/M3 Ultra**: inference 전용. MLX framework는 70B 모델까지 unified memory로 돌리되, 학습은 `[AI 판단]` 거의 비현실적. 솔로 운영자가 inference rollout/eval만 Mac에서 돌리는 split 구조는 가능. M3 Ultra 192GB는 600B 파라미터 모델까지 메모리에 올림 ([insiderllm M4 Max M3 Ultra](https://insiderllm.com/guides/m4-max-ultra-local-llms-apple-silicon/)). Apple은 2026-05 기준 M3 Ultra를 단종.

## 6. Concrete Cost Scenarios for the User's Project

`[추정]` 본격적인 비용 추정. 모든 숫자는 range로 제시, 1-2 분기마다 재검증 필요.

### Scenario A: LoRA SFT on `google/gemma-4-31B-it`, 30K instructions, 3 epochs, 4096 seq

총 token 부피: 30K × 4096 × 3 = 약 369M token. Sequence packing 적용 시 [추정] 실효 token은 280-310M.

| 환경 | wall-clock | $ 합계 (range) |
|------|-----------|----------------|
| 단일 H200 SXM 141GB on-demand (Vast) | [추정] 18-26시간 | [추정] $41-60 |
| 단일 H100 80GB on-demand (Thunder $1.38) | [추정] 24-34시간 (4-bit QLoRA 필요) | [추정] $33-47 |
| 8x H100 SXM spot | [추정] 3-5시간 | [추정] $24-60 |
| 단일 RTX 5090 32GB self-owned | [추정] 36-60시간, 8K context 어려움 | [추정] 전력비 ~$5 |
| 단일 RTX PRO 6000 96GB self-owned | [추정] 22-30시간 | [추정] 전력비 ~$5 |

`[AI 판단]` 솔로 운영자에게 best value는 단일 H100 80GB on-demand. spot으로 가면 더 싸지만 31B + GRPO를 spot에서 돌리는 건 SkyPilot 같은 checkpoint streaming 인프라가 없으면 권장하지 않는다.

### Scenario B: DPO on 5K pairs after SFT, same model

`[추정]` 5K pairs × 평균 1024 prompt + 1024×2 response = 약 15M effective token. SFT보다 1 epoch이 일반적이라 총 부피 1/15 수준.

| 환경 | wall-clock | $ 합계 |
|------|-----------|--------|
| 단일 H100 80GB | [추정] 2-4시간 | [추정] $3-7 |
| 단일 H200 141GB | [추정] 1.5-3시간 | [추정] $4-10 |

`[AI 판단]` DPO는 그냥 H100 한 장에서 끝낸다. Liger Kernel + chunked NLL이면 메모리 압박도 거의 없다.

### Scenario C: GRPO process-reward run, 1K prompts × 16 rollouts on `Qwen/Qwen3.6-27B`

`[추정]` Rollout이 학습의 70-85%를 차지한다. 1K prompts × 16 rollouts × 평균 completion 1024 token = 16.4M rollout token. SGLang/vLLM에서 27B BF16의 generation throughput은 [추정] H100 SXM5 한 장 100-200 tok/s, 8xH100 텐서병렬이면 800-1200 tok/s.

- 단일 H100 80GB (TRL colocate, QLoRA, num_generations=8): [추정] 18-30시간 wall-clock, $25-45.
- 단일 H200 141GB (TRL colocate, BF16 actor + QLoRA reference 트릭): [추정] 14-22시간, $32-50.
- 2x H100 SXM (server mode: rollout 1장 + train 1장): [추정] 8-14시간, $20-35.
- 8x H100 spot (Axolotl async-GRPO): [추정] 3-6시간, $24-72.

`[AI 판단]` GRPO는 server-mode 2-GPU split이 가성비 sweet spot. colocate는 single-GPU에서만 의미가 있고, 27B 급이면 메모리 압박이 너무 크다.

### Scenario D: GRPO on `Qwen/Qwen3.6-35B-A3B` MoE

MoE는 dense보다 학습이 까다롭다. Expert parallelism이 필요한 순간이 빨리 온다.

- BF16 model 약 71GB, 단일 96GB GPU (RTX PRO 6000) 또는 H200 141GB에 올라간다.
- LoRA로 expert MLP만 학습할지, attention만 학습할지에 따라 메모리가 크게 다름.
- 단일 H200 141GB (LoRA + Unsloth) + colocated vLLM rollout: [추정] 25-40시간, $57-92.
- 4x H100 SXM (tensor parallel 2 + DP 2) with TRL server mode: [추정] 12-20시간, $60-100.
- 8x H100 SXM with verl + expert parallel: [추정] 6-10시간, $48-120.

`[AI 판단]` MoE GRPO는 솔로 운영자 entry point가 아니다. 27B dense에서 충분히 익히고, 진짜 MoE 효율이 필요할 때 35B-A3B로 옮기는 것이 맞다. 그때도 H200 단일 카드로 시작.

### 총 프로젝트 예산 추정

`[추정]` 사용자의 전체 pipeline (SFT + DPO + GRPO on 27B and 31B):

- SFT × 2 (Gemma-31B + Qwen-27B): $60-100
- DPO × 2: $10-20
- GRPO × 2 (27B dense + 35B-A3B MoE): $80-200
- 디버깅, 실패한 런, eval: × 1.5-2배 buffer
- **총 합계 range: $250-650** (cloud-only, 8개월에 걸친 누적 비용)

`[AI 판단]` 이 수준이면 사용자의 personal budget로 충분히 가능하다. 1-2년 전 같은 plan은 $2,000-5,000이었을 것. 가격이 진짜로 내려왔고, single-GPU efficiency가 진짜로 좋아졌다.

## 7. Evaluation Infrastructure

### lm-evaluation-harness (EleutherAI)

v0.4.x 시리즈, base install이 torch/transformers 의존 분리 ([lm-evaluation-harness GitHub](https://github.com/EleutherAI/lm-evaluation-harness)). 200+ task 지원, HF Open LLM Leaderboard 엔진. AIME, GPQA, MMLU-Pro, BIG-Bench-Hard 등 포함. LiveCodeBench, BFCL, τ-bench는 [추정] 일부만 native 통합되어 있고 외부 wrapper로 돌리는 경우 많음.

### BFCL (Berkeley Function-Calling Leaderboard)

별도 evaluation harness 운영. tool-calling 능력 측정. lm-evaluation-harness 외부에서 별도 setup.

### τ-bench (tau-bench)

multi-turn agent benchmark. 별도 환경 simulator 필요. 솔로 운영자가 한 번에 셋업하기는 부담.

### LiveCodeBench

코딩 능력 측정. lm-evaluation-harness에 integration request가 있었으나 [추정] 2026-05 시점 native 지원은 부분적. 별도 fork/wrapper 사용 일반적.

### 평가 1회 비용 (`[추정]`)

- lm-eval-harness MMLU 5-shot on 27B: [추정] 1-2시간 H100 → $1-3
- BFCL: [추정] 30분-1시간 → $1-2
- LiveCodeBench: [추정] 2-4시간 (긴 generation) → $3-8
- AGENTIF / τ-bench: [추정] 6-12시간 (interactive) → $8-20

`[AI 판단]` 체크포인트마다 모든 평가를 돌리는 건 비용이 빠르게 누적된다. 솔로 운영자는 (a) cheap proxy eval (MMLU, GPQA 일부) 매 step, (b) full eval (BFCL, τ-bench, LiveCodeBench) 큰 마일스톤에서만. Brain decision-audit 시나리오에서는 사용자가 직접 만든 personal decision eval 30-50개가 더 중요하다.

## 8. Cost-Saving Tricks for Solo Operator

### Sequence Packing

Variable-length sequence를 padding 없이 concatenate. NeMo 보고 기준 [추정] step time 70-80% 절약 ([NeMo Sequence Packing](https://docs.nvidia.com/nemo-framework/user-guide/24.12/nemotoolkit/features/optimizations/sequence_packing.html)). TRL, Axolotl, LlamaFactory 모두 native 지원. **켜면 거의 항상 이득**.

### Gradient Accumulation

표준 기법. effective batch size를 크게 가져가면서 micro-batch 메모리를 작게. Unsloth가 2024년에 발견한 gradient accumulation 정확성 버그는 [Unsloth GA blog](https://unsloth.ai/blog/gradient)에 정리되어 있고, TRL/Transformers/Axolotl/DeepSpeed/FSDP에 패치 반영됨. 2026 시점에서는 안전하게 쓸 수 있다.

### Mixed Precision

- BF16: 모든 H100/H200/Blackwell에서 default.
- FP8 (E4M3 / E5M2): H100/H200/Blackwell tensor core 지원. [추정] training speedup 1.30x (8B 모델) ~ 1.53x (405B 모델) ([NVIDIA FP8 blog](https://developer.nvidia.com/blog/floating-point-8-an-introduction-to-efficient-lower-precision-ai-training/)). LMSys의 Unified FP8 RL 페이퍼 ([Unified FP8 RL](https://www.lmsys.org/blog/2025-11-25-fp8-rl/))는 FP8 GRPO도 안정적이라고 보고.
- FP4 (NVFP4 / MXFP4): Blackwell 전용 (B200/B300/RTX 5090/RTX PRO 6000). H100/H200에서는 사용 불가. [추정] B200이 H200 대비 mixed-precision throughput 1.56x.

`[AI 판단]` 솔로 운영자가 H100/H200 라인을 임대한다면 BF16 default, FP8은 NVIDIA Transformer Engine을 통해 옵션으로. FP4는 솔로 운영자 시점에서는 아직 framework 통합이 거칠다. Blackwell을 산다면 inference에 한정해서 활용.

### Checkpoint Streaming & Spot Eviction

SkyPilot managed spot job + cloud bucket MOUNT_CACHED ([SkyPilot Managed Jobs](https://docs.skypilot.co/en/latest/examples/managed-jobs.html))로 [추정] 9x 빠른 체크포인트 쓰기. RunPod spot은 warning 없는 preemption이라 ([SkyPilot RunPod #5371](https://github.com/skypilot-org/skypilot/issues/5371)) 짧은 interval (10-30분)로 checkpoint 강제.

### vLLM-LoRA Adapter vs Merged Model Inference

학습 완료된 LoRA adapter는 두 가지 길이 있다.

- **Merged**: adapter를 base에 merge해서 단일 model로. 메모리는 base와 같음. inference latency 추가 없음. 단일 adapter 시나리오에서 default.
- **vLLM multi-LoRA**: base + dozens of adapters를 같은 서버에서 swap. brain decision-audit 시나리오처럼 여러 페르소나/도메인 adapter를 만들 거라면 multi-LoRA가 더 효율적. `--max-lora-rank`로 메모리 예산 잡음.

`[AI 판단]` 사용자 use case (decision audit)는 한 두 개 adapter만 long-term으로 굳어질 가능성이 높다. 그러면 merged가 단순. 실험 단계에서만 multi-LoRA로 swap.

## 9. Realistic Minimum Viable Kit Recommendation

### Tier 0: 4-7B 모델만으로 SFT + DPO만 (가장 cheap entry)

- **단일 RTX 5090 32GB** 자가 보유 (~$2,000), 또는 RunPod RTX 5090 spot.
- TRL SFT + DPO + Unsloth.
- Qwen3.6-4B / Gemma-4-E4B-it 정도. 27B는 4-bit QLoRA는 가능하지만 long context는 빡빡.

### Tier 1: 27-31B 모델까지 SFT + DPO + GRPO (`[AI 판단]` 솔로 운영자에게 가장 추천)

- **Cloud-rent path**: 단일 H100 80GB ($1.38-2.50/hr) Thunder/Vast/Spheron. 학습 세션 단위로 임대.
- **Self-owned path**: RTX PRO 6000 96GB 워크스테이션 ($10K-12K). 3-4년 ROI.
- **Hybrid path**: RTX 5090 워크스테이션 + H100/H200 cloud spike. small experiment는 로컬, 큰 학습 잡은 cloud. `[AI 판단]` 솔로 운영자에게 가장 합리적 구조.

### Tier 2: 35B-A3B MoE + multi-card / long-horizon RL

- **Cloud only**: 2-4x H100 SXM spot / on-demand, Axolotl async-GRPO 또는 verl.
- 자가 보유는 비추. 멀티 노드 cluster 구축 비용이 솔로 운영자에게 비합리적.

### `[AI 판단]` Buy vs Rent threshold

랜덤 가이드라인: GPU 시간 누적이 [추정] 1,500-2,000시간을 넘기지 않을 거라면 무조건 cloud rent. 그 이상이라면 self-owned 검토. RTX PRO 6000 96GB 1대 ($12K)는 RTX 5090 ($2K)보다 7배 비싼데, 효율적으로 굴려서 ROI 4년 잡으면 1년에 [추정] $3K 절약해야 손익. H100 spot 기준 [추정] $1.5/hr라면 연간 2,000시간이 손익분기점. 솔로 운영자의 실험 빈도로는 보통 빡빡하다.

## 10. `[AI 판단]` Personal Verdict (5 opinions)

1. **TRL v1로 모든 게 단순해진 게 가장 큰 변화**. 1-2년 전에는 GRPO 한 번 돌리려면 OpenRLHF clone하고 Ray 셋업하고 reward 코드 짜야 했다. 지금은 6줄. 이건 단순한 라이브러리 진화가 아니라 솔로 운영자가 진짜로 RL을 만져볼 수 있는 시점이 왔다는 뜻이다.

2. **돈을 쓰지 말아야 할 곳은 self-owned multi-GPU 워크스테이션**. 4x H100을 자가 보유하는 솔로 운영자를 가끔 본다. 거의 항상 후회한다. 8개월 후에 새로운 모델이 나오고, 그 모델이 더 효율적인 메모리 패턴을 요구하면 워크스테이션은 obsolete. cloud rent는 그때그때 갈아탈 수 있다.

3. **Overhyped: Blackwell FP4 native training**. 2026-05 시점, FP4 training은 inference만큼 mature하지 않다. framework 통합 (TransformerEngine, vLLM)이 inference 쪽으로만 갈고 닦였고, training stability는 아직 미묘. 솔로 운영자가 first-mover로 갈 이유가 없다. BF16 + FP8 (선택) 조합이 안전.

4. **Underrated: Unsloth + TRL combination**. 두 라이브러리가 서로를 흡수하는 단계라서, single-card에서 long-context GRPO를 돌릴 수 있는 솔로 운영자가 실제로 등장하기 시작했다. Unsloth는 academic credibility가 부족해 보이지만, 코드 품질과 실제 메모리 절감은 paper로 검증 가능하다 ([Unsloth GRPO blog](https://unsloth.ai/blog/grpo)).

5. **Open-source training stack의 약점**: 평가가 여전히 fragmented. lm-evaluation-harness는 academic eval, BFCL/τ-bench는 별도 harness, LiveCodeBench는 또 다른 setup, personal decision eval은 사용자 직접 구현. 솔로 운영자가 "체크포인트마다 표준 eval suite를 한 번에 돌리는" 깔끔한 방법이 아직 없다. brain-decision-audit eval은 사용자가 직접 만들어야 하지만, 그 결과 generalize는 lm-eval-harness와 비교 가능한 형태로 남기는 게 long-term 자산.

## 11. 사용자 프로젝트에 대한 직접 권고

`[AI 판단]` feasibility memo ([2026-05-14-final-memo](../../2026-05-14-feasibility/90-synthesis/2026-05-14-final-memo.md))에서 권고된 "personal decision-audit model" 방향은 compute 측면에서도 합리적이다. 그 이유:

1. **모델 크기**: decision-audit 시나리오는 4-7B로 시작하고, baseline 잡힌 뒤 27B로 scale up하는 것이 맞다. 4-7B는 RTX 5090 한 대로 충분.

2. **알고리즘 순서**: SFT (replay buffer 20-30% coding 보유) → DPO/IPO/KTO → process-reward GRPO 순. 처음 두 단계는 H100 한 장이면 충분. GRPO는 그 다음.

3. **rollout 인프라**: TRL colocate mode로 시작, 27B GRPO 단계에서 server mode (2-GPU split)로 전환.

4. **예산**: 8개월 cumulative cloud cost [추정] $250-650. 사용자의 personal budget으로 가능.

5. **eval**: lm-eval-harness MMLU/GPQA를 cheap proxy로, personal decision eval (30-50 cases)을 진짜 quality gate로. BFCL/τ-bench는 capability retention 검증 시점에만.

`[AI 판단]` 사용자의 1-2년 공백은 진입에 큰 부담이 아니다. 2026 시점의 stack은 1-2년 전보다 더 단단하고, 솔로 운영자에게 더 우호적이다. 실제로 막힐 가능성이 높은 지점은 compute가 아니라 (a) personal decision eval 설계, (b) reward design (sycophancy 회피), (c) capability retention 측정이다. 이 세 가지는 다른 sibling memo가 다룬다.

---

## Links

- TRL v1.0 announcement: [MarkTechPost 2026-04-01](https://www.marktechpost.com/2026/04/01/hugging-face-releases-trl-v1-0-a-unified-post-training-stack-for-sft-reward-modeling-dpo-and-grpo-workflows/)
- TRL vLLM Integration docs: [HuggingFace](https://huggingface.co/docs/trl/vllm_integration)
- TRL Releases: [GitHub](https://github.com/huggingface/trl/releases)
- LlamaFactory: [GitHub Releases](https://github.com/hiyouga/LlamaFactory/releases)
- Axolotl: [GitHub Releases](https://github.com/axolotl-ai-cloud/axolotl/releases)
- Unsloth GRPO blog: [Unsloth](https://unsloth.ai/blog/grpo)
- Unsloth RL Guide: [Unsloth](https://unsloth.ai/docs/get-started/reinforcement-learning-rl-guide)
- Unsloth Qwen3.6 docs: [Unsloth](https://unsloth.ai/docs/models/qwen3.6)
- torchtune Releases: [GitHub](https://github.com/meta-pytorch/torchtune/releases)
- verl GitHub: [verl-project/verl](https://github.com/verl-project/verl)
- OpenRLHF vs verl deep dive: [langcopilot](https://langcopilot.com/posts/2025-11-06-openrlhf-vs-verl-ray-framework-deep)
- Learning Rate Matters paper: [arxiv 2602.04998](https://arxiv.org/html/2602.04998v1)
- kaitchup Advanced LoRA: [Substack](https://kaitchup.substack.com/p/advanced-lora-fine-tuning-how-to)
- VRLA Tech Quantization 2026: [vrlatech.com](https://vrlatech.com/llm-quantization-explained-int4-int8-fp8-awq-and-gptq-in-2026/)
- vLLM LoRA Adapters: [vLLM docs](https://docs.vllm.ai/en/latest/features/lora/)
- vLLM 2026 production guide: [SitePoint](https://www.sitepoint.com/vllm-production-deployment-guide-2026/)
- SGLang README: [GitHub](https://github.com/sgl-project/sglang)
- FSDP fully_shard: [PyTorch docs](https://docs.pytorch.org/docs/stable/distributed.fsdp.fully_shard.html)
- Liger-Kernel: [GitHub](https://github.com/linkedin/Liger-Kernel)
- yotta labs Qwen3.6-35B-A3B single-GPU: [yottalabs](https://www.yottalabs.ai/post/how-to-run-qwen3-6-35b-a3b-on-a-single-gpu-rtx-pro-6000-guide)
- RTX 5090 LLM 2026 benchmarks: [quantized.fyi](https://quantized.fyi/hardware/rtx-5090-32gb-ai-llm-performance-guide-2026-benchmarks/)
- RTX 6000 Ada Spheron guide: [Spheron](https://www.spheron.network/blog/nvidia-rtx-6000-ada-generation-guide/)
- M3 Ultra M4 Max LLM 2026: [insiderllm](https://insiderllm.com/guides/m4-max-ultra-local-llms-apple-silicon/)
- Thunder Compute H100 pricing: [Thunder](https://www.thundercompute.com/blog/nvidia-h100-pricing)
- Thunder Compute H200 pricing: [Thunder](https://www.thundercompute.com/blog/nvidia-h200-pricing)
- Spheron 2026 cloud pricing: [Spheron](https://www.spheron.network/blog/gpu-cloud-pricing-comparison-2026/)
- Vast.ai live prices: [Vast](https://vast.ai/pricing)
- tech-insider Blackwell pricing: [tech-insider.org](https://tech-insider.org/nvidia-blackwell-gpu-pricing/)
- NVIDIA FP8 introduction: [NVIDIA dev blog](https://developer.nvidia.com/blog/floating-point-8-an-introduction-to-efficient-lower-precision-ai-training/)
- LMSys Unified FP8 RL: [lmsys.org 2025-11-25](https://www.lmsys.org/blog/2025-11-25-fp8-rl/)
- NeMo Sequence Packing: [NVIDIA NeMo](https://docs.nvidia.com/nemo-framework/user-guide/24.12/nemotoolkit/features/optimizations/sequence_packing.html)
- Unsloth gradient accumulation fix: [Unsloth blog](https://unsloth.ai/blog/gradient)
- SkyPilot Managed Jobs: [skypilot docs](https://docs.skypilot.co/en/latest/examples/managed-jobs.html)
- lm-evaluation-harness: [EleutherAI GitHub](https://github.com/EleutherAI/lm-evaluation-harness)

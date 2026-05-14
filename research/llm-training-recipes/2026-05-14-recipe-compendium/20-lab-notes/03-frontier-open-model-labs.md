---
date: 2026-05-14
type: lab-note
purpose: "Qwen/DeepSeek/Hugging Face 외 프론티어 및 오픈 모델 랩의 training recipe 공개도를 정리한다."
scope: "Meta, Google, Mistral, Cohere, NVIDIA, Microsoft, Databricks/MosaicML, xAI, Apple, AI2"
---

# 03 - Frontier / Open Model Labs

## 비교 기준

- `매우 높음`: 데이터/코드/config/log/checkpoint까지 재현 가능에 가까움.
- `높음`: 단계, 토큰, 아키텍처, 일부 hyperparameter 공개. 데이터 원본은 불완전.
- `중간`: model card/technical report 수준.
- `낮음`: 평가/마케팅/weights 중심.

## Inventory

| 모델/랩 | 공식 출처 | 공개도 | 실무 인사이트 |
|---|---|---:|---|
| Meta Llama 3 / Llama 3.1 | [The Llama 3 Herd of Models](https://arxiv.org/abs/2407.21783), [[../00-assets/pdfs/meta-llama3-herd-2407.21783.pdf|PDF]], [Llama 3.1 model card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md) | 높음 | 15T+ tokens, 405B dense, 128K context, GQA, SFT/RS/DPO 반복, 25M+ synthetic fine-tuning examples. 데이터 구성과 로그는 비공개. [AI 판단] dense 안정성 + 반복 post-training + 큰 모델로 작은 모델 개선 패턴이 핵심. |
| Meta Llama 2 | [arXiv 2307.09288](https://arxiv.org/abs/2307.09288), [[../00-assets/pdfs/meta-llama2-2307.09288.pdf|PDF]] | 높음 | SFT 후 rejection sampling + PPO RLHF. helpfulness/safety reward model과 safety tuning tradeoff 참고. |
| Google Gemma 3 / Gemma 2 | [Gemma 3](https://arxiv.org/abs/2503.19786), [[../00-assets/pdfs/google-gemma3-2503.19786.pdf|PDF]], [Gemma 2](https://arxiv.org/abs/2408.00118), [[../00-assets/pdfs/google-gemma2-2408.00118.pdf|PDF]] | 높음 | Gemma 3는 multilingual/multimodal, local/global attention, distillation, post-training. [AI 판단] small model에서는 teacher distillation + tokenizer/multilingual mix + long-context KV 절감 설계가 재사용 가치 큼. |
| Google Gemini 1.0 / 1.5 | [Gemini 1.0](https://arxiv.org/abs/2312.11805), [[../00-assets/pdfs/google-gemini-2312.11805.pdf|PDF]], [Gemini 1.5](https://arxiv.org/abs/2403.05530), [[../00-assets/pdfs/google-gemini15-2403.05530.pdf|PDF]] | 낮음 | multimodal/long-context 평가와 안전성 분석은 풍부하지만 모델 크기, data mix, optimizer, compute는 제한적. |
| Mistral 7B / Mixtral 8x7B | [Mistral 7B](https://arxiv.org/abs/2310.06825), [[../00-assets/pdfs/mistral-7b-2310.06825.pdf|PDF]], [Mixtral](https://arxiv.org/abs/2401.04088), [[../00-assets/pdfs/mistral-mixtral-2401.04088.pdf|PDF]], [blog](https://mistral.ai/news/mixtral-of-experts) | 중간-낮음 | GQA/SWA, 32K context, sparse MoE, top-2 experts. 데이터/토큰/optimizer는 거의 없음. [AI 판단] recipe보다 active parameter latency/quality tradeoff 참고. |
| Cohere Command A | [arXiv 2504.00698](https://arxiv.org/abs/2504.00698), [[../00-assets/pdfs/cohere-command-a-2504.00698.pdf|PDF]], [official PDF](https://cohere.com/research/papers/command-a-technical-report.pdf) | 높음 | 111B, enterprise languages, long-context stages, SFT Soup, RL experts, model merging, DPO/IPO/SLiC. [AI 판단] enterprise/RAG/tool-use post-training 운영법이 실무적이다. |
| NVIDIA Nemotron-4 340B | [arXiv 2406.11704](https://arxiv.org/abs/2406.11704), [[../00-assets/pdfs/nvidia-nemotron4-340b-2406.11704.pdf|PDF]], [NVIDIA page](https://research.nvidia.com/publication/2024-06_nemotron-4-340b) | 높음 | 9T tokens, 8T pretraining + 1T continued training, 98%+ synthetic alignment data, synthetic data pipeline 공개. |
| NVIDIA Nemotron 3 Nano / Super | [Nano PDF](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Nano-Technical-Report.pdf), [[../00-assets/pdfs/nvidia-nemotron3-nano-2025-12.pdf|PDF]], [Super PDF](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Super-Technical-Report.pdf), [[../00-assets/pdfs/nvidia-nemotron3-super-2026-03.pdf|PDF]] | 매우 높음 | Nano는 31.6B total/3.2B active, 25T tokens, hybrid Mamba-Transformer MoE, 1M context, recipe/code/대부분 데이터 공개. Super는 120B total/12B active, NVFP4, LatentMoE. [AI 판단] 2026 기준 공개 recipe 품질 최상위권. |
| Microsoft Phi-3 / Phi-4 / Phi-4-Mini | [Phi-3](https://arxiv.org/abs/2404.14219), [[../00-assets/pdfs/microsoft-phi3-2404.14219.pdf|PDF]], [Phi-4](https://arxiv.org/abs/2412.08905), [[../00-assets/pdfs/microsoft-phi4-2412.08905.pdf|PDF]], [Phi-4-Mini](https://arxiv.org/abs/2503.01743), [[../00-assets/pdfs/microsoft-phi4-mini-2503.01743.pdf|PDF]] | 높음 | filtered public web + synthetic, curriculum, DPO. [AI 판단] small model 성능은 compute보다 synthetic curriculum 품질이 좌우된다는 강한 사례. |
| Databricks DBRX | [blog](https://www.databricks.com/blog/introducing-dbrx-new-state-art-open-llm), [repo](https://github.com/databricks/dbrx), [model card](https://huggingface.co/databricks/dbrx-instruct) | 중간 | 12T curated tokens, 32K context, MoE, Composer/Streaming/Megablocks/LLM Foundry stack. [AI 판단] 모델보다 대규모 학습 플랫폼 구성 참고 가치가 큼. |
| MosaicML MPT | [MPT-7B](https://www.databricks.com/blog/mpt-7b), [MPT-30B](https://www.databricks.com/blog/mpt-30b), [LLM Foundry](https://github.com/mosaicml/llm-foundry) | 중간-높음 | MPT-7B는 1T text/code tokens, 9.5일, 약 $200K, training code/config 공개. [AI 판단] 최신 SOTA는 아니지만 open training stack의 역사적 기준점. |
| xAI Grok-1 | [model card](https://x.ai/news/grok/model-card), [GitHub](https://github.com/xai-org/grok-1) | 낮음 | weights/code Apache 2.0 제공, 학습 recipe는 거의 없음. [AI 판단] 학습법보다 대형 MoE architecture 관찰용. |
| Apple OpenELM / Apple Intelligence Foundation Models | [OpenELM](https://machinelearning.apple.com/research/openelm), [[../00-assets/pdfs/apple-openelm-2404.14619.pdf|PDF]], [Apple Intelligence Foundation Models](https://machinelearning.apple.com/research/apple-intelligence-foundation-language-models), [[../00-assets/pdfs/apple-afm-2407.21075.pdf|PDF]] | OpenELM 매우 높음 / AFM 높음 | OpenELM은 public datasets 약 1.8T tokens, CoreNet, configs, logs, checkpoints 공개. AFM은 server/on-device 모델, adapter/post-training 공개. |

## 요약 판단

[AI 판단] 실제로 다시 따라 만들 수 있는 recipe를 찾는다면 AI2 OLMo/OLMo 2, Apple OpenELM, NVIDIA Nemotron 3가 1순위다.

[AI 판단] Meta Llama 3, Google Gemma, Microsoft Phi, Cohere Command A는 학습 철학과 post-training 패턴을 배우기 좋지만 corpus와 exact config가 빠져 재현 recipe로 쓰기에는 제한이 있다.

[AI 판단] Mistral/Mixtral, xAI Grok, Gemini는 공식 자료가 있어도 학습 recipe보다 architecture, eval, 제품 방향 자료에 가깝다.

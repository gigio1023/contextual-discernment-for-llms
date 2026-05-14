---
date: 2026-05-14
type: source-map
purpose: "공개 LLM training recipe 자료를 PDF/URL, 공개도, 활용 가치 기준으로 정리한다."
scope: "2026-05-14 기준 확인한 공개 논문, technical report, official blog, model card, code repository"
---

# 2026-05-14 Source Map

## 공개도 기준

| 등급 | 의미 |
|------|------|
| 매우 높음 | 데이터/코드/config/log/checkpoint/eval 중 상당 부분이 공개되어 재현에 가깝게 접근 가능 |
| 높음 | 학습 단계, 토큰 수, 아키텍처, 일부 hyperparameter와 evaluation이 공개되지만 corpus/config 일부는 비공개 |
| 중간 | technical report/model card 수준의 구조와 훈련 흐름 공개 |
| 낮음 | 평가/제품 설명/가중치 중심이며 학습 recipe는 제한적 |

## Source Inventory

| 계열 | 1차 출처 | 로컬 PDF | 공개도 | recipe relevance |
|------|------|------|------|------|
| Hugging Face Smol Training Playbook | [HF Space](https://huggingface.co/spaces/HuggingFaceTB/smol-training-playbook) | [[../00-assets/pdfs/huggingface-smol-training-playbook.pdf|PDF]] | 높음 | SmolLM3 기준 목표 설정, data mixture, pretraining, post-training, infra 장애 대응까지 end-to-end playbook |
| Hugging Face SmolLM2 | [arXiv 2502.02737](https://arxiv.org/abs/2502.02737) | [[../00-assets/pdfs/hf-smollm2-2502.02737.pdf|PDF]] | 높음 | 1.7B 모델을 약 11T tokens로 overtrain하는 small-model data-centric recipe |
| Hugging Face FineWeb/FineWeb-Edu | [arXiv 2406.17557](https://arxiv.org/abs/2406.17557) | [[../00-assets/pdfs/hf-fineweb-2406.17557.pdf|PDF]] | 매우 높음 | Common Crawl filtering, dedup, educational classifier, ablation model 기반 데이터 품질 평가 |
| Hugging Face Nanotron/Ultra-Scale | [Nanotron GitHub](https://github.com/huggingface/nanotron), [Ultra-Scale Playbook](https://huggingface.co/spaces/nanotron/ultrascale-playbook) | URL only | 높음 | DP/TP/PP/expert parallelism, ZeRO, activation checkpointing, throughput/MFU 측정 |
| Hugging Face Open-R1 | [Open-R1 blog](https://huggingface.co/blog/open-r1), [GitHub](https://github.com/huggingface/open-r1) | URL only | 높음 | DeepSeek-R1 재현용 SFT/GRPO harness, reasoning dataset generation, eval scaffold |
| AI2 OLMo | [arXiv 2402.00838](https://arxiv.org/abs/2402.00838), [GitHub](https://github.com/allenai/OLMo) | [[../00-assets/pdfs/ai2-olmo-2402.00838.pdf|PDF]] | 매우 높음 | Dolma, code, eval, logs, intermediate checkpoints를 공개한 base pretraining 기준점 |
| AI2 OLMo 2 | [arXiv 2501.00656](https://arxiv.org/abs/2501.00656) | [[../00-assets/pdfs/ai2-olmo2-2501.00656.pdf|PDF]] | 매우 높음 | Dolmino mix, curriculum, annealing, model souping, Tülu 3 post-training 연결 |
| AI2 OLMoE | [arXiv 2409.02060](https://arxiv.org/abs/2409.02060) | [[../00-assets/pdfs/ai2-olmoe-2409.02060.pdf|PDF]] | 높음 | Sparse MoE open recipe |
| AI2 Tülu 3 | [arXiv 2411.15124](https://arxiv.org/abs/2411.15124), [Open-Instruct](https://github.com/allenai/open-instruct) | [[../00-assets/pdfs/ai2-tulu3-2411.15124.pdf|PDF]] | 매우 높음 | SFT, DPO, RLVR, decontamination, eval을 묶은 open post-training recipe |
| Qwen | [arXiv 2309.16609](https://arxiv.org/abs/2309.16609) | [[../00-assets/pdfs/qwen-2309.16609.pdf|PDF]] | 중간 | 초기 Qwen tokenizer, architecture, SFT/RLHF/PPO 흐름 |
| Qwen2 | [arXiv 2407.10671](https://arxiv.org/abs/2407.10671) | [[../00-assets/pdfs/qwen2-2407.10671.pdf|PDF]] | 높음 | 7T tokens, dense/MoE, 32K SFT, offline/online DPO |
| Qwen2.5 | [arXiv 2412.15115](https://arxiv.org/abs/2412.15115), [Qwen blog](https://qwenlm.github.io/blog/qwen2.5/) | [[../00-assets/pdfs/qwen2.5-2412.15115.pdf|PDF]] | 높음 | 18T tokens, 1M+ SFT, DPO pairs, online RL/GRPO, coder/math data reuse |
| Qwen2.5-Coder | [arXiv 2409.12186](https://arxiv.org/abs/2409.12186) | [[../00-assets/pdfs/qwen2.5-coder-2409.12186.pdf|PDF]] | 높음 | 5.5T code-specialist recipe, 70/20/10 code/text/math mixture, repo-level data |
| Qwen2.5-Math | [arXiv 2409.12122](https://arxiv.org/abs/2409.12122) | [[../00-assets/pdfs/qwen2.5-math-2409.12122.pdf|PDF]] | 높음 | Math continuous pretraining, RM iteration, GRPO, CoT/PoT/TIR |
| Qwen3 | [arXiv 2505.09388](https://arxiv.org/abs/2505.09388), [Qwen blog](https://qwenlm.github.io/blog/qwen3/) | [[../00-assets/pdfs/qwen3-2505.09388.pdf|PDF]] | 높음 | Long-CoT cold start, reasoning RL, thinking mode fusion, general RL |
| Qwen3.6 | [Qwen/Qwen3.6-35B-A3B model card](https://huggingface.co/Qwen/Qwen3.6-35B-A3B), [Qwen3.6 blog](https://qwen.ai/blog?id=qwen3.6-27b) | URL only | 중간 | Agentic Coding, Thinking Preservation, long-context serving guidance. 2026-05 기준 별도 technical report PDF 미확인 |
| Qwen3-Coder-Next | [arXiv 2603.00729](https://arxiv.org/abs/2603.00729), [GitHub](https://github.com/QwenLM/Qwen3-Coder) | [[../00-assets/pdfs/qwen3-coder-next-2603.00729.pdf|PDF]] | 높음 | executable software tasks, FIM, agent trajectories, GRPO, expert distillation |
| DeepSeek LLM | [arXiv 2401.02954](https://arxiv.org/abs/2401.02954), [GitHub](https://github.com/deepseek-ai/DeepSeek-LLM) | [[../00-assets/pdfs/deepseek-llm-2401.02954.pdf|PDF]] | 높음 | 2T tokens, 1.5M SFT, helpful mix에 math/code 포함, DPO |
| DeepSeek-Coder | [arXiv 2401.14196](https://arxiv.org/abs/2401.14196), [GitHub](https://github.com/deepseek-ai/DeepSeek-Coder) | [[../00-assets/pdfs/deepseek-coder-2401.14196.pdf|PDF]] | 높음 | project-level code corpus, dependency ordering, FIM, 87/10/3 code/NL mixture |
| DeepSeekMath | [arXiv 2402.03300](https://arxiv.org/abs/2402.03300), [GitHub](https://github.com/deepseek-ai/DeepSeek-Math) | [[../00-assets/pdfs/deepseekmath-2402.03300.pdf|PDF]] | 높음 | fastText math data mining, 56/34/10 math/code/NL mixture, GRPO |
| DeepSeek-V2 | [arXiv 2405.04434](https://arxiv.org/abs/2405.04434) | [[../00-assets/pdfs/deepseek-v2-2405.04434.pdf|PDF]] | 높음 | MLA + DeepSeekMoE, SFT 후 GRPO, efficient MoE |
| DeepSeek-Coder-V2 | [arXiv 2406.11931](https://arxiv.org/abs/2406.11931) | [[../00-assets/pdfs/deepseek-coder-v2-2406.11931.pdf|PDF]] | 높음 | 60/10/30 code/math/NL, test/compiler/RM reward, 128K context |
| DeepSeek-V3 | [arXiv 2412.19437](https://arxiv.org/abs/2412.19437), [GitHub](https://github.com/deepseek-ai/DeepSeek-V3) | [[../00-assets/pdfs/deepseek-v3-2412.19437.pdf|PDF]] | 높음 | FP8 training, DualPipe, MTP, rule/model RM, reasoning distillation |
| DeepSeek-R1 | [arXiv 2501.12948](https://arxiv.org/abs/2501.12948), [GitHub](https://github.com/deepseek-ai/DeepSeek-R1) | [[../00-assets/pdfs/deepseek-r1-2501.12948.pdf|PDF]] | 높음 | cold-start SFT, reasoning RL, rejection sampling, 800K SFT, second RL |
| DeepSeek-V3.2 | [arXiv 2512.02556](https://arxiv.org/abs/2512.02556), [official release](https://api-docs.deepseek.com/news/news251201) | [[../00-assets/pdfs/deepseek-v3.2-2512.02556.pdf|PDF]] | 높음 | sparse attention, continued pretraining, specialist distillation, mixed GRPO, agentic synthesis |
| Meta Llama 2 | [arXiv 2307.09288](https://arxiv.org/abs/2307.09288) | [[../00-assets/pdfs/meta-llama2-2307.09288.pdf|PDF]] | 높음 | SFT, rejection sampling, PPO RLHF, safety tuning |
| Meta Llama 3/3.1 | [arXiv 2407.21783](https://arxiv.org/abs/2407.21783), [model card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md) | [[../00-assets/pdfs/meta-llama3-herd-2407.21783.pdf|PDF]] | 높음 | 15T+ pretraining, 405B teacher, SFT/RS/DPO/PPO style iterative post-training |
| Google Gemma | [arXiv 2403.08295](https://arxiv.org/abs/2403.08295) | [[../00-assets/pdfs/google-gemma-2403.08295.pdf|PDF]] | 높음 | open model report, training/eval overview |
| Google Gemma 2 | [arXiv 2408.00118](https://arxiv.org/abs/2408.00118) | [[../00-assets/pdfs/google-gemma2-2408.00118.pdf|PDF]] | 높음 | distillation and post-training overview |
| Google Gemma 3 | [arXiv 2503.19786](https://arxiv.org/abs/2503.19786) | [[../00-assets/pdfs/google-gemma3-2503.19786.pdf|PDF]] | 높음 | multilingual/multimodal, teacher distillation, post-training |
| Google Gemini 1.0 | [arXiv 2312.11805](https://arxiv.org/abs/2312.11805) | [[../00-assets/pdfs/google-gemini-2312.11805.pdf|PDF]] | 낮음 | multimodal/long-context/safety eval 참고, detailed recipe 제한 |
| Google Gemini 1.5 | [arXiv 2403.05530](https://arxiv.org/abs/2403.05530) | [[../00-assets/pdfs/google-gemini15-2403.05530.pdf|PDF]] | 낮음 | long-context evaluation design 참고 |
| Mistral 7B | [arXiv 2310.06825](https://arxiv.org/abs/2310.06825) | [[../00-assets/pdfs/mistral-7b-2310.06825.pdf|PDF]] | 중간-낮음 | GQA/SWA/architecture reference |
| Mixtral 8x7B | [arXiv 2401.04088](https://arxiv.org/abs/2401.04088), [Mistral blog](https://mistral.ai/news/mixtral-of-experts) | [[../00-assets/pdfs/mistral-mixtral-2401.04088.pdf|PDF]] | 중간-낮음 | sparse MoE active-parameter tradeoff |
| Cohere Command A | [arXiv 2504.00698](https://arxiv.org/abs/2504.00698), [official PDF](https://cohere.com/research/papers/command-a-technical-report.pdf) | [[../00-assets/pdfs/cohere-command-a-2504.00698.pdf|PDF]] | 높음 | enterprise/RAG/tool-use post-training, SFT Soup, RL experts, merging |
| NVIDIA Nemotron-4 340B | [arXiv 2406.11704](https://arxiv.org/abs/2406.11704), [NVIDIA page](https://research.nvidia.com/publication/2024-06_nemotron-4-340b) | [[../00-assets/pdfs/nvidia-nemotron4-340b-2406.11704.pdf|PDF]] | 높음 | synthetic data generation, reward model, 98%+ synthetic alignment data |
| NVIDIA Nemotron 3 Nano | [NVIDIA PDF](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Nano-Technical-Report.pdf) | [[../00-assets/pdfs/nvidia-nemotron3-nano-2025-12.pdf|PDF]] | 매우 높음 | 2026 기준 공개 recipe 품질 최상위권, code/data 공개 폭 넓음 |
| NVIDIA Nemotron 3 Super | [NVIDIA PDF](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Super-Technical-Report.pdf) | [[../00-assets/pdfs/nvidia-nemotron3-super-2026-03.pdf|PDF]] | 매우 높음 | large MoE open recipe and NVFP4/LatentMoE reference |
| NVIDIA HelpSteer2 | [arXiv 2406.08673](https://arxiv.org/abs/2406.08673) | [[../00-assets/pdfs/nvidia-helpsteer2-2406.08673.pdf|PDF]] | 높음 | multi-attribute reward model dataset |
| NVIDIA HelpSteer2-Preference | [arXiv 2410.01257](https://arxiv.org/abs/2410.01257) | [[../00-assets/pdfs/nvidia-helpsteer2-preference-2410.01257.pdf|PDF]] | 높음 | rating + preference reward model extension |
| Microsoft Phi-3 | [arXiv 2404.14219](https://arxiv.org/abs/2404.14219) | [[../00-assets/pdfs/microsoft-phi3-2404.14219.pdf|PDF]] | 높음 | data quality, filtered web, synthetic data for small models |
| Microsoft Phi-4 | [arXiv 2412.08905](https://arxiv.org/abs/2412.08905), [Microsoft Research](https://www.microsoft.com/en-us/research/publication/phi-4-technical-report/) | [[../00-assets/pdfs/microsoft-phi4-2412.08905.pdf|PDF]] | 높음 | synthetic curriculum 중심 small-model recipe |
| Microsoft Phi-4-Mini | [arXiv 2503.01743](https://arxiv.org/abs/2503.01743) | [[../00-assets/pdfs/microsoft-phi4-mini-2503.01743.pdf|PDF]] | 높음 | compact model recipe |
| Databricks DBRX | [DBRX blog](https://www.databricks.com/blog/introducing-dbrx-new-state-art-open-llm), [repo](https://github.com/databricks/dbrx), [model card](https://huggingface.co/databricks/dbrx-instruct) | URL only | 중간 | Composer/Streaming/Megablocks/LLM Foundry stack, 12T curated tokens |
| MosaicML MPT | [MPT-7B blog](https://www.databricks.com/blog/mpt-7b), [MPT-30B blog](https://www.databricks.com/blog/mpt-30b), [LLM Foundry](https://github.com/mosaicml/llm-foundry) | URL only | 중간-높음 | open training stack의 역사적 기준점 |
| xAI Grok-1 | [model card](https://x.ai/news/grok/model-card), [GitHub](https://github.com/xai-org/grok-1) | URL only | 낮음 | weights/code 공개 중심, training recipe 제한 |
| Apple OpenELM | [Apple research](https://machinelearning.apple.com/research/openelm), [arXiv 2404.14619](https://arxiv.org/abs/2404.14619) | [[../00-assets/pdfs/apple-openelm-2404.14619.pdf|PDF]] | 매우 높음 | public datasets, CoreNet, configs, logs, checkpoints |
| Apple Intelligence Foundation Models | [Apple research](https://machinelearning.apple.com/research/apple-intelligence-foundation-language-models), [arXiv 2407.21075](https://arxiv.org/abs/2407.21075) | [[../00-assets/pdfs/apple-afm-2407.21075.pdf|PDF]] | 높음 | on-device/server 모델, adapter/post-training/productization reference |
| OpenAI InstructGPT | [arXiv 2203.02155](https://arxiv.org/abs/2203.02155) | [[../00-assets/pdfs/openai-instructgpt-2203.02155.pdf|PDF]] | 높음 | SFT demonstration, reward model ranking, PPO, PPO-ptx baseline |
| OpenAI GPT-4 | [arXiv 2303.08774](https://arxiv.org/abs/2303.08774) | [[../00-assets/pdfs/openai-gpt4-technical-report-2303.08774.pdf|PDF]] | 낮음 | eval/safety/scaling behavior reference, recipe 제한 |
| Anthropic Constitutional AI | [arXiv 2212.08073](https://arxiv.org/abs/2212.08073) | [[../00-assets/pdfs/anthropic-constitutional-ai-2212.08073.pdf|PDF]] | 높음 | principle-based self-critique, RLAIF, AI preference model |
| DPO | [arXiv 2305.18290](https://arxiv.org/abs/2305.18290) | [[../00-assets/pdfs/dpo-2305.18290.pdf|PDF]] | 높음 | reward-model-free preference tuning baseline |
| Unpacking DPO and PPO | [arXiv 2406.09279](https://arxiv.org/abs/2406.09279) | [[../00-assets/pdfs/unpacking-dpo-ppo-2406.09279.pdf|PDF]] | 높음 | preference data, algorithm, reward model, policy prompts의 영향 분리 |
| SimPO | [arXiv 2405.14734](https://arxiv.org/abs/2405.14734) | [[../00-assets/pdfs/simpo-2405.14734.pdf|PDF]] | 높음 | reference-free preference optimization |
| KTO | [arXiv 2402.01306](https://arxiv.org/abs/2402.01306) | [[../00-assets/pdfs/kto-2402.01306.pdf|PDF]] | 높음 | binary desirability signal 기반 preference optimization |
| ORPO | [arXiv 2403.07691](https://arxiv.org/abs/2403.07691) | [[../00-assets/pdfs/orpo-2403.07691.pdf|PDF]] | 높음 | SFT와 preference odds-ratio를 결합 |
| DAPO | [arXiv 2503.14476](https://arxiv.org/abs/2503.14476) | [[../00-assets/pdfs/dapo-2503.14476.pdf|PDF]] | 높음 | Qwen2.5-32B 기반 large-scale RLVR, Clip-Higher, dynamic sampling |

## Source Quality Takeaways

[AI 판단] 실제 재현 recipe로 우선 읽을 자료는 OLMo/OLMo 2, OpenELM, FineWeb, Tülu 3/Open-Instruct, Nemotron 3, SmolLM2/Smol Training Playbook이다.

[AI 판단] Qwen/DeepSeek은 exact corpus나 일부 config가 닫혀 있어 완전 재현은 어렵지만, specialist training에서도 code/math/general replay를 유지하는 패턴과 reasoning RL staging을 배우기 가장 좋다.

[AI 판단] Llama/Gemma/Phi/Command A/Nemotron-4는 학습 철학과 post-training pipeline을 배우기 좋다. 다만 “내가 그대로 돌릴 수 있는 recipe”로 착각하면 안 된다.

[AI 판단] Gemini/GPT-4/Grok/Mistral 계열은 학습 레시피보다 architecture, eval, product constraint, release policy 참고 가치가 더 크다.

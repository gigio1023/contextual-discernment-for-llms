---
date: 2026-05-14
type: source-map
purpose: "Map public LLM training recipe sources by PDF/URL status, openness, and project relevance."
scope: "Public papers, technical reports, official blogs, model cards, and code repositories checked as of 2026-05-14."
---

# 2026-05-14 Source Map

## Openness Scale

| Grade | Meaning |
|------|------|
| Very high | Enough data, code, configs, logs, checkpoints, or eval detail is public to approach reproduction. |
| High | Training stages, token counts, architecture, selected hyperparameters, and evaluation are public, but some corpus/config detail remains closed. |
| Medium | Technical report or model-card level training flow. |
| Low | Mostly evaluation, product description, or weights; limited training-recipe detail. |

## Source Inventory

| Family | Primary source | Local PDF | Openness | Recipe relevance |
|------|------|------|------|------|
| Hugging Face Smol Training Playbook | [HF Space](https://huggingface.co/spaces/HuggingFaceTB/smol-training-playbook) | [[../00-assets/pdfs/huggingface-smol-training-playbook.pdf|PDF]] | High | End-to-end playbook for target selection, data mixture, pretraining, post-training, evaluation, and infrastructure failures. |
| Hugging Face SmolLM2 | [arXiv 2502.02737](https://arxiv.org/abs/2502.02737) | [[../00-assets/pdfs/hf-smollm2-2502.02737.pdf|PDF]] | High | Data-centric 1.7B small-model recipe with roughly 11T tokens. |
| Hugging Face FineWeb/FineWeb-Edu | [arXiv 2406.17557](https://arxiv.org/abs/2406.17557) | [[../00-assets/pdfs/hf-fineweb-2406.17557.pdf|PDF]] | Very high | Common Crawl filtering, deduplication, educational classifier, and ablation-based data evaluation. |
| Hugging Face Nanotron/Ultra-Scale | [Nanotron GitHub](https://github.com/huggingface/nanotron), [Ultra-Scale Playbook](https://huggingface.co/spaces/nanotron/ultrascale-playbook) | URL only | High | DP/TP/PP/expert parallelism, ZeRO, activation checkpointing, throughput, and MFU measurement. |
| Hugging Face Open-R1 | [Open-R1 blog](https://huggingface.co/blog/open-r1), [GitHub](https://github.com/huggingface/open-r1) | URL only | High | SFT/GRPO harness, reasoning dataset generation, and evaluation scaffold for DeepSeek-R1-style reproduction. |
| AI2 OLMo | [arXiv 2402.00838](https://arxiv.org/abs/2402.00838), [GitHub](https://github.com/allenai/OLMo) | [[../00-assets/pdfs/ai2-olmo-2402.00838.pdf|PDF]] | Very high | Dolma, code, eval, logs, and intermediate checkpoints for transparent base pretraining. |
| AI2 OLMo 2 | [arXiv 2501.00656](https://arxiv.org/abs/2501.00656) | [[../00-assets/pdfs/ai2-olmo2-2501.00656.pdf|PDF]] | Very high | Dolmino mix, curriculum, annealing, model souping, and Tülu 3 post-training path. |
| AI2 OLMoE | [arXiv 2409.02060](https://arxiv.org/abs/2409.02060) | [[../00-assets/pdfs/ai2-olmoe-2409.02060.pdf|PDF]] | High | Open sparse-MoE recipe. |
| AI2 Tülu 3 | [arXiv 2411.15124](https://arxiv.org/abs/2411.15124), [Open-Instruct](https://github.com/allenai/open-instruct) | [[../00-assets/pdfs/ai2-tulu3-2411.15124.pdf|PDF]] | Very high | Open post-training recipe covering SFT, DPO, RLVR, decontamination, and evaluation. |
| Qwen family | [Qwen](https://arxiv.org/abs/2309.16609), [Qwen2](https://arxiv.org/abs/2407.10671), [Qwen2.5](https://arxiv.org/abs/2412.15115), [Qwen3](https://arxiv.org/abs/2505.09388) | PDFs in `00-assets/pdfs/` | Medium-high | General pretraining and post-training progression, including DPO/GRPO, long-CoT, thinking-mode fusion, and coder/math data reuse. |
| Qwen coder/math | [Qwen2.5-Coder](https://arxiv.org/abs/2409.12186), [Qwen2.5-Math](https://arxiv.org/abs/2409.12122), [Qwen3-Coder-Next](https://arxiv.org/abs/2603.00729) | PDFs in `00-assets/pdfs/` | High | Specialist training with code/text/math replay, repo-level code, math verifiers, executable tasks, and agent trajectories. |
| Qwen3.6 | [Qwen3.6-35B-A3B model card](https://huggingface.co/Qwen/Qwen3.6-35B-A3B), [Qwen3.6 blog](https://qwen.ai/blog?id=qwen3.6-27b) | URL only | Medium | Agentic coding, thinking preservation, and long-context serving guidance; no separate technical-report PDF found as of May 2026. |
| DeepSeek family | [DeepSeek LLM](https://arxiv.org/abs/2401.02954), [Coder](https://arxiv.org/abs/2401.14196), [Math](https://arxiv.org/abs/2402.03300), [V2](https://arxiv.org/abs/2405.04434), [Coder-V2](https://arxiv.org/abs/2406.11931), [V3](https://arxiv.org/abs/2412.19437), [R1](https://arxiv.org/abs/2501.12948), [V3.2](https://arxiv.org/abs/2512.02556) | PDFs in `00-assets/pdfs/` | High | Efficient MoE/MLA training, code/math/general replay, GRPO, FP8/DualPipe, reasoning RL, rejection sampling, and agentic synthesis. |
| Meta Llama 2/3 | [Llama 2](https://arxiv.org/abs/2307.09288), [Llama 3 Herd](https://arxiv.org/abs/2407.21783) | PDFs in `00-assets/pdfs/` | High | SFT, rejection sampling, PPO/DPO-style iterative post-training, safety tuning, and synthetic data. |
| Google Gemma/Gemini | [Gemma](https://arxiv.org/abs/2403.08295), [Gemma 2](https://arxiv.org/abs/2408.00118), [Gemma 3](https://arxiv.org/abs/2503.19786), Gemini reports | PDFs in `00-assets/pdfs/` | Gemma high; Gemini low | Gemma is useful for distillation and post-training; Gemini is more useful for evaluation and long-context product constraints than recipe detail. |
| Mistral / Mixtral | [Mistral 7B](https://arxiv.org/abs/2310.06825), [Mixtral](https://arxiv.org/abs/2401.04088) | PDFs in `00-assets/pdfs/` | Medium-low | Architecture reference for GQA/SWA and sparse MoE active-parameter tradeoffs. |
| Cohere Command A | [arXiv 2504.00698](https://arxiv.org/abs/2504.00698), [official PDF](https://cohere.com/research/papers/command-a-technical-report.pdf) | [[../00-assets/pdfs/cohere-command-a-2504.00698.pdf|PDF]] | High | Enterprise/RAG/tool-use post-training, SFT Soup, RL experts, and model merging. |
| NVIDIA Nemotron / HelpSteer | [Nemotron-4 340B](https://arxiv.org/abs/2406.11704), Nemotron 3 reports, HelpSteer2 papers | PDFs in `00-assets/pdfs/` | High to very high | Synthetic alignment data, reward modeling, open recipes, and strong public documentation for 2026-era training. |
| Microsoft Phi | [Phi-3](https://arxiv.org/abs/2404.14219), [Phi-4](https://arxiv.org/abs/2412.08905), [Phi-4-Mini](https://arxiv.org/abs/2503.01743) | PDFs in `00-assets/pdfs/` | High | Small-model training driven by filtered web data, synthetic data, curriculum, and DPO. |
| Databricks / MosaicML | [DBRX blog](https://www.databricks.com/blog/introducing-dbrx-new-state-art-open-llm), [LLM Foundry](https://github.com/mosaicml/llm-foundry) | URL only | Medium | Large-scale open training stack, Composer, Streaming, Megablocks, and curated-token pipelines. |
| xAI Grok-1 | [model card](https://x.ai/news/grok/model-card), [GitHub](https://github.com/xai-org/grok-1) | URL only | Low | Large MoE architecture and weights/code release; limited recipe detail. |
| Apple OpenELM / AFM | [OpenELM](https://machinelearning.apple.com/research/openelm), [Apple Intelligence Foundation Models](https://machinelearning.apple.com/research/apple-intelligence-foundation-language-models) | PDFs in `00-assets/pdfs/` | OpenELM very high; AFM high | Public datasets, CoreNet, configs, logs, checkpoints, and adapter/post-training references. |
| Alignment methods | InstructGPT, Constitutional AI, DPO, Unpacking DPO/PPO, SimPO, KTO, ORPO, DAPO | PDFs in `00-assets/pdfs/` | High | Preference optimization, RLAIF, RLVR, and large-scale RL stabilization methods. |

## Source Quality Takeaways

The best executable recipe references are OLMo/OLMo 2, OpenELM, FineWeb, Tülu 3/Open-Instruct, Nemotron 3, SmolLM2, and the Smol Training Playbook.

Qwen and DeepSeek are less fully reproducible because exact corpora and some configs are closed, but they are the most useful references for specialist retention, reasoning RL staging, and agentic coding.

Llama, Gemma, Phi, Command A, and Nemotron-4 are strong sources for training philosophy and post-training pipelines, but should not be mistaken for fully runnable recipes.

Gemini, GPT-4, Grok, and parts of Mistral/Mixtral are more useful for architecture, evaluation, product constraints, and release policy than for step-by-step training.

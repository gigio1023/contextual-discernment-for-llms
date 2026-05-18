---
date: 2026-05-14
type: lab-note
purpose: "Summarize how much training-recipe detail is public for frontier and open-model labs outside Qwen, DeepSeek, Hugging Face, and AI2."
scope: "Meta, Google, Mistral, Cohere, NVIDIA, Microsoft, Databricks/MosaicML, xAI, Apple, and AI2."
---

# 03 - Frontier / Open Model Labs

## Comparison Scale

- `Very high`: enough public data/code/config/log/checkpoint detail to approach reproduction.
- `High`: training stages, token counts, architecture, selected hyperparameters, and evaluation are public, but corpus/config details remain incomplete.
- `Medium`: model-card or technical-report level detail.
- `Low`: mostly evaluation, product description, or weights, with little training recipe detail.

## Inventory

| Model / lab | Official sources | Openness | Practical insight |
|---|---|---:|---|
| Meta Llama 3 / Llama 3.1 | [The Llama 3 Herd of Models](https://arxiv.org/abs/2407.21783), [[../00-assets/pdfs/meta-llama3-herd-2407.21783.pdf|PDF]], [Llama 3.1 model card](https://github.com/meta-llama/llama-models/blob/main/models/llama3_1/MODEL_CARD.md) | High | 15T+ tokens, 405B dense teacher, 128K context, GQA, repeated SFT/RS/DPO, and 25M+ synthetic fine-tuning examples. Data composition and logs remain closed. The reusable pattern is stable dense training plus iterative post-training and large-model-to-small-model improvement. |
| Meta Llama 2 | [arXiv 2307.09288](https://arxiv.org/abs/2307.09288), [[../00-assets/pdfs/meta-llama2-2307.09288.pdf|PDF]] | High | SFT followed by rejection sampling and PPO-style RLHF. Useful for helpfulness/safety reward modeling and safety-tuning tradeoffs. |
| Google Gemma 3 / Gemma 2 | [Gemma 3](https://arxiv.org/abs/2503.19786), [[../00-assets/pdfs/google-gemma3-2503.19786.pdf|PDF]], [Gemma 2](https://arxiv.org/abs/2408.00118), [[../00-assets/pdfs/google-gemma2-2408.00118.pdf|PDF]] | High | Gemma 3 covers multilingual/multimodal training, local/global attention, distillation, and post-training. For small models, the reusable lesson is teacher distillation plus careful tokenizer, multilingual mix, and long-context KV-efficiency design. |
| Google Gemini 1.0 / 1.5 | [Gemini 1.0](https://arxiv.org/abs/2312.11805), [[../00-assets/pdfs/google-gemini-2312.11805.pdf|PDF]], [Gemini 1.5](https://arxiv.org/abs/2403.05530), [[../00-assets/pdfs/google-gemini15-2403.05530.pdf|PDF]] | Low | Rich multimodal, long-context, and safety evaluation material, but limited model-size, data-mix, optimizer, and compute detail. |
| Mistral 7B / Mixtral 8x7B | [Mistral 7B](https://arxiv.org/abs/2310.06825), [[../00-assets/pdfs/mistral-7b-2310.06825.pdf|PDF]], [Mixtral](https://arxiv.org/abs/2401.04088), [[../00-assets/pdfs/mistral-mixtral-2401.04088.pdf|PDF]], [blog](https://mistral.ai/news/mixtral-of-experts) | Medium-low | Useful architecture references for GQA, SWA, 32K context, sparse MoE, and top-2 experts. Data, token count, and optimizer details are sparse. Treat these as architecture references, not full recipes. |
| Cohere Command A | [arXiv 2504.00698](https://arxiv.org/abs/2504.00698), [[../00-assets/pdfs/cohere-command-a-2504.00698.pdf|PDF]], [official PDF](https://cohere.com/research/papers/command-a-technical-report.pdf) | High | 111B model for enterprise languages, long-context stages, SFT Soup, RL experts, model merging, DPO/IPO/SLiC. Especially useful for enterprise, RAG, and tool-use post-training operations. |
| NVIDIA Nemotron-4 340B | [arXiv 2406.11704](https://arxiv.org/abs/2406.11704), [[../00-assets/pdfs/nvidia-nemotron4-340b-2406.11704.pdf|PDF]], [NVIDIA page](https://research.nvidia.com/publication/2024-06_nemotron-4-340b) | High | 9T tokens, 8T pretraining plus 1T continued training, 98%+ synthetic alignment data, and an explicit synthetic data pipeline. |
| NVIDIA Nemotron 3 Nano / Super | [Nano PDF](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Nano-Technical-Report.pdf), [[../00-assets/pdfs/nvidia-nemotron3-nano-2025-12.pdf|PDF]], [Super PDF](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-Super-Technical-Report.pdf), [[../00-assets/pdfs/nvidia-nemotron3-super-2026-03.pdf|PDF]] | Very high | Nano: 31.6B total / 3.2B active, 25T tokens, hybrid Mamba-Transformer MoE, 1M context, and broad release of recipe/code/data. Super: 120B total / 12B active, NVFP4, LatentMoE. These are among the strongest public recipe references as of 2026. |
| Microsoft Phi-3 / Phi-4 / Phi-4-Mini | [Phi-3](https://arxiv.org/abs/2404.14219), [[../00-assets/pdfs/microsoft-phi3-2404.14219.pdf|PDF]], [Phi-4](https://arxiv.org/abs/2412.08905), [[../00-assets/pdfs/microsoft-phi4-2412.08905.pdf|PDF]], [Phi-4-Mini](https://arxiv.org/abs/2503.01743), [[../00-assets/pdfs/microsoft-phi4-mini-2503.01743.pdf|PDF]] | High | Filtered public web, synthetic data, curriculum, and DPO. Strong evidence that small-model quality depends heavily on synthetic curriculum quality, not only compute. |
| Databricks DBRX | [blog](https://www.databricks.com/blog/introducing-dbrx-new-state-art-open-llm), [repo](https://github.com/databricks/dbrx), [model card](https://huggingface.co/databricks/dbrx-instruct) | Medium | 12T curated tokens, 32K context, MoE, Composer, Streaming, Megablocks, and LLM Foundry. More useful as a large-training-platform reference than a detailed model recipe. |
| MosaicML MPT | [MPT-7B](https://www.databricks.com/blog/mpt-7b), [MPT-30B](https://www.databricks.com/blog/mpt-30b), [LLM Foundry](https://github.com/mosaicml/llm-foundry) | Medium-high | MPT-7B used 1T text/code tokens over 9.5 days at roughly $200K, with training code/configs public. Not current SOTA, but a historically important open training-stack reference. |
| xAI Grok-1 | [model card](https://x.ai/news/grok/model-card), [GitHub](https://github.com/xai-org/grok-1) | Low | Apache 2.0 weights/code are available, but training recipe detail is minimal. Useful mainly for large MoE architecture inspection. |
| Apple OpenELM / Apple Intelligence Foundation Models | [OpenELM](https://machinelearning.apple.com/research/openelm), [[../00-assets/pdfs/apple-openelm-2404.14619.pdf|PDF]], [Apple Intelligence Foundation Models](https://machinelearning.apple.com/research/apple-intelligence-foundation-language-models), [[../00-assets/pdfs/apple-afm-2407.21075.pdf|PDF]] | OpenELM very high / AFM high | OpenELM uses roughly 1.8T public-dataset tokens and releases CoreNet, configs, logs, and checkpoints. AFM provides server/on-device model, adapter, and post-training references. |

## Summary Judgment

If the goal is a recipe that can actually be followed, AI2 OLMo/OLMo 2, Apple OpenELM, and NVIDIA Nemotron 3 are the first references to read.

Meta Llama 3, Google Gemma, Microsoft Phi, and Cohere Command A are useful for training philosophy and post-training patterns, but their missing corpus/config details limit reproducibility.

Mistral/Mixtral, xAI Grok, and Gemini are more useful for architecture, evaluation, product constraints, and release-policy context than for executable training recipes.

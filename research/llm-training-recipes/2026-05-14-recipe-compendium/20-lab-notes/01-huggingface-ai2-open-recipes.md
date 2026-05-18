---
date: 2026-05-14
type: lab-note
purpose: "Summarize public training recipes from Hugging Face and AI2."
scope: "Smol Training Playbook, SmolLM/SmolLM2/SmolLM3, FineWeb, Nanotron, OLMo, Tülu, Open-Instruct, and Open-R1."
---

# 01 - Hugging Face / AI2 Open Recipes

## Sources

| Source | Date | Primary source | Local PDF | What the recipe contributes |
|---|---:|---|---|---|
| The Smol Training Playbook | 2025-10-30 | [HF Space](https://huggingface.co/spaces/HuggingFaceTB/smol-training-playbook) | [[../00-assets/pdfs/huggingface-smol-training-playbook.pdf|PDF]] | End-to-end operational playbook using SmolLM3: target selection, architecture ablations, data mixture, 11T-token pretraining, post-training, evaluation, and GPU/storage failure handling. |
| SmolLM | 2024-07-16 | [HF blog](https://huggingface.co/blog/smollm) | URL only | SmolLM-Corpus, Cosmopedia v2, Python-Edu, FineWeb-Edu, 135M/360M/1.7B models, tokenizer, instruction tuning, DPO, LightEval, and HumanEval. |
| SmolLM2 | 2025-02-04 | [arXiv 2502.02737](https://arxiv.org/abs/2502.02737) | [[../00-assets/pdfs/hf-smollm2-2502.02737.pdf|PDF]] | Data-centric small-model recipe: roughly 11T tokens for a 1.7B model, FineMath, Stack-Edu, SmolTalk, multi-stage data rebalancing, SFT, and DPO. |
| SmolLM3 | 2025-07-08 | [HF blog](https://huggingface.co/blog/smollm3) | URL only | 3B multilingual, long-context, reasoning-oriented model with GQA, NoPE, intra-document masking, WSD, 11.2T-token three-stage pretraining, mid-training, and post-training. |
| Nanotron + Ultra-Scale Playbook | 2025 | [Nanotron](https://github.com/huggingface/nanotron), [Ultra-Scale Playbook](https://huggingface.co/spaces/nanotron/ultrascale-playbook) | URL only | Practical scaling guidance for DP/TP/PP 3D parallelism, expert parallelism, ZeRO-1, activation checkpointing, throughput/MFU, and 512-GPU scaling. |
| FineWeb/FineWeb-Edu | 2024-06-25 | [arXiv 2406.17557](https://arxiv.org/abs/2406.17557) | [[../00-assets/pdfs/hf-fineweb-2406.17557.pdf|PDF]] | Common Crawl pipeline for 15T-token FineWeb and 1.3T-token FineWeb-Edu, including WARC extraction, filtering, deduplication, and ablations. |
| Tülu 3 | 2024-11-22 | [arXiv 2411.15124](https://arxiv.org/abs/2411.15124), [AI2 technical post](https://allenai.org/blog/tulu-3-technical) | [[../00-assets/pdfs/ai2-tulu3-2411.15124.pdf|PDF]] | Open post-training pipeline: prompt curation/synthesis, SFT, DPO, off-policy and on-policy preference data, RLVR, decontamination, and standardized evaluation. |
| Open-Instruct | ongoing | [GitHub](https://github.com/allenai/open-instruct), [docs](https://allenai.github.io/open-instruct/) | URL only | Runnable SFT/DPO/RLVR/GRPO/PPO code, dataset mixer, Beaker/Ray/vLLM integration, decontamination, and OLMES evaluation. |
| OLMo | 2024-02-01 | [arXiv 2402.00838](https://arxiv.org/abs/2402.00838), [GitHub](https://github.com/allenai/OLMo) | [[../00-assets/pdfs/ai2-olmo-2402.00838.pdf|PDF]] | Transparent base pretraining with Dolma, decoder-only architecture, FSDP, AdamW, W&B logs, intermediate checkpoints, Catwalk, and Paloma evaluation. |
| OLMo 2 | 2024-12-31 | [arXiv 2501.00656](https://arxiv.org/abs/2501.00656), [AI2 blog](https://allenai.org/blog/olmo2) | [[../00-assets/pdfs/ai2-olmo2-2501.00656.pdf|PDF]] | OLMo-Mix/Dolmino-Mix, late-stage curriculum, annealing, model souping, and Tülu 3-based instruct/RLVR path. |
| OLMoE | 2024-09 | [arXiv 2409.02060](https://arxiv.org/abs/2409.02060) | [[../00-assets/pdfs/ai2-olmoe-2409.02060.pdf|PDF]] | Open sparse-MoE recipe. |
| Open-R1 | 2025-01-28 | [HF blog](https://huggingface.co/blog/open-r1), [GitHub](https://github.com/huggingface/open-r1) | URL only | DeepSeek-R1 reproduction project with SFT distillation, GRPO, Mixture-of-Thoughts, OpenR1-Math, CodeForces-CoTs, vLLM, TRL, and DeepSpeed. |

## Actionable Insights

1. Strong pretraining recipes define the target capability and evaluation suite before deciding model architecture. Smol Training Playbook and Tülu 3 both work backward from capability goals into data, training stages, and evaluation.
2. For small models, data quality and mixture timing can matter more than raw token volume. FineWeb-Edu, FineMath, and Stack-Edu show a repeated pattern: build classifier-filtered educational/code/math data, then introduce specialist data late or through annealing.
3. Loss curves are not enough for data and architecture decisions. SmolLM, OLMo, and FineWeb-style work bring downstream evaluation into the training loop and choose early-signal benchmarks deliberately.
4. Post-training should be treated as a pipeline rather than isolated SFT, preference tuning, or RL experiments. Tülu 3, Open-Instruct, and Open-R1 publish datasets, verifiers/rewards, evaluation, and infrastructure commands together.
5. Open-R1 is useful as a reasoning scaffold, but it should be treated as an active reproduction and experimentation project rather than a finished base-to-RL recipe.
6. Nanotron and the Ultra-Scale Playbook are the most directly useful infrastructure references. Throughput, GPU utilization, storage latency, and node health should be tracked as first-class training metrics.
7. The most reusable recipe sources combine paper, data mixture, config, code, evaluation, logs, and checkpoints. By that standard, OLMo/OLMo 2, Tülu 3/Open-Instruct, SmolLM2/3, and FineWeb are especially valuable.

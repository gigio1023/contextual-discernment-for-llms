---
date: 2026-05-14
type: lab-note
purpose: "Hugging Face와 AI2 중심의 공개 학습 레시피를 정리한다."
scope: "Smol Training Playbook, SmolLM/SmolLM2/SmolLM3, FineWeb, Nanotron, OLMo, Tülu, Open-Instruct, Open-R1"
---

# 01 - Hugging Face / AI2 Open Recipes

## Sources

| Source | 날짜 | 출처 | 로컬 PDF | recipe로 얻는 내용 |
|---|---:|---|---|---|
| The Smol Training Playbook | 2025-10-30 | [HF Space](https://huggingface.co/spaces/HuggingFaceTB/smol-training-playbook) | [[../00-assets/pdfs/huggingface-smol-training-playbook.pdf|PDF]] | SmolLM3를 예시로 목표 설정, architecture ablation, data mixture, 11T급 pretraining 운영, post-training, eval, GPU/storage 장애 대응까지 end-to-end 운영 지식 |
| SmolLM | 2024-07-16 | [HF blog](https://huggingface.co/blog/smollm) | URL only | SmolLM-Corpus, Cosmopedia v2, Python-Edu, FineWeb-Edu, 135M/360M/1.7B 모델, tokenizer, instruction tuning, DPO, LightEval/HumanEval |
| SmolLM2 | 2025-02-04 | [arXiv 2502.02737](https://arxiv.org/abs/2502.02737) | [[../00-assets/pdfs/hf-smollm2-2502.02737.pdf|PDF]] | 1.7B 모델을 약 11T tokens로 overtrain, FineMath/Stack-Edu/SmolTalk, multi-stage rebalancing, SFT/DPO |
| SmolLM3 | 2025-07-08 | [HF blog](https://huggingface.co/blog/smollm3) | URL only | 3B multilingual/long-context/reasoning 모델, GQA/NoPE/intra-document masking/WSD, 11.2T tokens 3-stage pretraining, mid-training, post-training |
| Nanotron + Ultra-Scale Playbook | 2025 | [Nanotron](https://github.com/huggingface/nanotron), [Ultra-Scale Playbook](https://huggingface.co/spaces/nanotron/ultrascale-playbook) | URL only | DP/TP/PP 3D parallelism, expert parallelism, ZeRO-1, activation checkpointing, throughput/MFU, 512 GPU scaling |
| FineWeb/FineWeb-Edu | 2024-06-25 | [arXiv 2406.17557](https://arxiv.org/abs/2406.17557) | [[../00-assets/pdfs/hf-fineweb-2406.17557.pdf|PDF]] | Common Crawl 96 snapshots 기반 15T token FineWeb, 1.3T FineWeb-Edu, WARC extraction/filtering/dedup/ablation |
| Tülu 3 | 2024-11-22 | [arXiv 2411.15124](https://arxiv.org/abs/2411.15124), [AI2 technical post](https://allenai.org/blog/tulu-3-technical) | [[../00-assets/pdfs/ai2-tulu3-2411.15124.pdf|PDF]] | Prompt curation/synthesis, SFT, DPO, off/on-policy preference data, RLVR, decontamination, standardized eval |
| Open-Instruct | ongoing | [GitHub](https://github.com/allenai/open-instruct), [docs](https://allenai.github.io/open-instruct/) | URL only | SFT/DPO/RLVR/GRPO/PPO 실행 코드, dataset mixer, Beaker/Ray/vLLM, decontamination, OLMES eval |
| OLMo | 2024-02-01 | [arXiv 2402.00838](https://arxiv.org/abs/2402.00838), [GitHub](https://github.com/allenai/OLMo) | [[../00-assets/pdfs/ai2-olmo-2402.00838.pdf|PDF]] | Dolma, decoder-only architecture, FSDP, AdamW, W&B logs, intermediate checkpoints, Catwalk/Paloma eval |
| OLMo 2 | 2024-12-31 | [arXiv 2501.00656](https://arxiv.org/abs/2501.00656), [AI2 blog](https://allenai.org/blog/olmo2) | [[../00-assets/pdfs/ai2-olmo2-2501.00656.pdf|PDF]] | OLMo-Mix/Dolmino-Mix, late-stage curriculum, annealing, model souping, Tülu 3 기반 instruct/RLVR |
| OLMoE | 2024-09 | [arXiv 2409.02060](https://arxiv.org/abs/2409.02060) | [[../00-assets/pdfs/ai2-olmoe-2409.02060.pdf|PDF]] | open sparse MoE recipe |
| Open-R1 | 2025-01-28 | [HF blog](https://huggingface.co/blog/open-r1), [GitHub](https://github.com/huggingface/open-r1) | URL only | DeepSeek-R1 reproduction project, SFT distillation, GRPO, Mixture-of-Thoughts, OpenR1-Math, CodeForces-CoTs, vLLM/TRL/DeepSpeed |

## Actionable Insights

1. [AI 판단] 좋은 pretraining recipe는 모델 구조보다 먼저 target capability와 eval suite를 정한다. Smol Training Playbook과 Tülu 3는 목표를 정한 뒤 데이터/학습 단계/eval을 역순으로 맞춘다.
2. [AI 판단] small model에서는 raw token scale보다 data quality와 mixture timing의 영향이 크다. FineWeb-Edu, FineMath, Stack-Edu처럼 classifier-filtered educational/code/math 데이터를 만들고, specialized data는 late-stage 또는 annealing에 넣는 패턴이 반복된다.
3. [AI 판단] loss curve만으로 데이터/구조 결정을 내리면 위험하다. SmolLM/OLMo/FineWeb 계열은 downstream eval을 training loop 안에 넣고 early signal benchmark를 따로 고른다.
4. [AI 판단] 후학습은 SFT, preference tuning, RLVR/GRPO를 별도 실험이 아니라 pipeline으로 봐야 한다. Tülu 3/Open-Instruct/Open-R1은 데이터셋, verifier/reward, eval, infra command까지 묶어 공개한다.
5. [AI 판단] reasoning recipe는 Open-R1을 참고하되, 아직 완성된 base-to-RL reproduction이라기보다 distillation/SFT/GRPO 실험 scaffold로 보는 편이 안전하다.
6. [AI 판단] infra recipe는 Nanotron/Ultra-Scale Playbook이 가장 직접적이다. throughput, GPU utilization, storage latency, node health를 모델 품질만큼 중요한 지표로 둬야 한다.
7. [AI 판단] 재현 가능한 recipe source의 기준은 paper + data mix + config + code + eval + logs/checkpoints다. 이 기준에서 OLMo/OLMo 2, Tülu 3/Open-Instruct, SmolLM2/3, FineWeb이 특히 가치가 높다.

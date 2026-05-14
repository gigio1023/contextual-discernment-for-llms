---
date: 2026-05-14
type: lab-note
purpose: "post-training/alignment recipe를 insight-training 설계 관점에서 정리한다."
scope: "SFT, reward modeling, PPO, DPO/SimPO/KTO/ORPO, RLAIF, RLVR/GRPO/DAPO, reasoning RL, retention"
---

# 04 - Post-Training / Alignment Recipes

## 결론

[AI 판단] 이 프로젝트의 안전한 방향은 “전략적 결론을 맞히는 모델”이 아니라 **전략적 insight 생성, 감사, 재순위화 모드**를 붙이는 것이다. 기존 coding/tool/instruction 능력을 잃지 않으려면 base model을 크게 건드리지 말고 `frozen base + retrieval + insight scaffold + verifier + preference reranker/adapter` 구조로 시작해야 한다.

## Recipe Map

| 계열 | 학습 흐름 | 가져올 패턴 | 주의점 |
|---|---|---|---|
| InstructGPT | SFT demonstrations -> reward model ranking -> PPO. PPO-ptx는 pretraining mix로 public NLP regression을 줄임. | target 학습만 하지 말고 replay/KL/retention mix를 둔다. | preference는 전체 인간 가치가 아니라 labeler preference다. |
| Constitutional AI / RLAIF | 원칙 목록 -> self-critique/revision SFT -> AI preference model -> RL. | personal constitution으로 좋은 조언/나쁜 조언 기준을 문서화한다. | 원칙이 부정확하면 polite sycophancy나 회피를 학습한다. |
| Llama 2 | SFT 후 rejection sampling + PPO 기반 iterative RLHF. reward model data를 계속 누적. | 모델 개선과 preference data 수집을 반복한다. | helpfulness/safety tradeoff와 safety fine-tuning undo 위험이 있다. |
| Llama 3 | SFT + rejection sampling + PPO + DPO. Meta는 prompt/preference annotation QA를 큰 개선 요인으로 설명. | 여러 frame/답변 후보를 만들고 selector/reranker를 훈련한다. | 세부 데이터는 완전 공개가 아니다. |
| Tülu 3 | SFT -> DPO -> RLVR. verifier가 있는 과제에서 PPO/RLVR, decontamination, dev/unseen eval 제공. | RL은 verifiable sub-skill에만 쓴다. | verifier 없는 insight 품질에 RLVR을 바로 적용하면 안 된다. |
| DeepSeek-R1 | R1-Zero는 base model에 GRPO + accuracy/format reward. 최종 R1은 cold-start long-CoT -> reasoning RL -> rejection-sampled SFT 약 800K -> final RL. | 먼저 읽기 좋은 cold-start trace를 만들고, RL 후 rejection sampling으로 SFT data를 재생성한다. | pure RL은 language mixing/readability 문제가 있었고 PRM/MCTS 시도는 scaling 문제가 있었다. |
| DAPO | Qwen2.5-32B + DAPO-Math-17K. Clip-Higher, Dynamic Sampling, token-level loss, soft overlong punishment로 naive GRPO 안정화. | entropy, response length, zero-gradient batch를 훈련 지표로 본다. | 수학 integer-answer verifier 중심이라 open-ended 판단으로 일반화하면 안 된다. |
| Open-R1 | DeepSeek-R1의 빠진 조각을 재현하려는 프로젝트. `sft.py`, `grpo.py`, synthetic data generation, Mixture-of-Thoughts, OpenR1-Math 제공. | 재현 가능한 SFT/GRPO harness와 데이터 생성 흐름을 참고한다. | fully reproduced가 아니라 진행 중인 공개 재현 프로젝트다. |
| NVIDIA Nemotron | Nemotron-4 340B는 98%+ synthetic alignment data, HelpSteer2 10K로 multi-attribute reward model, Code SFT -> General SFT with code replay -> DPO/RPO. | coding을 먼저 강화하고 general SFT에 code replay를 남긴다. reward gap 기반 RPO는 괜찮은 rejected를 과하게 밀어내는 문제를 줄인다. | synthetic judge bias와 거대한 인프라 전제가 있다. |
| Qwen2.5/Qwen3 | Qwen2.5는 1M+ SFT, offline DPO, online GRPO. Qwen3는 Long-CoT cold start -> Reasoning RL -> Thinking Mode Fusion -> General RL. | strategic insight를 별도 mode로 격리한다. coding/tool 요청에는 insight 말투가 번지지 않게 한다. | mode fusion은 강력하지만 gate 없으면 non-thinking/tool 답변까지 흔들 수 있다. |

## Preference Optimization Sources

| Source | 로컬 PDF | 적용 포인트 |
|---|---|---|
| DPO | [[../00-assets/pdfs/dpo-2305.18290.pdf|PDF]] | reward model 없이 pair preference로 policy를 직접 튜닝 |
| Unpacking DPO and PPO | [[../00-assets/pdfs/unpacking-dpo-ppo-2406.09279.pdf|PDF]] | preference data, algorithm, reward model, policy prompts의 영향을 분리해서 평가 |
| SimPO | [[../00-assets/pdfs/simpo-2405.14734.pdf|PDF]] | reference-free preference tuning 후보 |
| KTO | [[../00-assets/pdfs/kto-2402.01306.pdf|PDF]] | binary desirability signal을 쓰는 경우 참고 |
| ORPO | [[../00-assets/pdfs/orpo-2403.07691.pdf|PDF]] | SFT와 preference objective를 결합하는 방식 |
| DAPO | [[../00-assets/pdfs/dapo-2503.14476.pdf|PDF]] | large-scale RLVR 안정화 기법 |

## 프로젝트 적용안

[AI 판단] 실행 순서는 `Eval -> SFT/adapter -> DPO/reranker -> 제한적 GRPO`가 맞다.

1. `Brain Insight Eval v0`와 `Capability Retention Gate v0`를 먼저 만든다.
2. SFT는 unmerged adapter로만 한다. target insight data + general instruction replay + coding/tool replay + safety/format replay를 섞는다.
3. DPO/SimPO/RPO류 preference tuning은 “좋은 insight vs pseudo-insight”뿐 아니라 “coding prompt에서는 전략 메모식 답변이 나쁘다” pair를 포함한다.
4. RL은 final verdict reward 금지. reward는 source freshness, evidence-overclaim penalty, fact/[추정]/[AI 판단] tagging, counterframe, anti-sycophancy, tool-call correctness처럼 검증 가능한 절차 항목에만 둔다.
5. 매 checkpoint마다 평균 점수뿐 아니라 기존에 맞던 coding/tool/instruction item이 틀리는 `1->0 regression`을 센다.

## 핵심 출처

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

---
date: 2026-05-14
agent: "GPT-5.5 xhigh native subagent"
lane: "C - open model feasibility"
type: research-note
---

# Lane C - Open Model Feasibility

## 결론

[AI 판단] 2026-05-14 기준으로 “복잡한 가치판단 자체”를 RL로 새로 발명하는 것은 어렵지만, 커리어/조직/맥락형 판단에서 **더 일관된 판단 절차**를 학습시키는 실험은 충분히 가능하다. 목표는 “현명한 결론 생성”보다 `사실/추정/판단 분리`, `불확실성 표시`, `이해관계자/제약 식별`, `과도한 단정 회피`, `사용자 과거 결정과의 정합성`을 강화하는 쪽이 현실적이다.

## 모델명 검증

- `Qwen3.6`은 공식 모델이다. QwenLM GitHub가 `Qwen3.6-27B`, `Qwen3.6-35B-A3B` 공개를 2026-04에 공지했고, 오픈 가중치는 Apache 2.0이라고 명시한다. Qwen3.6 모델 카드는 27B dense, 35B-A3B MoE, 262K native context를 제시한다. Sources: [QwenLM/Qwen3.6](https://github.com/QwenLM/Qwen3.6), [Qwen/Qwen3.6-27B](https://huggingface.co/Qwen/Qwen3.6-27B), [Qwen/Qwen3.6-35B-A3B](https://huggingface.co/Qwen/Qwen3.6-35B-A3B)
- `Gemma 4`도 공식 모델이다. Google AI for Developers release page는 2026-03-31에 `Gemma 4` E2B, E4B, 31B, 26B A4B 공개를 기록한다. Hugging Face 모델 카드는 Apache 2.0, 128K/256K context, multimodal, thinking mode, native system prompt support를 명시한다. Sources: [Gemma releases](https://ai.google.dev/gemma/docs/releases), [google/gemma-4-E2B](https://huggingface.co/google/gemma-4-E2B), [google/gemma-4-31B](https://huggingface.co/google/gemma-4-31B)

## Feasible Base Models

| 우선순위 | 모델 | 라이선스/접근성 | 실험 적합성 |
|---|---|---|---|
| 1 | `google/gemma-4-E2B-it` / `google/gemma-4-E4B-it` | Apache 2.0 | 최소 실험용. 작은 모델이라 반복 비용이 낮고 system prompt/thinking 지원이 깔끔함. |
| 1 | `Qwen/Qwen3.5-4B` 또는 `Qwen/Qwen3-4B*` 계열 | Apache 2.0 계열 | 텍스트 판단 RL/GRPO 실험에 좋음. TRL/Unsloth 예제가 많다. |
| 2 | `Qwen/Qwen3.6-27B` | Apache 2.0 | 성능은 좋지만 훈련 비용이 올라감. adapter training은 가능하나 최소 실험용은 아님. |
| 2 | `Qwen/Qwen3.6-35B-A3B` | Apache 2.0 | MoE라 inference 효율은 좋지만 RL/LoRA tooling compatibility를 먼저 확인해야 함. |
| 2 | `google/gemma-4-26B-A4B-it` / `google/gemma-4-31B-it` | Apache 2.0 | 2차 scale-up 후보. 가치판단처럼 장문 맥락이 필요한 태스크에 256K context가 유용함. |
| 3 | `meta-llama/Llama-4-Scout-17B-16E`, `meta-llama/Llama-4-Maverick-17B-128E` | Llama 4 Community License, gated | 성능/장문 context는 매력적이나 Apache 2.0이 아니고 총 파라미터가 커서 첫 실험으로는 비효율적. |

Llama 4는 Scout가 17B activated / 109B total / 10M context, Maverick이 17B activated / 400B total / 1M context라고 모델 카드에 적혀 있다. 단, 라이선스는 custom commercial license다. Source: [Llama 4 model card](https://huggingface.co/meta-llama/Llama-4-Maverick-17B-128E)

## Infra Feasibility

TRL은 2026년 기준 `SFTTrainer`, `DPOTrainer`, `GRPOTrainer`, `RewardTrainer`, `RLOOTrainer` 등을 제공하고, GRPO에서 vLLM generation, custom reward function, agent tools를 지원한다. Source: [TRL docs](https://huggingface.co/docs/trl), [TRL GRPOTrainer](https://huggingface.co/docs/trl/grpo_trainer)

OpenRLHF는 Ray + vLLM + DeepSpeed 기반으로 PPO, REINFORCE++, GRPO, RLOO 등을 지원하고 70B+ scale을 목표로 한다. Source: [OpenRLHF docs](https://openrlhf.readthedocs.io/)

verl은 ByteDance Seed 계열의 RL post-training framework이고 GRPO/PPO, FSDP, Megatron-LM, vLLM, SGLang 통합을 제공한다. Source: [verl GitHub](https://github.com/verl-project/verl)

Unsloth는 소형/중형 모델의 GRPO + LoRA/QLoRA 실험에 현실적이다. 문서상 15GB VRAM으로 최대 17B급 모델 RL 실험, 1.5B 이하 모델은 5GB VRAM도 가능하다고 설명한다. Source: [Unsloth RL guide](https://unsloth.ai/docs/get-started/reinforcement-learning-rl-guide)

## Compute 현실선

- [추정] **최소 실험:** `Gemma 4 E2B-it` 또는 `Qwen3/3.5 4B` + QLoRA + SFT/DPO는 16-24GB GPU 한 장으로 시작 가능.
- [추정] **GRPO 최소 실험:** 2B-4B 모델, context 2K-8K, prompt 300-1,000개, `num_generations=4-8` 정도면 L4 24GB 또는 A100/H100 단일 GPU가 현실적.
- [추정] **8B-14B GRPO:** context를 길게 쓰면 48-80GB급 GPU가 필요하다. Unsloth 문서도 20K context GRPO에서 메모리 절감이 핵심 병목이라고 설명한다.
- [AI 판단] **Qwen3.6 27B/35B-A3B, Gemma 4 26B/31B**는 “처음부터 RL 훈련”보다 baseline/evaluator/2차 scale-up으로 두는 편이 낫다.

## Minimal Experiment Stack

1. **Base model:** `google/gemma-4-E4B-it` 또는 `Qwen/Qwen3.5-4B`
2. **Stage 1 SFT:** 좋은 판단 예시 300-1,000개. 출력 형식: `사실`, `[추정]`, `[AI 판단]`, `결정에 필요한 추가 정보`, `권장 행동`.
3. **Stage 2 Preference/DPO:** 같은 케이스에 대해 좋은 답/나쁜 답 pair 1,000-3,000개. 나쁜 답 유형: 단정, 맥락 무시, 사용자 가치 오해, 조직정치 과소평가, 근거 없는 조언.
4. **Stage 3 GRPO:** reward function은 결론 정답이 아니라 절차 점수로 설계. 예: fact/judgment separation, uncertainty calibration, tradeoff coverage, precedent consistency, unsafe overclaim penalty.
5. **Framework:** TRL + PEFT/QLoRA로 시작. GRPO 메모리 이슈가 크면 Unsloth. 멀티 GPU/장기 운영은 OpenRLHF 또는 verl.
6. **Evaluation:** held-out career/org judgment cases 100-200개, baseline vs SFT vs DPO vs GRPO pairwise blind review.

## 핵심 리스크

[AI 판단] 가장 큰 리스크는 모델/프레임워크가 아니라 **reward 설계**다. 복잡한 가치판단은 정답 함수가 없어서 LLM judge 하나로 reward를 만들면 “그럴듯한 컨설팅 말투”를 학습할 가능성이 높다. 성공 조건은 인간 검수된 preference set, 사용자 과거 결정 로그, 실패 사례, 그리고 reward hacking audit이다.


---
date: 2026-05-14
type: agent-note
lane: D
scope: "Qwen3.6/Gemma 4 post-training practicalities"
model: "gpt-5.5 xhigh subagent"
---

# Lane D - Open Model Practicalities

## Verdict

[AI 판단] 처음부터 `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, `google/gemma-4-31B-it`를 RL로 직접 건드리면 안 된다. 먼저 작은 모델 + adapter 격리 + SFT/DPO로 insight 생성 절차를 학습시키고, GRPO는 reward가 검증된 뒤에만 붙이는 편이 안전하다.

## Model Starting Points

| 용도 | 후보 |
|------|------|
| 1차 빠른 실험 | `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it` |
| Qwen 비교군 | `Qwen/Qwen3.5-4B` 또는 Qwen3 4B/8B 계열 |
| 2차 scale-up | `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, `google/gemma-4-26B-A4B-it`, `google/gemma-4-31B-it` |

## Training Order

1. Stage 0: 학습 없이 `frontier model + repo retrieval + insight protocol` baseline을 만든다.
2. Stage 1 SFT: [추정] 좋은 insight trace 300-1,000개. 목표는 결론이 아니라 `frame 후보 -> 반대 frame -> selected insight -> 행동 함의`다.
3. Stage 2 DPO/IPO/KTO: [추정] chosen/rejected pair 1,000-3,000개. rejected는 sycophancy, pseudo-depth, 근거 없는 단정, 행동 함의 없는 추상문이다.
4. Stage 3 GRPO: final verdict reward 금지. reward는 groundedness, anti-pseudo-depth, 반례 제시, fact/[추정]/[AI 판단] 분리, stale-context penalty 같은 절차 항목에만 둔다.

## Adapter Strategy

- base weight는 frozen으로 둔다.
- `insight-sft`, `insight-dpo`, `process-grpo` adapter를 분리 저장한다.
- 기본 운영은 adapter load/switch 방식이다.
- merge는 배포 직전 retention suite 통과 후에만 한다.
- PEFT/TRL은 adapter 기반 SFT/DPO/RL 실험의 기본 후보로 둔다.
- [AI 판단] 여러 adapter merge는 sign conflict, special token/embedding 충돌, MoE delta materialization 같은 위험이 있으므로 1차 운영 방식이 아니다.

## Model-Specific Notes

`Qwen/Qwen3.6-27B`는 2026-05 기준 Hugging Face에서 Apache 2.0으로 표기된다. [AI 판단] 좋은 scale-up 후보지만 첫 실험 후보는 아니다.

`Qwen/Qwen3.6-35B-A3B` model card는 agentic coding과 thinking preservation을 강조한다. vLLM/SGLang에서 reasoning parser와 tool-call parser를 지원한다. [AI 판단] 이 모델은 “훈련으로 얻을 대상”이라기보다 “보존해야 할 agentic coding 능력”이 강한 모델이다.

Gemma 4는 2026-04 Google blog 기준 E2B, E4B, 26B MoE, 31B Dense로 공개되었고 Apache 2.0, agentic workflow, function calling을 강조한다. Hugging Face/Google Cloud는 Gemma 4 E2B tool-calling fine-tuning 예시를 제공한다.

## Framework Choice

| 목적 | 후보 |
|------|------|
| 빠른 반복 | TRL + PEFT/QLoRA |
| 로컬/VRAM 절약 | Unsloth |
| multi-GPU RL | verl 또는 OpenRLHF |
| sample-level eval 저장 | Lighteval |

## Retention Gate

[AI 판단] base ability 보존 기준은 “adapter-on이 insight eval에서 이기고, 일반 능력은 거의 안 떨어진다”로 잡아야 한다.

- MMLU-Pro/GPQA/AIME/LiveCodeBench
- long-context MRCR/NIAH
- Korean reasoning
- tool/function calling
- repo-grounded QA
- multimodal model이면 MMMU/OCRBench/Chart/document QA

[추정] core benchmark가 2-5% 이상 하락하거나 tool-call/long-context에서 반복 실패가 늘면 merge 금지다. adapter만 남기고 data/rank/LR를 되돌린다.


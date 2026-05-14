---
date: 2026-05-14
type: agent-note
lane: A
scope: "catastrophic forgetting and capability retention in SFT/continued post-training"
model: "gpt-5.5 xhigh subagent"
---

# Lane A - Catastrophic Forgetting and Retention

## Verdict

[AI 판단] 목표가 abductive sensemaking / strategic insight 능력 추가이면서 coding, agentic coding, instruction following을 잃지 않는 것이라면, 첫 실험은 full fine-tuning이 아니라 **분리 가능한 LoRA/QLoRA adapter + retention replay/mix-in + KL anchoring + item-level eval gate**로 가야 한다.

[AI 판단] LoRA는 위험을 낮추는 장치이지 보존 보장책이 아니다. model merging도 보조 실험이지 retention guarantee로 볼 수 없다.

## Key Findings

LLM continual instruction tuning에서 catastrophic forgetting은 실제로 관찰된다. [An Empirical Study of Catastrophic Forgetting in LLMs](https://arxiv.org/abs/2308.08747)는 1B-7B LLM에서 domain knowledge, reasoning, reading comprehension 기준 forgetting을 보고했고, general instruction tuning이 이후 fine-tuning의 forgetting을 완화할 수 있다고 보고했다.

LoRA는 full fine-tuning보다 덜 망가뜨릴 수 있지만, “안 망가뜨린다”는 뜻은 아니다. [LoRA vs Full Fine-tuning](https://arxiv.org/abs/2410.21228)은 LoRA가 intruder dimensions를 만들고 이 차원이 pretraining distribution modeling 악화와 forgetting에 연결될 수 있다고 보고했다. [AI 판단] adapter 방식도 eval 없이 merge하면 안 된다.

가장 실용적인 완화 조합은 replay/mix-in + KL regularization이다. [The Effectiveness of Approximate Regularized Replay](https://arxiv.org/abs/2512.22337)는 Qwen instruction-tuned model에서 LoRA SFT가 작은 데이터와 적은 step에서도 capability degradation을 만들 수 있고, initial model 대비 KL penalty와 pretraining-like next-token replay를 섞는 간단한 조정으로 general knowledge를 보존했다고 보고한다.

원래 instruction data에 접근할 수 없을 때는 synthetic rehearsal이 후보가 된다. [Improved SFT to Mitigate Catastrophic Forgetting](https://arxiv.org/abs/2506.09428)은 base model의 instruction distribution을 재구성하고 multi-model screening으로 synthetic general-purpose data를 만든 뒤 target data와 섞는 방법을 제안한다.

EWC/regularization 계열은 개념적으로 중요하지만, LLM instruction tuning의 1차 방어막으로 두기엔 실무성이 낮다. [추정] 이 프로젝트에서 먼저 구현할 것은 EWC가 아니라 replay/KL/adapter/early stopping이다.

## Actionable Recipe

1. 원본 instruct/coding model은 frozen base로 유지한다.
2. `sensemaking` 능력은 unmerged adapter로만 학습한다.
3. SFT loss는 단순 CE가 아니라 `target CE + replay CE/NTP + KL(reference)`로 둔다.
4. replay에는 code, tool calling, strict instruction following, concise answer, refusal boundary를 넣는다.
5. [추정] SFT mixture 시작점은 target abductive/sensemaking 30-50%, general instruction following 20-30%, coding/agent/tool-use 20-30%, safety/refusal/format retention 5-10%다.
6. [추정] LoRA grid는 `r=8/16/32`, `alpha=2r`, learning rate `5e-5~2e-4`, 1 epoch부터 시작한다.
7. checkpoint를 촘촘히 저장하고, target gain이 더 늘지 않는데 retention이 떨어지는 지점에서 멈춘다.
8. adapter merge는 release 직전 retention suite 통과 후에만 한다.

## Failure Modes

- [AI 판단] “전략 메모 말투”가 모든 답변에 번지는 style overwrite
- [AI 판단] 코딩 질문에도 abductive framing을 끼워 넣어 latency와 정확도가 떨어지는 문제
- [AI 판단] tool call JSON, concise instruction, refusal boundary가 target prose에 밀리는 문제
- [AI 판단] benchmark 평균은 유지되지만 특정 API/coding item이 1→0으로 깨지는 hidden regression
- [AI 판단] LoRA merge 후 rollback이 어려워지는 운영 문제

## Implication

[AI 판단] “전략적 통찰 모델”을 기본 모델 자체에 굽기 전에, adapter를 `sensemaking mode`로 운영하는 편이 맞다. 코딩/agentic coding은 base instruct model을 그대로 쓰고, human/org/career 맥락에서만 adapter를 켜는 구조가 가장 낮은 위험이다.


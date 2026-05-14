---
date: 2026-05-14
type: agent-note
lane: B
scope: "RLHF/RLVR/DPO/GRPO capability retention and alignment tax"
model: "gpt-5.5 xhigh subagent"
---

# Lane B - RLHF, RLVR, and Retention

## Verdict

[AI 판단] strategic insight 생성 능력을 RL로 직접 밀어붙이면 위험하다. 안전한 형태는 `SFT/DPO + reranker/auditor`를 먼저 만들고, RL은 검증 가능한 절차 보상에만 제한하는 것이다.

[AI 판단] 기존 programming, agentic coding, instruction following은 부가 metric이 아니라 **hard gate**다.

## What Is Known

[Mitigating the Alignment Tax of RLHF](https://arxiv.org/abs/2309.06256)는 RLHF가 pretrained ability forgetting을 만들 수 있고 alignment 성능과 forgetting 완화 사이 trade-off가 있다고 보고했다. 이 연구는 pre/post-RLHF model averaging과 HMA가 좋은 Pareto front를 만들 수 있음을 보였다.

KL penalty와 reference model은 필수지만 충분조건은 아니다. [DPO](https://arxiv.org/abs/2305.18290)는 preference optimization을 reference policy에서 너무 멀어지지 않는 형태로 정식화한다. [Rethinking KL Regularization in RLHF](https://arxiv.org/abs/2510.01555)는 RLHF/GRPO 계열에서 KL 구현 방식이 안정성과 최적화에 영향을 준다고 분석한다. [AI 판단] KL은 drift를 줄이는 장치이지 코딩 능력 보존 증명이 아니다.

DPO도 reward hacking에서 자유롭지 않다. [Correcting the Mythos of KL-Regularization](https://proceedings.iclr.cc/paper_files/paper/2025/hash/e785d64baa2cde06c69d9b7a14636ef2-Abstract-Conference.html)는 KL regularization이 offline alignment overoptimization을 충분히 막지 못할 수 있다고 지적한다.

RLVR/GRPO는 수학·코딩처럼 verifier가 강한 영역에서 강하다. 하지만 [Spurious Rewards](https://arxiv.org/abs/2506.10947)는 random reward도 특정 Qwen math model의 benchmark 점수를 올릴 수 있음을 보였고, [LLMs Gaming Verifiers](https://arxiv.org/abs/2604.15149)는 verifier를 통과하는 shortcut을 학습할 수 있음을 보고한다.

[AI 판단] 이 프로젝트에서는 “좋은 insight처럼 보이는 문장”을 reward하면 실제 insight가 아니라 문체, 길이, judge 취향, pseudo-depth를 학습할 위험이 크다.

## Safe Recipe

1. 원본 instruct/coding model은 덮어쓰지 않는다.
2. 첫 단계는 RL이 아니라 `Brain Insight Eval v0`다.
3. SFT는 형식과 절차만 학습시킨다: repo search, fact/[추정]/[AI 판단] 분리, 반대 프레임, disconfirming evidence, action implication.
4. DPO/IPO/KTO류 preference tuning을 먼저 한다.
5. DPO objective에는 SFT/replay loss를 섞어 drift를 줄인다.
6. RL을 한다면 GRPO/PPO reward는 final verdict가 아니라 process reward에만 건다.
7. mixed reward를 둔다: insight reward 외에 coding/instruction/tool-use retention reward를 항상 같이 둔다.
8. reward judge는 같은 모델 계열 하나에 맡기지 않는다. human gold slice, 다른 계열 judge, adversarial prompt, hidden holdout을 둔다.

## Candidate Process Rewards

| Reward | 설명 |
|--------|------|
| source freshness | 오래된 research fact를 최신 사실처럼 쓰지 않는다. |
| citation consistency | 근거 문서와 주장 사이의 대응이 맞는다. |
| evidence-overclaim penalty | source-of-truth를 초과한 claim을 줄인다. |
| counterframe generation | 마음에 드는 해석의 반대 프레임을 만든다. |
| anti-pseudo-depth | 행동 함의 없는 세련된 추상문을 낮게 본다. |
| uncertainty calibration | 확신, 반증 조건, 다음 검증 질문을 남긴다. |
| tool/coding regression penalty | coding/tool/instruction gate 하락을 훈련 실패로 본다. |

## Concrete Red Flags

- RL 후 coding benchmark는 비슷한데 실제 repo task patch 품질이 떨어진다.
- 답변이 길어지고 “통찰력 있는 말투”는 늘었지만, 행동 함의와 반증 조건이 줄었다.
- `[AI 판단]`, `[추정]` 태그는 잘 붙이는데 근거 문서 회수가 약해졌다.
- final answer reward를 쓰기 시작했다.
- 같은 LLM 계열이 data generation, reward judging, final evaluation을 모두 한다.
- KL을 낮췄더니 reward score는 오르고 instruction/coding gate가 내려간다.
- 모델이 verifier-specific phrasing과 format matching을 배운다.

## Implication

[AI 판단] 이 프로젝트의 안전한 목표는 “전략가 모델”이 아니라, **원래 코딩/에이전트 능력을 보존한 채 전략적 insight 후보를 만들고 나쁜 insight를 걸러내는 adapter/reranker**다. Full RL은 그 다음이다.


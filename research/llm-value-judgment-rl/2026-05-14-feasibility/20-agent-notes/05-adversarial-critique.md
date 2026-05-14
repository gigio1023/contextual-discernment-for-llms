---
date: 2026-05-14
agent: "GPT-5.5 xhigh native subagent"
lane: "E - adversarial critique"
type: research-note
---

# Lane E - Adversarial Critique

## 결론

[AI 판단] “open model을 RL로 훈련해서 GPT-5.5 / Claude Opus 4.7보다 내 커리어·정치·role fit 판단을 잘하게 만들자”는 넓은 목표는 지렛대가 잘못 잡혔다. RL은 **개인 판단의 생성기**보다 **좁은 선호 예측기 / 감사기 / reranker**로 쓸 때 승산이 있다.

레포 기준으로 이미 핵심은 모델 가중치가 아니라 판단 절차다: `resume fit`과 `career value`를 분리하고, implementation ownership / evaluation loop ownership / product-system outcome을 중심 gate로 삼는 방식이다.

## Strongest Pro Case

- RLHF/InstructGPT 계열은 “더 큰 base model”보다 “사용자 의도에 맞춘 후처리”가 중요할 수 있음을 보여줬다. OpenAI InstructGPT 논문은 1.3B InstructGPT가 human eval에서 175B GPT-3보다 선호됐다고 보고했다. [OpenAI/InstructGPT paper](https://arxiv.org/abs/2203.02155)
- 개인화 연구도 방향성은 맞다. 2025년 personalized alignment survey는 training-time, inference-time, user-modeling 방식이 모두 연구되고 있다고 정리한다. [Survey](https://arxiv.org/abs/2504.07070)
- Reward factorization 논문은 약 10개 user response로 user-specific reward를 추론하고, human eval에서 default GPT-4o 대비 67% win rate를 보고했다. [Reward Factorization](https://arxiv.org/abs/2503.06358)
- [AI 판단] 사용자의 판단 축은 꽤 반복적이다: ownership, 평가 루프, 조직 리스크, 관계 리스크, evidence fit, career recovery. 그래서 “사용자가 어떤 분석을 더 낫다고 느끼는가”를 학습하는 preference model은 만들 수 있다.
- [AI 판단] 특히 두 답변 중 어느 쪽이 사용자의 decision log 원칙을 더 잘 지키는지 고르는 **pairwise preference model**은 frontier model보다 일관적일 수 있다.

## Strongest Con Case

- RL이 크게 먹힌 대표 사례인 DeepSeek-R1도 verifiable math/code reasoning처럼 보상이 명확한 영역이 강했다. Nature 논문은 R1-Zero의 rule-based RL이 reasoning task에 좁게 맞춰져 broader writing/open-domain QA에는 한계가 있었다고 적는다. [DeepSeek-R1](https://www.nature.com/articles/s41586-025-09422-z)
- 커리어 판단은 보상이 늦고, confounded 되고, 반사실 검증이 어렵다. “지원했으면 어땠을까”, “들어갔으면 정치적으로 안전했을까”는 명확한 reward signal이 아니다.
- RLHF/preference optimization은 fixed preference dataset 밖에서 reward hacking / preference hacking 위험이 있다. [Mitigating Preference Hacking](https://arxiv.org/abs/2503.06810)
- [AI 판단] 가장 큰 위험은 “좋은 판단”이 아니라 “사용자가 익숙하게 좋아할 말”을 최적화하는 것이다. 그러면 sycophancy, 과거 상처의 과잉 일반화, 특정 회사/인물 회피 편향이 강화될 수 있다.

## Category Errors

- **판단 품질 vs 선호 일치**: 사용자가 좋아하는 답과 실제로 더 나은 결정은 다르다.
- **RL vs retrieval**: 회사 정치, JD 신뢰도, 관계 리스크는 모델 가중치가 아니라 최신 정보와 과거 사례 검색 문제다.
- **모델 vs 절차**: 이 레포의 좋은 판단은 모델 내부 성향보다 `fact / [추정] / [AI 판단]`, evidence fit, career value, hard gate 같은 절차에서 나온다.
- **단일 점수 vs 다축 판단**: “GPT-5.5보다 낫다”는 하나의 점수가 아니다. role fit은 evidence, company value, ownership, process cost, relationship risk가 분리돼야 한다.
- **개인 가치 vs 상황 제약**: 사용자의 가치가 안정적이어도, 배우자 계약, 유럽 runway, 감정 상태, 현금 흐름은 매번 달라진다.

## Better Narrower Formulation

[AI 판단] 더 정확한 질문은 이것이다.

> frontier model + repo retrieval + decision protocol을 기본 엔진으로 두고, open model 또는 작은 preference model을 써서 내 과거 decision log와 어긋나는 분석을 잡아내는 개인 decision-audit system을 만들 수 있는가?

이건 가능성이 있다. 다만 open model은 최종 생성 모델이 아니라 다음 역할이 더 적합하다.

- candidate 답변 reranker
- “내 원칙 위반” detector
- follow-up question selector
- case-base retriever
- role-apply-decision sanity-pass checker

## Better Design

1. **Case-base 먼저**: 과거 지원 판단, 관계 리스크 gate, NAVER ownership gap, 반복 공고 리스크를 structured cases로 만든다.
2. **Retrieval + context engineering**: Anthropic은 context engineering을 “최소 high-signal token”을 고르는 문제로 설명하고, just-in-time retrieval / compaction / subagent를 핵심 기술로 둔다. [Anthropic context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
3. **Personal constitution**: “AI-agent 라벨 과신 금지”, “resume fit과 career value 분리”, “관계 리스크는 가중치가 아니라 gate” 같은 원칙을 헌법처럼 둔다. Constitutional AI도 written principles + AI feedback 구조를 사용한다. [Constitutional AI](https://arxiv.org/abs/2212.08073)
4. **Pairwise preference data**: “A 분석 vs B 분석 중 어느 쪽이 더 나은가, 왜인가”를 모은다. DPO는 reward model/PPO 없이 preference pair로 직접 최적화하는 더 단순한 방식이다. [DPO](https://arxiv.org/abs/2305.18290)
5. **Active learning**: 불확실성이 큰 질문을 골라 사용자에게 묻는 편이 무작정 라벨을 쌓는 것보다 낫다.

## Recommended Experiment Path

1. **Benchmark set 작성**: 과거 커리어 판단 30-50건을 뽑고, 입력/JD/맥락/최종 verdict/결정적 fault line/나중에 확인된 결과를 분리한다.
2. **Baseline 비교**: vanilla frontier model, repo-retrieval + role-apply-decision protocol, open model + retrieval을 blind 평가한다.
3. **평가 지표**: verdict agreement가 아니라 decisive-fault-line recall, ownership-gap detection, hype resistance, evidence citation, unsafe inference count, useful follow-up question count를 본다.
4. **No-training prototype**: 먼저 retrieval + case-base + personal constitution + adversarial audit로 개선폭을 잰다.
5. **Preference model 단계**: 100-300개 [추정] pairwise labels를 모아 작은 reranker나 LoRA/DPO를 실험한다.
6. **RL은 마지막**: 명확한 reward와 holdout eval이 생긴 뒤에만 한다. 현재 문제에는 full RL보다 DPO/active preference learning/tool-based audit이 더 맞다.

[AI 판단] 실험의 성공 기준은 “open model이 frontier보다 똑똑해졌다”가 아니라, “frontier model이 레포 맥락을 놓치거나 사용자 원칙을 어겼을 때 더 자주 잡아낸다”여야 한다.


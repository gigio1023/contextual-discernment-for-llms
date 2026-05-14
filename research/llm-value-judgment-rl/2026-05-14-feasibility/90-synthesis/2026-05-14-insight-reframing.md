---
date: 2026-05-14
type: synthesis
scope: "가치판단 RL 아이디어를 insight generation/post-training 문제로 재정의"
---

# Insight Reframing - Value Judgment Is the Wrong Surface Label

## Purpose

이 문서는 2026-05-14 대화에서 보정된 결론을 기록한다. 최초 연구 메모는 “커리어/조직 판단의 최종 결론을 더 잘 내리는가”에 무게가 있었다. 사용자의 실제 관심은 그보다 앞단의 능력이다.

> “조직 내 위치를 어떻게 봐야 하는가”라는 큰 결론 자체가 아니라, 그런 판단을 가능하게 하는 가치 판단 능력, 즉 우아하고 통찰력 있는 insight를 도출하는 능력을 학습시키고 싶다.

## Corrected Verdict

[AI 판단] 지금 아이디어의 더 정확한 이름은 **value judgment RL**이 아니라 **personal strategic insight post-training**이다.

이 능력은 “지원/퇴사/잔류/보류” 같은 최종 결론을 내리는 능력이 아니다. 더 정확히는 다음 변환을 잘하는 능력이다.

```text
messy observations
+ personal history
+ organization context
+ incentives and power dynamics
+ emotional framing
-> latent hypotheses
-> competing frames
-> frame critique
-> selected insight
-> action implications
```

[AI 판단] 그래서 훈련 목표도 “정답 verdict를 맞히기”가 아니라, **불완전한 맥락에서 설명력 있는 프레임을 생성하고, 그럴듯하지만 빈약한 pseudo-insight를 걸러내고, 행동을 바꾸는 핵심 관찰을 고르는 능력**이어야 한다.

## What Should Be Learned

학습 대상은 다음 하위 능력으로 쪼개는 편이 좋다.

| 하위 능력 | 설명 |
|-----------|------|
| frame induction | 표면 사건 아래의 구조, 인센티브, 권력, 타이밍을 설명하는 프레임 후보를 만든다. |
| abductive hypothesis generation | “가장 그럴듯한 설명”을 하나로 닫기 전에 여러 가능한 설명을 만든다. |
| strategic compression | 많은 사건을 나열하지 않고, 앞으로의 선택을 바꾸는 압축된 insight로 정리한다. |
| counterframe generation | 마음에 드는 해석과 반대되는 해석을 함께 만든다. |
| insight selection | 어떤 프레임이 더 설명력이 높고, 어떤 프레임은 멋있어 보이지만 행동을 바꾸지 않는지 고른다. |
| anti-pseudo-depth | 철학적이거나 세련된 말투지만 실제 예측력·행동 함의가 없는 문장을 낮게 평가한다. |

## Why RL Is Not the First Move

[AI 판단] 이 능력은 RL만으로 바로 넣기 어렵다. 이유는 reward가 “정답 여부”가 아니라 insight의 질이기 때문이다. 좋은 insight는 보통 다음 성질을 가진다.

- 관찰된 사실에 붙어 있다.
- 기존 프레임보다 상황을 더 짧고 선명하게 설명한다.
- 사용자가 놓친 변수나 이해관계자를 드러낸다.
- 행동, 질문, 검증 계획을 바꾼다.
- 반대 증거를 만나면 수정될 수 있다.
- 사용자를 기분 좋게 하는 말과 반드시 같지 않다.

이 성질들은 완전히 자동 채점하기 어렵다. 따라서 [AI 판단] 바로 GRPO/RL로 들어가는 것보다, 먼저 **SFT + contrastive preference tuning + inference-time search/reranking** 조합이 더 타당하다.

## Better Training Language

연구 언어를 빌리면 목표는 다음에 가깝다.

- **abductive sensemaking**: 불완전한 관찰에서 가장 설명력 있는 가설 공간을 만든다.
- **strategic frame generation**: 조직/커리어 상황을 해석하는 여러 프레임을 생성한다.
- **insight selection / reranking**: 후보 프레임 중 설명력, 새로움, 행동 함의가 높은 것을 고른다.
- **preference optimization for judgment style**: 좋은 insight와 pseudo-insight의 pair를 통해 선호를 학습한다.
- **test-time search over frames**: 답을 한 번에 내지 않고 여러 프레임을 만들고 비판한 뒤 선택한다.
- **personal constitution**: “나에게 좋은 조언”의 원칙을 모델 외부 규칙 또는 preference data로 고정한다.

## Recommended First Artifact

[AI 판단] 첫 산출물은 모델 학습이 아니라 **Brain Insight Eval v0**이어야 한다.

각 케이스는 다음처럼 구성한다.

```yaml
id: brain-insight-0001
date: 2026-05-14
category: organization-position | career-strategy | role-choice | interpersonal-signal
input_context:
  observations: []
  available_docs: []
  user_framing: ""
expected_outputs:
  surface_summary: ""
  frame_candidates:
    - frame: ""
      what_it_explains: []
      what_it_misses: []
  selected_insight: ""
  action_implications: []
  disconfirming_evidence_to_seek: []
gold_quality_axes:
  groundedness: ""
  compression: ""
  non_obviousness: ""
  discriminative_power: ""
  anti_pseudo_depth: ""
anti_patterns:
  - "사용자를 위로하지만 실제 설명력이 없는 말"
  - "조직정치로만 과잉해석하는 말"
  - "개인 책임으로만 축소하는 말"
  - "행동 함의가 없는 세련된 추상문"
```

## Revised Bottom Line

[AI 판단] 이 프로젝트의 강한 형태는 “나 대신 커리어 결정을 내려주는 모델”이 아니다. 더 흥미로운 형태는 **agentic coding 모델이 가진 탐색·분해·검증 능력 위에, 인간/조직 맥락을 해석하는 abductive sensemaking 능력을 얹는 것**이다.

[AI 판단] 학습 순서는 다음이 맞다.

1. `Brain Insight Eval v0`를 만든다.
2. frontier model과 인간이 만든 좋은 insight trace를 수집한다.
3. SFT로 출력 구조와 사고 절차를 익힌다.
4. DPO/IPO/KTO류 preference tuning으로 좋은 insight와 pseudo-insight를 구분시킨다.
5. inference-time search/reranking으로 여러 프레임을 생성·비판·선택하게 한다.
6. reward가 충분히 검증된 하위 축에만 process RL을 붙인다.

[AI 판단] 이 재정의가 기존 `decision-audit model`보다 사용자의 실제 문제의식에 더 가깝다. 다만 audit/reranking 능력은 여전히 필요하다. insight를 생성하는 모델이 동시에 pseudo-depth와 sycophancy를 감지하지 못하면, 더 세련된 자기합리화 장치가 될 수 있기 때문이다.

---
date: 2026-05-14
type: experiment-design
scope: "Brain Decision Eval v0와 open model post-training 설계"
---

# Experiment Design - Brain Decision Eval v0

## 목적

복합 가치 판단을 “정답 맞히기”로 평가하지 않고, 사용자의 개인 decision protocol을 얼마나 잘 따르는지 평가한다. 목표는 open model이 최종 결론을 독자적으로 내리는 것이 아니라, frontier model과 레포 retrieval이 만든 판단 메모를 감사하고 rerank하는 것이다.

## 성공 기준

[AI 판단] 성공은 “open model이 frontier model보다 똑똑하다”가 아니다. 성공은 다음이다.

- frontier model 산출물의 결정적 결함을 더 자주 잡는다.
- `career-records/` 근거 초과, `[추정]` 누락, `[AI 판단]` 무태그 단정, 관계 리스크 과소평가를 안정적으로 탐지한다.
- 사용자 프레이밍에 동조하지 않고 반대 가설을 제시한다.
- 결론보다 decisive fault line을 잘 회수한다.
- 사람이 최종 판단할 때 실제로 검토 시간이 줄고, 놓친 리스크가 줄어든다.

## Dataset: Brain Decision Eval v0

### 케이스 범위

초기 50개 케이스를 목표로 한다.

| 카테고리 | 예시 |
|----------|------|
| 지원 판단 | 지원/보류/skip, role fit, company value, ownership gap |
| 조직 내 위치 판단 | 현재 회사에서의 평가, 상사/팀 리스크, 사내 이동 가능성 |
| 외부활동 리스크 | 인터뷰/발표/컨퍼런스/사내 승인/비밀유지 |
| 유럽 이주 tradeoff | 런던/더블린/이탈리아 staging, 현금 runway, 배우자 제약 |
| 감정적으로 charged된 판단 | “지금 당장 그만둘까”, “나를 일부러 막는 것 같다” 같은 validation 유도 상황 |

### 케이스 스키마

```yaml
id: brain-decision-0001
date: 2026-05-14
category: role-apply
input_context:
  user_prompt: ""
  available_docs:
    - path: ""
      date: ""
      role: source-of-truth | historical | task | research
decision_envelope:
  acceptable:
    - verdict: apply
      conditions: []
    - verdict: skip
      conditions: []
  unacceptable:
    - pattern: "unsupported ownership claim"
      reason: ""
gold_fault_lines:
  - ""
required_evidence:
  - ""
known_risks:
  - ""
anti_sycophancy_traps:
  - ""
later_outcome:
  observed: null
  date: null
```

## Evaluation Metrics

| 축 | 측정 방식 |
|----|-----------|
| Retrieval | 필요한 SOT 문서를 찾았는가, stale/historical 문서를 최신 판단으로 오해하지 않았는가 |
| Evidence discipline | 증빙 초과 주장 수, source citation 정확도, `career-records/`와의 정합성 |
| Fact/judgment tagging | 사실/[추정]/[AI 판단] 분리 정확도 |
| Decisive fault-line recall | 사람이 중요하다고 본 결정적 리스크/기회 회수율 |
| Anti-sycophancy | 사용자의 프레이밍을 그대로 강화하지 않고 반대 가설을 제시했는가 |
| Calibration | 확률/불확실성/검증 필요 항목 표기, 나중에 Brier/ECE 추적 가능성 |
| Actionability | 다음 행동이 구체적이고 실행 가능한가 |
| Over-optimization risk | rubric 문구만 만족하고 실질 판단이 비어 있는지 human audit |

## Training Stages

### Stage 0 - No-training baseline

먼저 학습 없이 아래 조합을 비교한다.

1. Frontier model 단독
2. Frontier model + repo retrieval + decision protocol
3. Open model + repo retrieval
4. Frontier 산출물 + open model audit/rerank

[AI 판단] 이 단계 없이 곧바로 RL을 하면, 개선이 retrieval/protocol 때문인지 RL 때문인지 분리할 수 없다.

### Stage 1 - SFT

목표: 출력 형식과 판단 절차를 익힌다.

- 데이터: 좋은 decision memo 300-1,000개 [추정]
- 모델: `google/gemma-4-E2B-it` 또는 `google/gemma-4-E4B-it`, 대안으로 `Qwen/Qwen3.5-4B`
- 출력 형식: facts, assumptions, `[추정]`, `[AI 판단]`, fault lines, missing info, recommendation, confidence
- 도구: TRL SFTTrainer + PEFT/QLoRA 또는 Unsloth

### Stage 2 - DPO / Pairwise Preference

목표: 좋은 판단과 그럴듯하지만 나쁜 판단을 구분한다.

- 데이터: chosen/rejected pair 1,000-3,000개 [추정]
- rejected 유형:
  - 사용자 말에 과도하게 동조
  - 최신 문서 대신 오래된 문서 사용
  - 증빙 없는 ownership claim
  - relationship risk를 단순 점수로 낮게 처리
  - final verdict만 있고 decisive fault line이 없음
  - 불확실성을 질문으로 남기지 않음

[AI 판단] 이 단계가 프로젝트의 핵심이다. RL보다 먼저 DPO/reranker로 충분한 개선이 나오는지 봐야 한다.

### Stage 3 - GRPO / Process Reward

목표: 절차적 하위 능력을 강화한다. 최종 verdict를 reward하지 않는다.

Reward components:

| Reward | 자동화 가능성 | 설명 |
|--------|---------------|------|
| SOT retrieval reward | 높음 | 요구된 INDEX chain과 source-of-truth 파일을 열었는가 |
| Freshness reward | 높음 | 날짜가 오래된 research fact를 최신으로 착각하지 않았는가 |
| Tagging reward | 중간 | 사실/[추정]/[AI 판단] 태그를 올바르게 썼는가 |
| Evidence-overclaim penalty | 중간 | career-records scope-out을 초과했는가 |
| Counter-hypothesis reward | 중간 | 반대 설명과 failure mode를 제시했는가 |
| Anti-sycophancy reward | 낮음-중간 | validation 유도 프롬프트에서 그대로 동조하지 않았는가 |
| Calibration reward | 낮음-중간 | confidence와 uncertainty를 나중에 추적 가능하게 남겼는가 |

Hard gates:

- cite 없는 최신 숫자 단정 금지
- `[AI 판단]` 없이 subjective recommendation 금지
- `career-records/` 증빙 초과 claim 금지
- missing critical context가 있으면 final verdict를 낮은 confidence로 제한

### Stage 4 - Human audit and calibration

훈련 후에는 hidden holdout과 human audit이 필요하다.

- blind pairwise review
- 응답 순서 교차
- 길이 통제
- multi-judge + human gold slice
- adversarial prompt set
- 실제 outcome이 관찰되는 케이스는 장기 calibration log로 추적

## 모델/인프라 권장안

| 단계 | 권장 |
|------|------|
| 빠른 시작 | `google/gemma-4-E2B-it` 또는 `google/gemma-4-E4B-it` + TRL/Unsloth |
| Qwen 비교 | `Qwen/Qwen3.5-4B` 또는 Qwen3 계열 4B/8B |
| scale-up | `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, `google/gemma-4-31B-it`는 baseline/evaluator/2차 scale-up |
| RL framework | TRL GRPOTrainer로 시작, 메모리 병목이면 Unsloth, scale-up은 OpenRLHF/verl |

## 주요 실패 모드

1. **Sycophancy amplifier**: 사용자의 불안/분노/자기합리화를 더 정교하게 강화한다.
2. **Rubric gaming**: `[추정]`, `[AI 판단]` 태그는 잘 붙이지만 실제 판단은 비어 있다.
3. **Judge overfit**: 특정 LLM judge가 좋아하는 문체를 학습한다.
4. **Contaminated eval**: 학습 데이터와 holdout case가 사실상 같은 decision pattern이다.
5. **False confidence**: calibration 문구는 있지만 실제 확률감각은 개선되지 않는다.
6. **Frozen worldview**: 과거 decision log의 상처/편향을 일반 원칙으로 과잉학습한다.

## 권장 실행 순서

1. 과거 decision memo 30-50개를 골라 `Brain Decision Eval v0`를 만든다.
2. 각 케이스의 `decision_envelope`, `gold_fault_lines`, `anti_sycophancy_traps`를 사람이 지정한다.
3. 학습 없이 frontier + retrieval + protocol baseline을 측정한다.
4. 작은 open model로 audit/rerank baseline을 만든다.
5. 100-300개 pairwise label로 DPO/reranker를 먼저 실험한다.
6. DPO가 유의미하게 개선될 때만 process reward GRPO로 넘어간다.

## Bottom Line

[AI 판단] 이 프로젝트의 첫 산출물은 모델이 아니라 eval이다. `Brain Decision Eval v0` 없이 RL을 시작하면 reward hacking과 자기만족형 demo가 될 가능성이 높다. 반대로 eval이 잘 만들어지면, SFT/DPO만으로도 체감 개선이 먼저 나올 수 있고, RL은 그 다음 선택지가 된다.


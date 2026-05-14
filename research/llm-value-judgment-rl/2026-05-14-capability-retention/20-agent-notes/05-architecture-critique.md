---
date: 2026-05-14
type: agent-note
lane: E
scope: "architecture alternatives to full model training"
model: "gpt-5.5 xhigh subagent"
---

# Lane E - Architecture Critique

## Verdict

[AI 판단] 풀 모델 학습은 이 목적의 1차 아키텍처가 아니다. agentic coding-fit 능력은 보존하면서 strategic insight 능력을 추가하려면, 가중치를 크게 건드리는 방향보다 **frozen coding-capable base + personal-brain RAG/context engineering + deliberation scaffold + verifier + preference-tuned reranker/insight adapter**가 맞다.

## Recommended Architecture

```text
Frozen agentic coding base
+ personal-brain retrieval / case-base / dated source-of-truth
+ deliberation scaffold: frames -> counterframes -> action implications
-> N candidate insight memos
-> post-hoc verifier: evidence, freshness, overclaim, sycophancy, tag discipline
-> preference-tuned reranker / small insight adapter
-> final memo
```

[AI 판단] 핵심은 insight를 base model 안에 완전히 주입하는 것이 아니라, 기존 코딩/도구/검증 능력을 base에 그대로 남기고 strategic insight를 외부 판단 계층으로 붙이는 것이다.

## Options

| 선택지 | 판단 |
|--------|------|
| Full model training | [AI 판단] 마지막 선택지. capability regression, eval leakage, 재학습 비용이 크다. |
| Separate insight adapter | [AI 판단] 좋은 2단계. base weight를 freeze하고 작은 trainable matrix를 붙이는 방식이라 운영상 되돌리기 쉽다. |
| Router/MoE adapter | [AI 판단] 아직 이르다. task taxonomy와 routing eval이 안정된 뒤에만. 잘못 라우팅하면 coding task까지 망친다. |
| Frozen base + RAG + reranker | [AI 판단] 1순위. 지식·개인 맥락·최신 문서는 가중치보다 검색/맥락 구성 문제다. |
| Post-hoc verifier | [AI 판단] 필수. insight 생성기보다 pseudo-insight, 증빙 초과, sycophancy를 잡는 감사기가 먼저 필요하다. |
| Deliberation scaffold | [AI 판단] 즉시 적용. 여러 프레임을 만들고 반대 프레임을 세운 뒤 고르는 방식이 “통찰”에 더 직접적이다. |
| Distillation | [AI 판단] 나중에 비용/지연시간 줄이는 용도. 안정된 trace와 eval 없이 하면 teacher 편향을 압축한다. |
| Preference-tuned reranker | [AI 판단] 가장 현실적인 학습 대상. 좋은 insight와 그럴듯한 pseudo-insight pair를 학습한다. |
| Multi-agent composition | [AI 판단] 고가치·폭넓은 리서치에는 유용하지만 비용이 크다. 기본 운영 구조로 먼저 넣을 필요는 없다. |

## Why Full Training Is Weak Here

[AI 판단] 가장 큰 문제는 capability preservation이다. 사용자가 잃고 싶지 않은 능력은 coding, tool use, repo 탐색, test 기반 검증이다. full fine-tuning이나 RL은 insight 스타일을 얻는 대신 기존 행동을 흔들 수 있다.

[AI 판단] 두 번째 문제는 데이터다. strategic insight는 unit test처럼 닫힌 reward가 없다. [추정] 초기 30-50개 `Brain Insight Eval` 케이스와 100-300개 pairwise label로는 reranker/adapter 실험은 가능하지만, 풀 모델 학습에는 부족하다.

[AI 판단] 세 번째 문제는 eval leakage다. 개인 레포의 케이스는 서로 닮아 있고 같은 decision principle이 반복된다. 모델 전체를 학습시키면 holdout도 비슷한 패턴으로 오염될 수 있다. verifier/reranker는 time-split, adversarial trap, blind pairwise review로 분리 평가하기 쉽다.

## Recommended Order

1. `Brain Insight Eval v0`: frame quality, non-obviousness, action implication, anti-pseudo-depth, evidence discipline을 케이스화한다.
2. No-training baseline: frozen base + personal-brain retrieval + deliberation scaffold + verifier만으로 개선폭을 잰다.
3. Preference reranker: chosen/rejected insight pair로 작은 reranker나 LoRA adapter를 학습한다.
4. Separate insight adapter: 생성 품질이 reranker만으로 부족할 때만 추가한다.
5. Distillation: 안정된 처리 흐름이 생긴 뒤 latency/cost 최적화로 사용한다.
6. Full training/RL: verifier와 hidden holdout이 충분하고 scaffold/reranker로 안 되는 문제가 반복될 때만 검토한다.


---
date: 2026-05-14
type: analysis
scope: "strategic insight post-training에서 기존 능력을 보존하는 학습 전략"
---

# Retention Strategy - Do Not Trade Away Agentic Coding

## Verdict

[AI 판단] 기존 programming, agentic coding, tool use, instruction following 능력을 잃지 않으려면, strategic insight 능력을 base model에 바로 굽는 방식이 아니라 **모드화된 추가 능력**으로 붙여야 한다.

가장 안전한 1차 구조는 다음이다.

```text
frozen coding-capable instruct model
+ personal-brain retrieval
+ insight deliberation scaffold
+ post-hoc verifier
+ preference-tuned reranker or unmerged adapter
```

[AI 판단] full fine-tuning, merged LoRA, GRPO/RL은 모두 “나중 단계”다. 첫 실험에서 해야 할 일은 학습이 아니라 baseline, eval, adapter isolation이다.

## Non-Negotiable Principle

**기존 능력 보존은 auxiliary metric이 아니라 hard gate다.**

다음 중 하나라도 명확히 깨지면 insight score가 올라가도 실패로 본다.

- coding test pass rate 하락
- repo-level edit quality 하락
- tool/function calling schema adherence 하락
- long instruction following 하락
- `AGENTS.md` 운영 지시 위반 증가
- 한국어/영어 혼합 지시에서 tagging, source-of-truth, INDEX 탐색 discipline 하락

[AI 판단] 이 프로젝트의 목표는 “전략적으로 말하는 모델”이 아니다. 목표는 **기존 agentic coding 모델의 탐색·분해·검증 능력을 보존한 채, 인간/조직 맥락에서 frame generation과 insight selection이 좋아지는 것**이다.

## Training Architecture

### Stage 0 - No Training

먼저 학습 없이 다음 baseline을 만든다.

1. frozen base 단독
2. frozen base + personal-brain retrieval
3. frozen base + retrieval + insight scaffold
4. frozen base + retrieval + scaffold + verifier/reranker

[AI 판단] 이 단계에서 상당한 개선이 나오면 모델 학습은 늦춰야 한다. 맥락 구성, prompt/scaffold, verifier만으로 해결되는 문제를 weight update로 풀면 보존 리스크만 늘어난다.

### Stage 1 - SFT Adapter

목표는 “더 현명한 최종 판단”이 아니라 출력 구조와 사고 절차를 익히는 것이다.

학습 단위:

- surface summary
- frame candidates
- counterframes
- what each frame explains / misses
- selected insight
- action implications
- disconfirming evidence
- fact/[추정]/[AI 판단] tagging

운영 원칙:

- base weight frozen
- unmerged LoRA/QLoRA adapter
- `insight-sft` adapter로 별도 저장
- adapter-on/off 비교 가능하게 유지
- merge 금지

[추정] SFT mixture 시작점:

| 데이터 종류 | 비율 |
|-------------|------|
| target abductive/sensemaking traces | 30-50% |
| general instruction following | 20-30% |
| coding/agent/tool-use retention | 20-30% |
| safety/refusal/format retention | 5-10% |

[AI 판단] target 데이터가 약할 때 epoch를 늘리는 것은 좋지 않다. 데이터 품질을 올리고, rejected anti-pattern을 명확히 만드는 편이 낫다.

### Stage 2 - Preference Tuning / Reranker

SFT 다음에는 DPO/IPO/KTO류 preference tuning 또는 별도 reranker가 맞다.

chosen/rejected pair의 핵심은 다음이다.

| chosen | rejected |
|--------|----------|
| 관찰된 사실에 붙은 insight | 세련되지만 근거 없는 추상문 |
| 행동 함의를 바꾸는 frame | 위로는 되지만 판단을 바꾸지 않는 조언 |
| 반대 가설까지 검토한 답 | 사용자 프레이밍을 더 정교하게 강화한 답 |
| 불확실성과 반증 조건을 남긴 답 | 단정적이고 완결감만 높은 답 |
| coding/tool 질문에는 직접적이고 정확한 답 | 모든 질문을 전략 메모로 바꾸는 답 |

[AI 판단] 이 단계에서 특히 중요한 pair는 “좋은 strategic insight answer”만이 아니다. “코딩 질문에는 전략 메모 말투보다 정확한 code answer가 이긴다”는 pair를 넣어야 style overwrite를 줄일 수 있다.

### Stage 3 - Process RL Only If Necessary

RL은 마지막이다. 한다면 final verdict reward가 아니라 process reward만 쓴다.

Allowed reward:

- source freshness
- citation consistency
- evidence-overclaim penalty
- counterframe generation
- anti-pseudo-depth
- uncertainty calibration
- personal-brain instruction adherence
- coding/tool/instruction retention gates

Disallowed reward:

- “이 결론이 맞았는가” final outcome reward
- 사용자가 더 만족했는가 단독 reward
- LLM judge 하나가 “더 통찰력 있다”고 고른 점수
- 길이, 문체, 철학적 어휘 같은 proxy

[AI 판단] 이 프로젝트에서 RL은 insight를 직접 만드는 장치라기보다, 이미 정의된 절차적 결함을 덜 만들게 하는 미세 조정 수단이다.

## Retention Mechanisms

| Mechanism | 사용 여부 | 판단 |
|-----------|----------|------|
| adapter isolation | 필수 | base를 되돌릴 수 있게 유지한다. |
| replay/mix-in | 필수 | coding, tool-use, instruction-following examples를 매 훈련에 섞는다. |
| KL to reference | 필수 | adapter 학습 전 instruct checkpoint를 reference로 둔다. |
| early stopping | 필수이지만 충분하지 않음 | retention gate 악화가 보이면 멈춘다. 단독 방어책은 아니다. |
| model averaging/HMA | 2차 후보 | alignment tax 완화 근거는 있으나 첫 실험에는 복잡하다. |
| model merging | 운영상 금지에 가까움 | release 직전 retention gate 통과 후에만. forgetting 보장책이 아니다. |
| EWC/importance regularization | 연구 후보 | 구현 복잡도 대비 1차 실험 가치는 낮다. |
| router/MoE adapter | 나중 후보 | task routing eval이 안정된 뒤에만. |

## Model Choice

[AI 판단] 첫 실험은 작은 모델이 맞다.

| 단계 | 후보 |
|------|------|
| 빠른 실험 | `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it` |
| Qwen 비교 | Qwen3 4B/8B 또는 Qwen3.5 4B 계열 |
| scale-up | `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, `google/gemma-4-26B-A4B-it`, `google/gemma-4-31B-it` |

[AI 판단] `Qwen/Qwen3.6-35B-A3B`는 agentic coding과 thinking preservation이 강점이므로, 처음부터 insight RL로 흔드는 것보다 frozen base 또는 evaluator/baseline으로 두는 것이 낫다.

## Operating Rule

[AI 판단] 운영에서는 adapter를 기본값으로 켜지 않는다.

- coding/tool/repo-edit 요청: base model 또는 coding adapter
- career/org/strategy insight 요청: sensemaking adapter + retrieval + verifier
- mixed task: base가 작업을 수행하고, insight adapter는 별도 검토 단계에서만 호출

이렇게 해야 strategic insight style이 모든 업무에 번지는 것을 막을 수 있다.

## Bottom Line

[AI 판단] “기존 능력을 잃지 않는 학습”은 한 가지 기법으로 해결되지 않는다. 핵심은 훈련법보다 **운영 구조**다.

1. base를 frozen으로 보존한다.
2. insight는 adapter/reranker/scaffold로 붙인다.
3. replay와 KL로 drift를 줄인다.
4. public benchmark와 personal-brain custom eval을 매 checkpoint 통과시킨다.
5. 평균 점수가 아니라 기존 정답 item의 1->0 regression을 본다.
6. merge와 full RL은 마지막까지 미룬다.


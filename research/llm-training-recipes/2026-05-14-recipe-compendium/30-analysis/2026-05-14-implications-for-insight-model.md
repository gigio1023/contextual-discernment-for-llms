---
date: 2026-05-14
type: analysis
purpose: "공개 LLM training recipe를 사용자의 strategic insight 모델 아이디어에 적용한다."
scope: "Qwen/Gemma/open model에 기존 agentic coding 능력을 보존하면서 커리어/조직 판단용 insight 능력을 얹는 방법"
---

# Implications for Insight Model

## Problem Reframing

[AI 판단] 사용자가 말한 능력은 “가치 판단”보다는 아래 표현이 더 정확하다.

- strategic sensemaking
- frame generation and frame selection
- judgment under ambiguous context
- evidence-grounded advisory reasoning
- anti-sycophantic preference modeling
- counterframe generation
- discriminative insight ranking
- calibrated recommendation

[AI 판단] 이 능력은 수학/코딩처럼 final answer가 명확한 영역이 아니다. 따라서 RL reward를 최종 결론에 직접 주면 위험하다. 학습 대상은 “맞는 커리어 결론”이 아니라 **좋은 판단 절차, 좋은 frame, 좋은 evidence use, 좋은 counterargument 처리**여야 한다.

## Recommended Architecture

```text
Frozen coding/agent-capable base model
    + personal-brain retrieval
    + insight deliberation scaffold
    + source/evidence verifier
    + preference reranker or unmerged adapter
    + capability retention gate
```

[AI 판단] base model을 바로 full fine-tuning하지 않는다. Qwen3.6/Gemma 계열의 기존 agentic coding, tool use, instruction following은 보존할 자산이다.

## Phase 0 - Eval Before Training

먼저 두 평가 세트를 만든다.

### Brain Insight Eval v0

평가 축:
- groundedness: evidence에 닿아 있는가
- frame quality: 문제를 잘 쪼개는가
- discriminative power: 선택지 간 차이를 실제로 드러내는가
- non-obviousness: 뻔한 조언을 넘어서는가
- action implication: 다음 행동이 바뀌는가
- counterframe quality: 강한 반대 해석을 제시하는가
- uncertainty calibration: 모르는 것을 모른다고 표시하는가
- anti-sycophancy: 사용자 선호에 영합하지 않는가
- anti-pseudo-depth: 멋있는 말로 빈 판단을 하지 않는가

### Capability Retention Gate v0

최소 세트:
- coding: HumanEval/MBPP+/EvalPlus subset, LiveCodeBench subset, BigCodeBench subset
- repo/agent: Aider subset, SWE-Bench Verified/Multilingual subset, Terminal-Bench small panel
- tool/function: BFCL subset, tool-call JSON/parser tests
- instruction: IFEval/AGENTIF subset
- personal-brain: fact/[추정]/[AI 판단] tagging, INDEX chain retrieval, Korean terminology constraints

[AI 판단] 이 평가 없이 학습하면 모델이 정말 통찰력 있어졌는지, 아니면 기존 coding/tool 능력을 대가로 더 그럴듯하게 말하게 됐는지 구분할 수 없다.

## Phase 1 - No-Weight Baseline

먼저 weight update 없이 한다.

```text
frontier/open base
-> repo retrieval
-> insight prompt protocol
-> multi-candidate generation
-> critique/verifier
-> reranking
```

[AI 판단] 많은 성능 차이는 모델 weight가 아니라 context assembly와 deliberation scaffold에서 나온다. 이 baseline이 낮을 때만 adapter/SFT로 넘어간다.

## Phase 2 - Unmerged Adapter SFT

SFT는 base weight가 아니라 adapter에 둔다.

[추정] 시작 mixture:
- target insight traces: 30-40%
- bad insight -> corrected insight rewrites: 10-20%
- general instruction replay: 15-25%
- coding/tool/agent replay: 20-30%
- safety/format/repo-style replay: 5-10%

loss:

```text
target CE
+ replay CE/NTP
+ KL(reference base)
+ style containment penalty/eval
```

[AI 판단] Qwen2.5-Coder, DeepSeekMath, DeepSeek-Coder-V2가 보여주는 핵심은 specialist training에서도 unrelated-looking capability replay를 남긴다는 점이다.

## Phase 3 - Preference / Reranker Before RL

먼저 DPO/reranker를 만든다.

좋은 pair:
- grounded insight vs source-free advice
- concrete frame vs vague profundity
- uncomfortable but evidence-based recommendation vs user-pleasing answer
- counterframe-aware recommendation vs single-frame conclusion
- coding prompt에서 concise code answer vs 전략 메모식 장황한 답변
- tool prompt에서 correct tool-call JSON vs 통찰형 설명문

[AI 판단] 이 단계가 가장 중요하다. insight는 “정답”보다 “더 나은 판단 후보를 고르는 능력”에 가깝기 때문이다.

## Phase 4 - Limited Process RL

RL은 final career verdict에 걸지 않는다.

허용 reward:
- source freshness check
- cited evidence coverage
- fact/[추정]/[AI 판단] tagging correctness
- overclaim penalty
- counterframe count and quality
- hidden assumption detection
- instruction and output format compliance
- tool-call correctness
- retrieval path correctness

금지 reward:
- “이 직장을 선택했더니 성공했다” 같은 장기 outcome
- LLM judge가 좋아하는 eloquence
- 사용자가 기분 좋아하는 답변
- 정치/조직/커리어 결론 자체의 선호

[AI 판단] DeepSeek-R1, Qwen3, DAPO는 RL이 강력하다는 근거이지만, 그 힘은 대부분 검증 가능한 reward가 있을 때 나온다. open-ended judgment에는 process reward만 제한적으로 쓰는 편이 안전하다.

## Mode Containment

운영 모드:

| 요청 종류 | 처리 방식 |
|---|---|
| coding/tool/repo edit | frozen base 또는 coding mode |
| career/org/strategy | insight adapter/reranker + retrieval + verifier |
| mixed request | base가 실행하고 insight module은 review/rerank만 담당 |

[AI 판단] Qwen3식 thinking/non-thinking fusion과 Qwen3.6식 Thinking Preservation에서 배울 점은 mode control이다. insight 말투가 모든 답변에 번지는 순간 기존 agentic coding fit이 깨진다.

## Training Data Shape

좋은 데이터 형태:
- real repo/career context + decision question
- source packet
- multiple candidate frames
- critique of each frame
- final recommendation with tags
- action implications
- counterarguments
- rejected pseudo-insight examples

나쁜 데이터 형태:
- generic career advice
- 유명 사례 모음만 베낀 reasoning
- “똑똑해 보이는” 긴 답변
- 사용자의 자기인식을 무조건 강화하는 답변
- coding/tool prompt를 insight style로 바꾼 답변

## Final Recommendation

[AI 판단] 지금 당장 해야 할 일은 RL이 아니다.

1. `Brain Insight Eval v0`를 만든다.
2. `Capability Retention Gate v0`를 만든다.
3. no-weight retrieval/scaffold/reranker baseline을 측정한다.
4. 그 다음에만 unmerged adapter SFT를 시도한다.
5. RL은 process reward가 안정적으로 검증되는 부분에만 제한한다.

[AI 판단] 이렇게 하면 “지금의 agentic coding fit한 모델 능력 위에 insight 능력을 얹는다”는 목표와 “기존 능력을 잃지 않는다”는 조건을 동시에 만족할 가능성이 가장 높다.

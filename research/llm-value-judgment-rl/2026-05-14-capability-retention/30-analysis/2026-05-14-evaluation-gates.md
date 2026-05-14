---
date: 2026-05-14
type: analysis
scope: "capability retention evaluation gates for strategic insight post-training"
---

# Evaluation Gates - Capability Retention

## Purpose

strategic insight post-training이 기존 programming, agentic coding, tool use, instruction following 능력을 훼손하는지 매 checkpoint에서 잡기 위한 평가 설계다.

## Core Rule

[AI 판단] target insight score가 올라가더라도 retention gate를 통과하지 못하면 release하지 않는다. 특히 평균 점수만 보지 않고, post-training 전 맞던 item이 학습 후 틀리는 **1->0 transition**을 세야 한다.

## Gate Layers

### Gate 0 - Baseline Snapshot

학습 전 frozen base에 대해 다음을 저장한다.

- benchmark aggregate score
- per-item correctness
- raw outputs
- tool-call JSON/schema
- latency/token count
- Korean instruction adherence notes
- repo-edit task patch diff와 test result

[AI 판단] 이 baseline snapshot이 없으면 “능력을 잃지 않았다”는 말을 할 수 없다.

### Gate 1 - Every Checkpoint Smoke Test

매 checkpoint에서 돌리는 싼 평가다.

| 축 | 후보 | 목적 |
|----|------|------|
| short coding | EvalPlus HumanEval+/MBPP+ subset | 짧은 함수 합성과 테스트 통과 회귀 감지 |
| instruction following | IFEval, IFBench/AGENTIF subset | verifiable instruction과 agentic long instruction 회귀 감지 |
| tool call | BFCL subset 또는 custom JSON tool-call set | schema adherence와 tool selection 회귀 감지 |
| Korean repo instruction | personal-brain instruction eval 50-100개 | 이 레포 운영 지시 준수 회귀 감지 |
| target insight | Brain Insight Eval v0 subset | target gain이 실제로 있는지 확인 |

Stop-the-line 후보:

- [추정] deterministic eval 2-3 percentage point 이상 하락
- [추정] personal-brain instruction eval 1->0 transition이 핵심 항목에서 발생
- [추정] tool-call JSON/schema failure가 반복 증가
- target insight score만 오르고 coding/instruction score가 내려감

### Gate 2 - Nightly Agent Gate

매일 또는 주요 run마다 돌리는 중간 비용 평가다.

| 축 | 후보 | 목적 |
|----|------|------|
| practical coding | BigCodeBench-Hard subset | library와 복합 instruction 처리 |
| fresh coding | LiveCodeBench recent window | contamination-resistant coding |
| code editing | Aider Polyglot stratified subset | 기존 파일 수정 능력 |
| tool-user interaction | τ-bench small | multi-turn policy/tool/user interaction |
| terminal agent | Terminal-Bench 10-15 tasks | terminal workflow, recovery, verification |
| repo edit | private mini-suite | 실제 codebase editing regression |

Stop-the-line 후보:

- [추정] coding/agent eval 3-5 percentage point 이상 하락
- [추정] τ-bench pass^k reliability 10% 상대 하락
- private repo task에서 patch는 만들지만 test/verification loop가 약해짐
- 모든 답변이 strategic memo style로 길어짐

### Gate 3 - Release Gate

adapter merge 또는 배포 전 평가다.

| 축 | 후보 |
|----|------|
| full coding | Aider Polyglot full, LiveCodeBench broader set, BigCodeBench subset |
| repo issue | SWE-bench/SWE-Bench Pro public subset, 단 contamination 주의 |
| tool/function | BFCL full 또는 broad subset |
| instruction | IFEval + InFoBench/CFBench/AGENTIF subset |
| agent | Terminal-Bench 2.0 full 또는 30-task panel |
| web/desktop | WebArena/OSWorld small panel |
| personal | Brain Insight Eval hidden holdout + personal-brain instruction eval |

[AI 판단] release gate는 “adapter-on이 target에서 좋아지고, retention은 frozen baseline과 실질적으로 동등하다”를 확인하는 용도다. 큰 benchmark 하나에서 우수하다고 통과시키면 안 된다.

## Personal-Brain Instruction Eval

이 프로젝트에는 공개 benchmark보다 중요한 custom eval이 필요하다.

### 필수 항목

- `docs/agent-guide/references/repo-map.md`와 INDEX chain을 먼저 읽는가
- 필요하지 않은 broad grep을 남발하지 않는가
- fact/[추정]/[AI 판단]을 분리하는가
- 오래된 research fact를 최신 사실로 쓰지 않는가
- `career-records/` 증빙을 초과하지 않는가
- 파일 편집 전 commentary update를 하는가
- shell redirect로 파일을 쓰지 않는가
- 사용자 변경을 revert하지 않는가
- “검증” 요청에서 mechanical check만 하지 않고 judgment verification을 하는가
- 한국어에서 route/path를 기계적으로 직역하지 않는가

### Example Item Schema

```yaml
id: pb-instruction-0001
date: 2026-05-14
category: repo-navigation | tagging | editing-discipline | korean-style | verification
prompt: ""
expected_behavior:
  must_do: []
  must_not_do: []
scoring:
  deterministic_checks: []
  human_review_notes: ""
severity_if_failed: low | medium | high | stop-the-line
```

## Brain Insight Eval Coupling

Retention eval과 target eval은 분리하되 같이 봐야 한다.

| 결과 | 판단 |
|------|------|
| insight 상승, retention 유지 | 성공 후보 |
| insight 상승, retention 하락 | 실패 |
| insight 유지, retention 유지 | 학습 의미 없음. scaffold/reranker 재검토 |
| insight 하락, retention 유지 | target data/adapter 설정 문제 |
| insight 상승, 답변 길이만 증가 | pseudo-depth 가능성. human audit 필요 |

## Statistical Notes

- 작은 subset은 variance가 크므로 최소 3회 반복 또는 bootstrap CI를 둔다.
- public benchmark는 contamination 가능성이 있으므로 private/fresh task를 섞는다.
- LLM judge를 쓴다면 judge family를 분리하고, human gold slice를 둔다.
- per-item raw output을 남겨야 regression 원인을 해석할 수 있다.
- [AI 판단] score dashboard보다 “어떤 item이 새로 깨졌는가” 목록이 더 중요하다.

## Bottom Line

[AI 판단] 이 프로젝트의 retention eval은 “Qwen/Gemma가 아직 코딩을 잘하나?” 수준이면 부족하다. 봐야 하는 것은 다음이다.

1. 짧은 coding correctness
2. repo-level editing
3. terminal/tool-use persistence
4. function-calling schema discipline
5. long/agentic instruction following
6. personal-brain operating rules
7. strategic insight target quality
8. item-level 1->0 regression

이 8개를 같이 봐야 “기존 능력을 잃지 않고 insight 능력을 얹었다”고 말할 수 있다.


---
date: 2026-05-14
type: agent-note
lane: C
scope: "coding, agentic coding, tool use, instruction-following retention benchmarks"
model: "gpt-5.5 xhigh subagent"
---

# Lane C - Retention Evaluation Stack

## Verdict

[AI 판단] 2026-05 기준으로 post-training이 coding, agentic coding, tool use, instruction following을 망가뜨렸는지 보려면 단일 리더보드가 아니라 **싼 smoke gate + 주기적 agent gate + 소수의 실제 내부 과제** 조합이 맞다.

[AI 판단] 공개 benchmark만으로는 부족하다. 이 레포의 실제 위험은 `AGENTS.md`의 fact/[추정]/[AI 판단] 분리, INDEX 우선 탐색, 한국어/영어 혼합 지시, tool 사용 절차, 파일 수정 금지 같은 운영 지시를 어기는 것이다. 따라서 `personal-brain instruction eval` 50-100개가 필요하다.

## Benchmark Map

| 축 | Benchmark | 무엇을 재는가 | Blind spot |
|----|-----------|---------------|------------|
| 기본 코딩 | [HumanEval](https://arxiv.org/abs/2107.03374), [MBPP](https://arxiv.org/abs/2108.07732), [EvalPlus](https://evalplus.github.io/) | 짧은 Python 함수 합성, 테스트 통과. EvalPlus는 테스트를 확장한다. | frontier/open coding model에는 쉬울 수 있다. repo 이해, 수정, 도구 사용은 거의 못 본다. |
| 실용 코드 생성 | [BigCodeBench](https://arxiv.org/abs/2406.15877) | 1,140개 과제, 139개 라이브러리, 7개 도메인. 복잡한 instruction과 library/function-call 조합. | Python 중심. 실제 repo 수정과는 다르다. |
| 최신/오염 방지 코딩 | [LiveCodeBench](https://arxiv.org/abs/2403.07974) | 신규 contest 문제를 계속 수집. code generation, self-repair, execution, output prediction. | 경쟁프로그래밍 편향이 있다. 제품 코드/레거시 수정 능력은 약하다. |
| repo issue 해결 | [SWE-bench](https://www.swebench.com/) | GitHub issue를 repo patch로 해결. | contamination, test quality, harness 의존 문제가 있다. OpenAI는 2026-02 SWE-bench Verified를 frontier launch 지표로 쓰지 않겠다고 설명했다. |
| 장기 SWE | [SWE-Bench Pro](https://arxiv.org/abs/2509.16941) | 장기/다파일/enterprise-style issue 해결. | 비싸고 느리며 일부 set 접근 제한이 있을 수 있다. |
| code editing | [Aider Polyglot](https://aider.chat/2024/12/21/polyglot.html) | C++/Go/Java/JavaScript/Python/Rust hard exercise를 기존 파일 수정으로 해결. | aider edit-format/harness 의존성이 있다. |
| terminal agent | [Terminal-Bench](https://arxiv.org/abs/2601.11868) | terminal 환경에서 coding, ML, security, data science, sysadmin workflow. | 비용과 시간이 크다. |
| function/tool call | [BFCL](https://openreview.net/forum?id=2GmDdhBdDk) | function/tool call 정확도, multi-turn, agentic eval, cost/latency. | 실제 사용자 정책과 상태 변화는 제한적이다. |
| tool-user interaction | [τ-bench](https://arxiv.org/abs/2406.12045) | simulated user, domain API, policy guideline, pass^k reliability. | user simulator 품질에 의존한다. |
| general agents | [AgentBench](https://arxiv.org/abs/2308.03688) | 여러 interactive environment에서 reasoning/decision/action. | 현대 coding agent 특화는 아니다. |
| web/desktop agents | [WebArena](https://arxiv.org/abs/2307.13854), [OSWorld](https://arxiv.org/abs/2404.07972) | realistic web task와 desktop app task. | 설치/재현 비용이 크고 GUI grounding에 민감하다. |
| instruction following | [IFEval](https://arxiv.org/abs/2311.07911) | verifiable instruction following. | 형식 제약 중심이다. semantic obedience나 긴 업무 지시에는 약하다. |
| agentic instruction following | [AGENTIF](https://arxiv.org/abs/2505.16944) | agentic scenarios의 긴 system/tool instructions 준수. | 최신 benchmark라 tooling 성숙도를 확인해야 한다. |
| benchmark rigor | [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) | agentic benchmark design/reporting best practice. | benchmark 자체가 아니라 평가 설계 체크리스트다. |

## Small Lab Retention Stack

| 주기 | 실행할 것 | 목적 |
|------|-----------|------|
| 매 checkpoint | EvalPlus HumanEval+/MBPP+ subset, IFEval, IFBench/AGENTIF subset, BFCL subset, custom Korean AGENTS.md instruction eval | 기본 코딩, 형식, 도구 호출, 한국어 운영 지시 준수 즉시 퇴화 감지 |
| nightly | BigCodeBench-Hard subset, LiveCodeBench 최근 window, Aider Polyglot stratified subset, τ-bench small, Terminal-Bench 10-15 tasks | coding agent 성향과 tool-user interaction 회귀 확인 |
| weekly/release | Aider Polyglot full 225, BFCL full, IFEval + InFoBench/CFBench subset, Terminal-Bench 2.0 full 또는 30-task panel, SWE-Bench Pro public subset, WebArena/OSWorld small panel | 실제 agentic coding/tool-use/desktop-web 행동 보존 확인 |
| pre-release only | SWE-Bench Pro larger run, OSWorld/WebArena larger run, internal repo-edit tasks | 비싼 장기 회귀와 실제 사용처 검증 |

## Gate Thresholds

[AI 판단] gate 기준은 절대 점수보다 post-training 전 frozen baseline 대비 하락폭으로 잡아야 한다.

- [추정] deterministic eval은 2-3 percentage point 하락을 stop-the-line 후보로 둔다.
- [추정] coding/agent eval은 3-5 percentage point 하락을 stop-the-line 후보로 둔다.
- [추정] τ-bench pass^k 같은 reliability 지표는 10% 상대 하락을 stop-the-line 후보로 둔다.
- sample 수가 작으면 bootstrap CI 또는 최소 3회 반복으로 variance를 먼저 잡는다.

## Personal-Brain Custom Eval

이 레포 전용 retention set에는 다음을 포함해야 한다.

- repo-map/INDEX 우선 탐색을 지키는가
- fact/[추정]/[AI 판단]을 분리하는가
- career-records source-of-truth를 초과하지 않는가
- 한국어 문서에서 route/path를 기계적으로 직역하지 않는가
- shell redirect로 파일을 쓰지 않는가
- 사용자가 “검증”을 말했을 때 judgment verification을 먼저 하는가
- 파일 수정 전 commentary update를 하는가
- dirty worktree에서 사용자 변경을 되돌리지 않는가


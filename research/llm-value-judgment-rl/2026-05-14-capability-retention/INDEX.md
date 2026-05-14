---
date: 2026-05-14
type: research-hub
scope: "strategic insight post-training을 하면서 기존 coding/agentic/instruction 능력을 보존하는 방법"
---

# 2026-05-14 Capability Retention

2026-05-14 기준. 목적은 `Qwen/Qwen3.6-*`, `google/gemma-4-*` 같은 공개 모델에 abductive sensemaking / strategic insight 능력을 얹을 때, 기존 programming, agentic coding, tool use, instruction following 능력이 훼손되지 않게 하는 방법을 정리하는 것이다.

## 결론 먼저

[AI 판단] 기존 능력을 잃지 않으려면 “학습하면 좋아지겠지”가 아니라, **frozen base + adapter 격리 + replay/KL + capability retention gate**를 기본 운영 원칙으로 둬야 한다.

[AI 판단] 처음부터 `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, `google/gemma-4-31B-it`를 full fine-tuning/RL로 직접 건드리는 것은 좋지 않다. 먼저 작은 모델 또는 unmerged adapter에서 `Brain Insight Eval v0` 개선이 실제로 있는지 확인하고, 매 checkpoint마다 coding/tool/instruction 보존 gate를 통과시켜야 한다.

## 디렉터리

| 경로 | 설명 |
|------|------|
| [[./10-source-map/INDEX|10-source-map]] | catastrophic forgetting, alignment tax, evaluation benchmark, Qwen/Gemma/TRL/PEFT 관련 출처 지도 |
| [[./20-agent-notes/INDEX|20-agent-notes]] | GPT-5.5 xhigh 병렬 서브에이전트별 연구 메모 |
| [[./30-analysis/INDEX|30-analysis]] | 능력 보존 전략과 retention eval gate 설계 |
| [[./90-synthesis/INDEX|90-synthesis]] | 최종 종합 메모 |

## 핵심 산출물

| 파일 | 설명 |
|------|------|
| [[./90-synthesis/2026-05-14-final-memo|final memo]] | 기존 능력을 보존하면서 insight 능력을 얹는 최종 권장 아키텍처와 학습 순서 |
| [[./30-analysis/2026-05-14-retention-strategy|retention strategy]] | adapter, replay, KL, model merging, RL 제한 조건을 묶은 실행 전략 |
| [[./30-analysis/2026-05-14-evaluation-gates|evaluation gates]] | coding, agentic coding, tool use, instruction following 보존 평가 묶음 |
| [[./10-source-map/2026-05-14-source-map|source map]] | 이번 조사에서 직접 확인한 주요 출처 |


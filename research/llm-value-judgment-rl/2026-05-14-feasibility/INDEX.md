---
date: 2026-05-14
type: research-hub
scope: "복합 가치 판단을 open model RL/post-training으로 개선할 수 있는지 타당성 검토"
---

# 2026-05-14 Value-Judgment RL Feasibility

2026-05-14 기준. 목적은 `Qwen3.6`, `Gemma 4` 같은 공개 모델을 이용해 커리어 판단, 조직 내 위치 판단, 맥락이 두꺼운 주관적 판단을 강화학습으로 개선할 수 있는지 검토하는 것이다.

## 결론 먼저

[AI 판단] 넓은 의미의 아이디어는 타당하다. 다만 정확한 목표는 “가치 판단 능력을 RL로 직접 주입”이 아니라, **좋은 판단을 구성하는 절차적 하위 능력을 rewardable unit으로 쪼개 학습시키는 것**이어야 한다.

[AI 판단] 가장 현실적인 1차 목표는 open model이 GPT-5.5나 Claude Opus 4.7보다 최종 판단을 더 잘 내리는 것이 아니라, frontier model + repo retrieval의 산출물을 **개인 decision log, 증빙 규칙, anti-sycophancy 기준으로 감사하거나 rerank하는 decision-audit system**이다.

## 디렉터리

| 경로 | 설명 |
|------|------|
| [[./10-source-map/INDEX|10-source-map]] | 직접 웹 교차확인한 논문/공식 자료 지도 |
| [[./20-agent-notes/INDEX|20-agent-notes]] | GPT-5.5 xhigh 병렬 서브에이전트별 연구 메모 |
| [[./30-analysis/INDEX|30-analysis]] | 주장 감사, 실험 설계, 판단 구조화 |
| [[./90-synthesis/INDEX|90-synthesis]] | 최종 종합 메모 |

## 핵심 산출물

| 파일 | 설명 |
|------|------|
| [[./90-synthesis/2026-05-14-insight-reframing|insight reframing]] | 사용자의 보정 이후, 목표를 final verdict가 아니라 abductive sensemaking과 strategic insight generation으로 재정의한 최신 결론 |
| [[./90-synthesis/2026-05-14-final-memo|final memo]] | 사용자 아이디어에 대한 최종 타당성 판단과 권장 실행 방향 |
| [[./30-analysis/2026-05-14-experiment-design|experiment design]] | `Brain Decision Eval v0`와 SFT/DPO/GRPO 단계별 실험 설계 |
| [[./30-analysis/2026-05-14-argument-audit|argument audit]] | 원 주장 중 맞는 부분, 약한 부분, 범주 오류, 더 좁은 재정의 |
| [[./10-source-map/2026-05-14-source-map|source map]] | RLHF/RLVR/PRM/open-ended reward/value eval 관련 주요 출처 |

---
date: 2026-05-14
type: research-hub
model: claude-opus-4-7
scope: "GPT-5.5 xhigh 트랙 옆에서 Claude Opus 4.7로 돌린 보완 리서치 3건. 데이터, 컴퓨트, 위험."
---

# 2026-05-14 Claude Opus 4.7 Supplementary Review

같은 날 진행된 [[../2026-05-14-feasibility/INDEX|feasibility 트랙]]과 [[../2026-05-14-capability-retention/INDEX|capability-retention 트랙]] 옆에, Claude Opus 4.7 병렬 서브에이전트 3개로 돌린 보완 리서치 묶음. 기존 두 트랙이 충분히 다루지 않은 세 축을 채운다.

**상위**: [[../INDEX|llm-value-judgment-rl]]

## 왜 따로 묶었나

- 기존 두 트랙은 GPT-5.5 xhigh 서브에이전트가 작성. 모델/스타일/관점이 다르면 같은 결론에 다른 결을 더할 수 있음.
- 사용자가 LLM 학습 실무에서 1-2년 떨어져 있어서, 2026 Q1-Q2 SOTA 스택과 현실적 비용 견적이 별도 묶음으로 필요.
- 데이터 파이프라인과 personal-data reward 위험은 기존 노트에서 단편적으로만 다뤄짐. 깊이 있는 별도 처리가 필요.

## 디렉터리

| 파일 | 한 줄 |
|------|-------|
| [[./01-data-curation-synthetic-pipeline]] | brain repo seed audit + 2025-2026 synthetic data 파이프라인. 80% synthetic, 20% brain anchor, anti-pseudo-depth 500쌍이 핵심 차별화 |
| [[./02-compute-stack-2026-sota]] | TRL v1.4.0(2026-05-09) + Unsloth + vLLM 코로케이트가 새 디폴트. 8개월 누적 클라우드 $250-650 추정. 컴퓨트는 더 이상 병목 아님 |
| [[./03-personal-data-reward-risks]] | personal brain data를 reward로 쓸 때의 12개 실패 모드와 testable safeguard. identity foreclosure가 가장 과소평가된 위험 |

## 핵심 결론

[AI 판단] 세 노트가 공통으로 가리키는 메시지는 다음과 같다.

1. **데이터가 병목이지 알고리즘이 병목이 아니다.** 기존 두 트랙은 SFT/DPO/GRPO 선택과 retention 전략에 무게가 실려 있지만, brain repo seed는 80-100건뿐이고 anti-pseudo-depth pair는 공개 corpus에서 못 구한다. 시간의 대부분은 페어 합성과 contamination 방어에 들어가야 한다.
2. **컴퓨트는 더 이상 핑계가 아니다.** 8개월 전체 파이프라인(SFT + DPO + GRPO on 27B / 35B-A3B / 31B)이 클라우드 $250-650 [추정] 범위로 들어온다. 사용자가 컴퓨트 때문에 망설일 이유가 없음.
3. **가장 큰 위험은 sycophancy가 아니라 identity foreclosure다.** 모델이 사용자의 과거 결정 trajectory를 정상화해서, 진짜 pivot이 필요한 순간 그 옵션을 보이지 않게 만드는 것. sycophancy literature가 이 mode를 잘 커버하지 못함.
4. **N=1 advisory model의 deprecation 시점을 미리 정의해야 한다.** frontier + retrieval로 같은 품질 나오는 순간 어댑터를 deprecate한다는 종료 조건 없이는 sunk cost로 끌고 가게 됨.

## 기존 트랙과의 관계

이 묶음은 기존 두 트랙의 결론을 **뒤집지 않는다**. 다만:

- feasibility 트랙의 "RL은 마지막에" 결론은 유지. 다만 그 앞에 데이터 파이프라인이 6개월 가량 필요하다는 점을 강하게 추가.
- capability-retention 트랙의 frozen base + unmerged adapter 구조는 유지. 다만 retention gate만으로는 부족하고, **personal-data-specific drift gate**(identity foreclosure 측정, 동의율 calibration drift)가 필요하다는 점을 추가.
- recipe-compendium의 알고리즘 다양성은 유용하지만, 솔로 운영자 6개월 일정에서는 TRL+Unsloth+QLoRA NF4+DoRA로 좁히는 게 합리적.

## 산출물 형식

각 노트는 다음을 포함한다.

- 3-level tagging: 사실 / `[추정]` / `[AI 판단]`
- 10건 이상 실 출처 (arxiv, HF, 공식 docs)
- Korean-primary, 정확한 모델명 (Qwen/Qwen3.6-27B, google/gemma-4-31B-it 등)
- 자체 [AI 판단] section에서 기존 synthesis와의 차이/이견 명시

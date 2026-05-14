---
date: 2026-05-14
purpose: "LLM training recipe를 랩별, 단계별, 공개도별로 정리해 향후 insight-training 설계의 근거 자료로 사용한다."
scope: "기존 agentic coding 능력을 보존하면서 strategic insight 능력을 추가하려는 프로젝트에 필요한 공개 학습 레시피"
---

# 2026-05-14 Recipe Compendium

LLM pretraining, continued pretraining, instruction tuning, preference optimization, RLHF/RLVR, reasoning RL, agentic coding training recipe를 한 곳에 모은 compendium.

- **상위**: [[../INDEX|llm-training-recipes]]
- **관련 결론**: [[../../llm-value-judgment-rl/2026-05-14-capability-retention/90-synthesis/2026-05-14-final-memo|기존 능력 보존 최종 메모]]

## 디렉터리

| 경로 | 설명 |
|------|------|
| [[00-assets/INDEX|00-assets/]] | 수집한 PDF와 외부 자산 인덱스 |
| [[10-source-map/INDEX|10-source-map/]] | 공식 출처, PDF/URL, 공개도, recipe relevance 맵 |
| [[20-lab-notes/INDEX|20-lab-notes/]] | 병렬 에이전트 조사 결과를 랩/계열별로 정리한 노트 |
| [[30-analysis/INDEX|30-analysis/]] | recipe taxonomy, cross-lab patterns, insight-training 적용 분석 |
| [[90-synthesis/INDEX|90-synthesis/]] | 최종 판단과 읽기 순서 |

## 빠른 결론

[AI 판단] 이 compendium의 핵심은 “모델을 어떻게 더 똑똑하게 만들까”가 아니라 **새 능력을 얹을 때 기존 능력을 어떻게 보존할까**다. Qwen, DeepSeek, Nemotron, Tülu, Llama 3, Command A 사례는 모두 specialist 능력을 만들 때도 general/code/math/tool replay와 평가 게이트를 남긴다.

[AI 판단] 개인/조직 판단용 insight 능력을 학습하려면 Qwen3식 thinking/non-thinking 분리, DeepSeek-R1식 cold-start reasoning + GRPO + rejection-sampled SFT, Tülu/Open-Instruct식 SFT-DPO-RLVR 파이프라인, Qwen3-Coder-Next/DeepSeek-V3.2식 executable agent task를 조합하되, base model은 frozen 또는 unmerged adapter로 보호하는 편이 안전하다.

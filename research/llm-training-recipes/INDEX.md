---
date: 2026-05-14
purpose: "공개 LLM pretraining/post-training recipe, technical report, playbook, model card를 모아 재사용 가능한 학습 지식으로 정리한다."
scope: "Hugging Face/AI2, Qwen, DeepSeek, Meta, Google, Mistral, Cohere, NVIDIA, Microsoft, Databricks/MosaicML, Apple, OpenAI, Anthropic 등 2026-05 기준 공개 자료"
---

# llm-training-recipes/

공개 LLM 학습 레시피와 기술 보고서를 적재하는 연구 허브.

- **상위**: [[../INDEX|research]]
- **관련 연구**: [[../llm-value-judgment-rl/INDEX|llm-value-judgment-rl]], [[../post-training-rl/INDEX|post-training-rl]]

## 하위 디렉터리

| 경로 | 설명 |
|------|------|
| [[2026-05-14-recipe-compendium/INDEX|2026-05-14-recipe-compendium/]] | 2026-05-14 기준 LLM 학습 레시피 대형 수집: PDF 자산, 소스맵, 랩별 조사 노트, 교차 분석, 최종 메모 |

## 운영 원칙

- PDF로 받을 수 있는 공식 논문/보고서는 `00-assets/pdfs/`에 저장한다.
- PDF가 없거나 모델 카드/블로그가 더 1차 출처인 경우는 URL을 소스맵에 남긴다.
- “재현 가능한 recipe”와 “기술 보고서/제품 설명”을 분리해 등급화한다.
- 3개월 이상 지난 수치나 최신 모델 상태를 다시 인용할 때는 재검증한다.

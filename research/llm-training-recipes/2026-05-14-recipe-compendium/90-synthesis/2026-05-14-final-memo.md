---
date: 2026-05-14
type: synthesis
purpose: "공개 LLM training recipe 조사 결과를 최종 결론으로 정리한다."
scope: "기존 agentic coding 능력을 보존하면서 strategic insight 능력을 추가하려는 연구"
---

# Final Memo - LLM Training Recipe Compendium

## Verdict

[AI 판단] 사용자의 아이디어는 타당하지만, 표현을 바꿔야 한다. 목표는 “가치 판단을 강화학습한다”가 아니라 **strategic sensemaking / insight selection / evidence-grounded judgment mode를 기존 agentic coding 모델 위에 안전하게 얹는 것**이다.

[AI 판단] 공개 recipe들을 종합하면, 바로 Qwen3.6/Gemma 계열에 insight-only SFT/RL을 거는 방식은 위험하다. 더 안전한 구조는 다음이다.

```text
Frozen coding/agent-capable base
+ retrieval
+ insight scaffold
+ verifier
+ preference reranker or unmerged adapter
+ hard retention gates
```

## What Was Loaded

2026-05-14 기준으로 PDF 51개를 `00-assets/pdfs/`에 저장했다.

핵심 묶음:
- Hugging Face/AI2: Smol Training Playbook, SmolLM2, FineWeb, OLMo, OLMo 2, OLMoE, Tülu 3
- Qwen: Qwen, Qwen2, Qwen2.5, Qwen2.5-Coder, Qwen2.5-Math, Qwen3, Qwen3-Coder-Next
- DeepSeek: DeepSeek LLM, Coder, Math, V2, Coder-V2, V3, R1, V3.2
- Frontier/open labs: Llama 2/3, Gemma/Gemini, Mistral/Mixtral, Command A, Nemotron, Phi, OpenELM, Apple foundation models
- Alignment/methods: InstructGPT, Constitutional AI, DPO, SimPO, KTO, ORPO, DAPO, Unpacking DPO/PPO

Qwen3.6, Nanotron/Ultra-Scale Playbook, Open-R1, DBRX/MPT, xAI Grok 등은 PDF가 없거나 model card/blog/code가 더 좋은 1차 출처라 URL로 남겼다.

## Best Sources by Use

| 목적 | 먼저 읽을 자료 |
|------|------|
| 재현 가능한 base pretraining 기준 | OLMo, OLMo 2, OpenELM, Nemotron 3 |
| 데이터 품질과 small model recipe | Smol Training Playbook, SmolLM2, FineWeb, Phi-4, Gemma 3 |
| specialist training에서 기존 능력 보존 | Qwen2.5-Coder, Qwen2.5-Math, DeepSeekMath, DeepSeek-Coder-V2 |
| reasoning RL / RLVR | DeepSeek-R1, Qwen3, Tülu 3, DAPO, Open-R1 |
| agentic coding retention | Qwen3-Coder-Next, DeepSeek-V3.2, Qwen3.6 model cards |
| preference/reranker | InstructGPT, DPO, Unpacking DPO/PPO, Command A, Llama 3 |
| infra/scaling | Nanotron/Ultra-Scale, DeepSeek-V3, DBRX/MosaicML LLM Foundry, Nemotron |

## Key Insight

[AI 판단] 거의 모든 강한 recipe가 같은 말을 한다.

1. Capability target과 eval을 먼저 정한다.
2. 데이터는 양보다 mixture와 filtering이 중요하다.
3. specialist 능력을 만들 때도 general/code/math/tool replay를 남긴다.
4. reasoning RL은 cold-start, SFT, rejection sampling, mode fusion이 붙은 staged pipeline이다.
5. RL reward는 검증 가능한 process에 걸어야 한다.
6. 기존 능력 보존은 평균 점수가 아니라 item-level regression으로 본다.

## Direct Answer to the User's Idea

[AI 판단] RL 자체가 답은 아니다. RL은 마지막에 아주 제한적으로 쓰는 도구다.

더 나은 실행안:

1. `Brain Insight Eval v0`를 만든다.
2. `Capability Retention Gate v0`를 만든다.
3. weight update 없이 retrieval/scaffold/reranker baseline을 만든다.
4. 필요하면 unmerged adapter SFT를 한다.
5. preference/reranker로 좋은 insight와 pseudo-insight를 구분한다.
6. RL은 source freshness, overclaim penalty, tagging, counterframe, tool-call correctness 같은 process reward에만 쓴다.
7. 매 checkpoint마다 coding/tool/instruction item의 `1->0 regression`을 센다.

## Reading Order

1. [[../10-source-map/2026-05-14-source-map|source map]]
2. [[../30-analysis/2026-05-14-recipe-taxonomy|recipe taxonomy]]
3. [[../30-analysis/2026-05-14-cross-lab-patterns|cross-lab patterns]]
4. [[../30-analysis/2026-05-14-implications-for-insight-model|implications for insight model]]
5. 필요할 때 [[../20-lab-notes/INDEX|lab notes]]로 내려간다.

## Bottom Line

[AI 판단] 기존 agentic coding 능력을 잃지 않고 insight 능력을 얹으려면, 모델을 “새 성격”으로 덮어쓰지 말고 **별도 insight mode와 reranker/adapter를 붙이고, replay/KL/retention gate를 hard constraint로 둬야 한다.**

[AI 판단] 다음 산출물은 논문 요약이 아니라 `Brain Insight Eval v0`와 `Capability Retention Gate v0` 설계 문서여야 한다.

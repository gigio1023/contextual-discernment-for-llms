---
date: 2026-05-14
type: analysis
purpose: "LLM training recipe를 재사용 가능한 유형으로 분류한다."
scope: "2026-05-14 compendium에 수집된 공개 technical report, playbook, model card, code repository"
---

# Recipe Taxonomy

## 1. Transparent Base Pretraining Recipes

대표: OLMo, OLMo 2, Apple OpenELM, FineWeb, Nemotron 3.

특징:
- 데이터 구성과 필터링이 모델 구조만큼 중요하게 공개된다.
- config, code, logs, checkpoint, eval이 함께 공개될수록 recipe 가치가 높다.
- loss curve뿐 아니라 downstream eval을 학습 의사결정에 넣는다.

[AI 판단] insight-training 프로젝트에서 base pretraining을 직접 반복할 가능성은 낮다. 그래도 이 계열은 “학습 실험이 언제 재현 가능한 지식이 되는가”의 기준선을 제공한다.

## 2. Data-Centric Small Model Recipes

대표: SmolLM2/3, Phi-3/Phi-4, Gemma 2/3, OpenELM.

특징:
- 작은 모델은 token budget보다 data quality, curriculum, teacher distillation, mixture timing의 영향이 커진다.
- synthetic data를 단순 증강이 아니라 curriculum의 핵심 재료로 쓴다.
- small model이라도 과학적 eval과 ablation이 없으면 recipe가 아니라 사례담에 가깝다.

[AI 판단] Qwen3.6나 Gemma 4 계열에 insight 능력을 얹는다고 해도 핵심은 “많은 사례”가 아니라 “구분력이 있는 사례”다. 좋은 insight와 pseudo-insight를 가르는 pair를 만드는 일이 token 수보다 중요하다.

## 3. Specialist Continued Pretraining Recipes

대표: Qwen2.5-Coder, Qwen2.5-Math, DeepSeek-Coder, DeepSeekMath, DeepSeek-Coder-V2.

특징:
- specialist 모델도 specialist data만 먹이지 않는다.
- Qwen2.5-Coder는 code/text/math mixture를 유지하고, DeepSeekMath는 math/code/natural language mixture를 유지한다.
- repo-level context, FIM, test/compiler feedback, rule verifier처럼 task-specific structure를 넣는다.

[AI 판단] 이것이 기존 능력 보존에 가장 직접적인 근거다. insight training에서도 career/strategy 데이터만 넣으면 coding/tool/instruction style이 망가질 수 있다. coding/tool/general replay를 mixture에 남겨야 한다.

## 4. Reasoning RL / RLVR Recipes

대표: DeepSeek-R1, Qwen3, DAPO, Tülu 3, Open-R1.

특징:
- 바로 RL을 걸지 않고 cold-start trace 또는 SFT로 언어/format/readability를 먼저 잡는다.
- reward는 가능한 한 verifiable해야 한다. math/code는 rule-based verifier, tool use는 execution result, format은 parser로 검증 가능하다.
- RL 후 rejection sampling으로 새 SFT data를 만들거나, thinking/non-thinking fusion으로 mode를 통합한다.

[AI 판단] open-ended career judgment에 final answer reward를 주는 것은 위험하다. reward는 evidence tagging, source freshness, counterframe coverage, overclaim penalty, instruction/tool compliance 같은 process reward에 제한해야 한다.

## 5. Preference / Reranking Recipes

대표: InstructGPT, Llama 2/3, Command A, DPO, SimPO, KTO, ORPO, Unpacking DPO/PPO.

특징:
- preference data 품질이 알고리즘 차이보다 큰 경우가 많다.
- rejected answer가 왜 나쁜지 설계하지 않으면 모델은 말투만 학습한다.
- DPO류는 RL보다 단순하지만 forgetting이나 style overwrite를 자동으로 막지 않는다.

[AI 판단] insight 능력에는 RL보다 preference/reranker가 먼저다. “깊은 척하는 답변”, “사례를 억지로 끼워 맞춘 답변”, “사용자 정서를 맞추는 sycophancy”, “coding prompt에 전략 메모를 쓰는 답변”을 rejected로 넣어야 한다.

## 6. Synthetic Data / Distillation Recipes

대표: Phi-4, Nemotron, Llama 3, Qwen3 strong-to-weak distillation, DeepSeek-R1 distill, Gemma 3.

특징:
- strong teacher로 synthetic data를 만들고 reward/filter/model committee로 걸러낸다.
- synthetic data는 양보다 filtering과 diversity가 중요하다.
- distillation은 capability injection이면서 style injection이기도 하다.

[AI 판단] strategic insight는 고품질 human label이 비싸다. 따라서 user-brain 문서 + frontier teacher + adversarial reviewer + verifier로 pair/traces를 만들되, teacher 문체를 그대로 복사하지 않도록 source tagging과 style-containment eval이 필요하다.

## 7. Agentic Coding / Executable Environment Recipes

대표: Qwen3-Coder-Next, DeepSeek-V3.2, Qwen3.6 model card, Tülu/Open-Instruct 일부, SWE/Terminal/LiveCodeBench 계열.

특징:
- “코드를 그럴듯하게 쓰기”가 아니라 Docker/test/search/tool/Jupyter 환경에서 실행 가능한 trajectory를 훈련/평가에 넣는다.
- long-context repo handling, patch generation, tool-call format, terminal usage가 별도 능력으로 다뤄진다.

[AI 판단] 기존 agentic coding 능력을 잃으면 안 되는 조건에서는 이 계열이 retention set의 핵심이다. MMLU류 평균 점수로는 regression을 잡을 수 없다.

## 8. Infra / Scaling Recipes

대표: Nanotron/Ultra-Scale Playbook, DeepSeek-V3 FP8/DualPipe, DBRX/MosaicML LLM Foundry, Nemotron.

특징:
- distributed strategy, memory, storage, checkpoint, node failure, throughput/MFU가 recipe의 일부다.
- model quality issue처럼 보이는 문제가 infra bottleneck이나 data loader issue일 수 있다.

[AI 판단] 개인 프로젝트 단계에서는 전체 pretraining infra를 재현하기보다 LoRA/adapter/reranker/SFT/GRPO 실험 harness를 깨끗하게 만드는 것이 우선이다. 다만 logs, checkpoint, reproducibility metadata는 처음부터 남겨야 한다.

## Bottom Line

[AI 판단] 이 프로젝트에 필요한 recipe는 하나가 아니라 조합이다.

- 재현성 기준: OLMo/OpenELM/Nemotron/FineWeb
- insight data 품질 기준: Smol/Phi/Gemma/FineWeb
- specialist 보존 기준: Qwen-Coder/Math, DeepSeek-Coder/Math
- reasoning RL 기준: DeepSeek-R1, Qwen3, DAPO, Tülu 3
- agentic retention 기준: Qwen3-Coder-Next, DeepSeek-V3.2, Qwen3.6 model card
- infra 기준: Nanotron, LLM Foundry, DeepSeek-V3

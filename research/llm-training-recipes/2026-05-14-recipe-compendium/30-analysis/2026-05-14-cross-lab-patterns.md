---
date: 2026-05-14
type: analysis
purpose: "랩별 recipe에서 반복되는 패턴을 추출한다."
scope: "Hugging Face, AI2, Qwen, DeepSeek, Meta, Google, Cohere, NVIDIA, Microsoft, Apple, Databricks/MosaicML"
---

# Cross-Lab Patterns

## 1. Capability Target과 Eval이 먼저 온다

Smol Training Playbook, Tülu 3, Qwen3, DeepSeek-R1, Command A는 모두 “무엇을 잘하게 만들 것인가”와 “무엇으로 볼 것인가”가 먼저다.

[AI 판단] insight 모델도 “커리어 판단을 잘한다”로 시작하면 실패한다. 최소한 groundedness, frame quality, discriminative power, counterframe quality, action implication, anti-pseudo-depth, anti-sycophancy처럼 평가 축을 먼저 쪼개야 한다.

## 2. Specialist Training에서도 Replay를 남긴다

Qwen2.5-Coder는 code/text/math mixture를 유지하고, DeepSeekMath는 math/code/natural language mixture를 유지한다. DeepSeek-Coder-V2도 code/math/natural language를 섞는다.

[AI 판단] 이 패턴은 기존 능력 보존 논의의 핵심이다. insight SFT/RL이 career/strategy 문서만 먹으면 모델은 agentic coding prompt에서도 길고 추상적인 판단문을 내놓는 쪽으로 밀릴 수 있다.

## 3. Reasoning RL은 Staged Pipeline이다

DeepSeek-R1은 cold-start SFT -> reasoning RL -> rejection sampling + SFT -> final RL이다. Qwen3는 long-CoT cold start -> reasoning RL -> thinking mode fusion -> general RL이다. Tülu 3는 SFT -> DPO -> RLVR이다.

[AI 판단] “reward만 잘 주면 된다”가 아니다. format/readability/mode control을 먼저 잡고, RL 결과를 다시 SFT data로 정제하거나 mode fusion으로 통합한다.

## 4. Verifiable Reward가 있는 영역에서 RL이 강하다

DeepSeekMath, DeepSeek-R1, Qwen2.5-Math, DAPO, Tülu 3는 math/code/tool/format처럼 검증 가능한 reward를 활용한다.

[AI 판단] 조직 내 위치나 커리어 판단의 최종 결론은 검증 가능한 reward가 아니다. 대신 process reward를 써야 한다. 예: source freshness, evidence-overclaim penalty, fact/[추정]/[AI 판단] tagging, counterframe generation, tool-call correctness.

## 5. Synthetic Data는 이제 표준 재료지만, Filtering이 본체다

Phi-4, Nemotron, Llama 3, Qwen3, DeepSeek-R1, Gemma 3는 모두 synthetic data 또는 distillation을 적극 사용한다.

[AI 판단] synthetic insight trace를 만들 수는 있다. 다만 “좋은 말”을 대량 생성하면 모델은 pseudo-depth를 학습한다. adversarial rejection, source-grounded review, hidden eval, style containment가 없으면 역효과가 난다.

## 6. Thinking Mode와 Non-Thinking Mode를 분리한다

Qwen3는 thinking/non-thinking을 통합하고, Qwen3.6은 Thinking Preservation을 강조한다. DeepSeek-V3.2도 thinking tool-use와 non-thinking tool-use를 함께 다룬다.

[AI 판단] insight 능력은 별도 모드로 둬야 한다. coding/tool request에서는 간결한 실행이 우선이고, career/org strategy request에서만 sensemaking mode가 켜져야 한다.

## 7. Agentic 능력은 실행 환경으로 평가한다

Qwen3-Coder-Next와 DeepSeek-V3.2는 executable software task, Docker, test, search, tool feedback을 포함한다. 단순 code generation benchmark보다 repo-level, terminal, tool-call format이 중요해졌다.

[AI 판단] 기존 agentic coding 능력을 보존하려면 release gate가 아니라 checkpoint gate로 LiveCodeBench, Aider, SWE-Bench Verified/Multilingual, Terminal-Bench, BFCL/function calling, long-context repo editing을 봐야 한다.

## 8. 공개도는 성능과 별개다

Gemini/GPT-4/Grok은 성능이나 시장 중요도는 크지만 recipe 공개도는 낮다. OLMo/OpenELM/Nemotron 3/FineWeb/Tülu는 성능 최상위가 아니어도 recipe 자산으로는 더 가치 있다.

[AI 판단] 이 compendium에서는 “강한 모델”과 “배울 수 있는 recipe”를 분리해야 한다. 후자가 이 프로젝트에는 더 중요하다.

## 9. Post-Training은 SFT 하나로 끝나지 않는다

Llama 3, Tülu 3, Command A, Qwen3, DeepSeek-R1은 여러 round의 SFT, rejection sampling, DPO/PPO/GRPO/RLVR, distillation, model merging을 조합한다.

[AI 판단] insight 능력도 single-shot SFT보다 `candidate generation -> critique -> preference/rerank -> limited process RL -> retention audit` 흐름이 맞다.

## 10. Retention은 평균 점수가 아니라 Regression Item을 본다

기존 능력 보존 연구와 post-training recipe를 합치면, 평균 benchmark 개선만으로는 충분하지 않다.

[AI 판단] capability retention gate는 “이전 checkpoint가 맞춘 item을 새 checkpoint가 틀린 경우”를 직접 세야 한다. 평균 점수 상승 속에 coding/tool format regression이 묻히면 안 된다.

## Pattern Summary

[AI 판단] 랩별 차이는 있지만 반복되는 골격은 다음이다.

```text
target capability definition
-> data construction and filtering
-> small ablations / early eval
-> staged training
-> preference or verifier-guided selection
-> RL only where reward is reliable
-> retention and mode-control gates
-> final model only after regression audit
```

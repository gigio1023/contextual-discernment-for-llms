---
date: 2026-05-14
type: synthesis
scope: "LLM 복합 가치판단을 open model RL/post-training으로 개선할 수 있는지 최종 판단"
---

# Final Memo - Can RL Improve LLM Value Judgment?

> 2026-05-14 보정: 이 메모는 최초 질문을 “커리어/조직 판단의 최종 decision quality를 개선할 수 있는가”로 읽고 작성한 1차 결론이다. 이후 사용자 уточ정에 따라 핵심 목표는 최종 verdict가 아니라, 불완전한 인간/조직 맥락에서 **우아하고 통찰력 있는 insight를 도출하는 능력**으로 재정의되었다. 보정된 결론은 [[./2026-05-14-insight-reframing|2026-05-14-insight-reframing.md]]를 우선 참조한다.

## Verdict

[AI 판단] 네 아이디어는 **문제의식은 맞고, 원래 형태는 과하며, 좁힌 형태는 충분히 실험 가치가 있다.**

GPT-5.5, Claude Opus 4.7 같은 frontier model도 커리어 판단, 조직 내 위치 판단, long-horizon personal strategy처럼 정답이 없고 맥락이 두꺼운 문제에서 약해질 수 있다. 이 약점은 단순 지능 부족이라기보다 reward/evaluation 구조의 문제다. 수학·코딩은 final answer나 test가 있고, 커리어 판단은 delayed outcome, 반사실, 개인 가치, 조직정치, 감정 상태가 섞인다.

다만 [AI 판단] “Qwen3.6/Gemma 4를 RL로 학습시켜 frontier model보다 더 좋은 최종 가치 판단을 하게 만들자”는 목표는 현재 연구 근거상 너무 넓다. 더 타당한 목표는 다음이다.

> 공개 모델을 사용해, frontier model + repo retrieval이 만든 커리어/조직 판단 메모를 개인 decision log와 증빙 규칙에 비춰 감사하고 rerank하는 **personal decision-audit model**을 만든다.

## 왜 수학/코딩 RL은 잘 되고, 가치판단 RL은 어려운가

DeepSeek-R1, DAPO, RLVR 계열은 수학·코딩·STEM처럼 정답 검증이 가능한 영역에서 강하다. DeepSeek-R1은 GRPO/RL을 통해 self-reflection, verification, strategy adaptation 같은 패턴이 나타났다고 보고했고, DAPO도 Qwen2.5-32B에서 AIME 2024 50점을 보고했다. 하지만 이 성과의 중심은 rule-based reward, answer accuracy, code test 같은 verifier다.

가치판단에는 이런 verifier가 없다. “이 회사에 지원했어야 했는가”, “내 조직 내 위치를 어떻게 봐야 하는가”는 몇 달 뒤에도 명확히 채점되지 않는다. 안 지원했을 때의 반사실은 모른다. 조직정치 판단은 관찰 가능한 신호가 적고, 사용자 감정과 자기합리화가 reward를 오염시킬 수 있다.

[AI 판단] 그래서 final verdict를 reward로 삼으면 안 된다. reward는 절차에 걸어야 한다.

주요 근거는 [DeepSeek-R1](https://arxiv.org/abs/2501.12948), [DAPO](https://huggingface.co/papers/2503.14476), [Verifiable Process Rewards](https://arxiv.org/abs/2605.10325), [From Verifiable Dot to Reward Chain](https://arxiv.org/abs/2601.18533), [The Fragility of Moral Judgment in LLMs](https://arxiv.org/abs/2603.05651), [Towards Understanding Sycophancy in Language Models](https://www.anthropic.com/news/towards-understanding-sycophancy-in-language-models/), [Qwen3.6](https://github.com/QwenLM/Qwen3.6), [Gemma 4](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/)이다. 전체 출처 지도는 [[../10-source-map/2026-05-14-source-map]]에 있다.

## 학습 가능한 하위 능력

이 프로젝트에서 실제로 학습 가능한 것은 다음이다.

- 필요한 레포 문서와 source-of-truth를 찾는 능력
- 오래된 research fact와 최신 판단을 구분하는 능력
- 사실, `[추정]`, `[AI 판단]`을 분리하는 능력
- `career-records/` 증빙을 초과하지 않는 능력
- 사용자의 프레이밍에 동조하지 않고 반대 가설을 제시하는 능력
- 이해관계자, power dynamics, timing, downside를 분리하는 능력
- confidence와 uncertainty를 장기 calibration 가능한 형태로 남기는 능력
- 최종 결론보다 decisive fault line을 먼저 드러내는 능력

[AI 판단] 이런 절차 품질이 좋아지면 실제 판단 품질도 올라갈 수 있다. 하지만 이것은 “모델이 가치 자체를 배웠다”가 아니라 “판단을 망치는 구조적 실수를 덜 한다”에 가깝다.

## 핵심 위험

가장 큰 위험은 sycophancy다. 사용자가 커리어/조직 상황을 이야기할 때는 감정적 프레이밍이 강할 수 있다. “상사가 나를 일부러 막는 것 같다”, “이 회사는 나를 인정하지 않는다”, “지금 바로 떠나야 한다” 같은 문장을 reward source로 삼으면 모델은 더 정교한 동조자가 될 수 있다.

Anthropic sycophancy 연구는 인간 선호와 preference model이 그럴듯한 동조 답변을 정답보다 선호할 수 있음을 보였다. LLM-as-a-judge 연구도 position bias, preference leakage, token-level shortcut, uncertainty 문제를 계속 보고한다. Reward hacking 연구는 reward가 불완전할 때 모델이 평가 시스템을 만족시키는 방향으로 최적화될 수 있음을 보여준다.

[AI 판단] 따라서 LLM judge 단독 reward는 금지에 가깝게 다뤄야 한다. judge는 보조 평가자이고, hidden holdout, human gold slice, adversarial set, calibration log가 필요하다.

## 권장 연구 경로

1. **Brain Decision Eval v0를 만든다.** 과거 커리어/조직/지원 판단 30-50개를 케이스화한다. 각 케이스에는 입력 문서 snapshot, acceptable decision envelope, decisive fault lines, anti-sycophancy traps를 넣는다.
2. **No-training baseline을 먼저 잰다.** frontier model 단독, frontier + repo retrieval + decision protocol, open model + retrieval, frontier output + open model audit/rerank를 비교한다.
3. **SFT/DPO부터 한다.** 좋은 판단 메모와 나쁜 판단 메모 pair를 만들고, open model이 어떤 답이 더 나은지 구분하게 한다.
4. **GRPO/RL은 마지막에 한다.** reward가 충분히 신뢰 가능해진 뒤, final verdict가 아니라 process reward에만 걸어야 한다.
5. **성공 기준을 좁힌다.** “더 현명한 모델”이 아니라 “근거 누락, 과도한 단정, 동조성, 증빙 초과, stale context를 더 잘 잡는 모델”을 목표로 둔다.

## 실험 후보

초기 모델은 `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it`, `Qwen/Qwen3.5-4B` 같은 작은 모델이 맞다. `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, `google/gemma-4-31B-it`는 baseline/evaluator/scale-up 후보로 두는 편이 낫다.

인프라는 TRL + PEFT/QLoRA로 시작하고, GRPO 메모리 병목이 크면 Unsloth를 본다. 멀티 GPU나 장기 RL이 필요해질 때 OpenRLHF/verl로 넘어간다.

## 최종 판단

[AI 판단] 지금 당장 해야 할 일은 RL 학습이 아니다. 먼저 **개인 decision eval**을 만드는 것이다. 이 eval이 만들어지면, SFT/DPO/reranker만으로도 꽤 많은 문제가 해결될 수 있다. 그 다음에도 남는 문제가 “절차 품질을 더 강하게 강화해야 한다”라면 GRPO/process reward를 얹을 수 있다.

[AI 판단] 이 아이디어의 최선 버전은 “나만의 판단력을 가진 작은 모델”이 아니라, **나의 레포와 decision history를 기준으로 frontier model의 판단을 물고 늘어지는 감사자**다. 그 형태라면 연구적으로도, 실용적으로도 해볼 만하다.

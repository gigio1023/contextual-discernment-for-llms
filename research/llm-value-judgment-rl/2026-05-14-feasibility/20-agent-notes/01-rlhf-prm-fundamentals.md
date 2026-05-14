---
date: 2026-05-14
agent: "GPT-5.5 xhigh native subagent"
lane: "A - fundamentals"
type: research-note
---

# Lane A - RLHF/PRM Fundamentals

## 핵심 결론

[AI 판단] 가능성은 있다. 다만 “좋은 가치판단”을 직접 보상하는 방식은 약하고, **좋은 판단 절차를 보상 가능한 하위 행동으로 쪼개는 방식**이 현실적이다.

현재 연구에서 RL 효과가 가장 강하게 확인된 영역은 수학, 코딩, 과학 문제처럼 정답 검증이 가능한 영역이다. 커리어 결정, 조직 내 포지션 판단, 맥락이 두꺼운 주관적 판단은 정답이 없기 때문에 `RLVR`을 그대로 적용하기 어렵다. 대신 `RLHF/RLAIF + rubric reward + process reward + verifier` 조합이 더 맞다.

[AI 판단] Qwen/Gemma류 오픈 모델에 적용한다면 순서는 보통 `SFT/Distillation → DPO/KTO 같은 preference optimization → 제한적 RL`이 안전하다. 처음부터 RL로 “판단력”을 만들기보다, 좋은 판단 사례와 평가 기준을 먼저 만들고, RL은 그 기준을 더 일관되게 따르게 하는 후반 조정 수단으로 보는 편이 맞다.

## 주요 논문/자료

| 자료 | 날짜 | 핵심 | 신뢰도 |
|---|---:|---|---|
| [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155) | 2022-03-04 | InstructGPT. SFT → reward model → PPO식 RLHF 구조를 정식화. | OpenAI 원논문. 고전적 기준점이지만 세부 데이터/운영은 제한 공개. |
| [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073) | 2022-12-15 | 인간 선호 대신 AI critique/AI preference로 RLAIF를 구성. | Anthropic 원논문. 주관적 가치 기준을 AI 피드백으로 확장한 대표 사례. |
| [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) | 2023-05-29 | 별도 reward model/PPO 없이 chosen/rejected 선호쌍으로 직접 policy를 최적화. | 널리 재현된 선호 최적화 기준점. RL은 아니지만 실무적으로 중요. |
| [Training Verifiers to Solve Math Word Problems](https://arxiv.org/abs/2110.14168) | 2021-10-27 | 여러 답안을 생성한 뒤 verifier가 고르는 outcome verifier 방식. | OpenAI 원논문. 수학처럼 검증 가능한 영역에 강함. |
| [Solving math word problems with process- and outcome-based feedback](https://arxiv.org/abs/2211.14275) | 2022-11-25 | outcome feedback은 최종 정답률에 효율적이고, reasoning error를 줄이려면 process feedback이 필요하다고 비교. | DeepMind 논문. process/outcome 비교의 초기 핵심 자료. |
| [Let’s Verify Step by Step](https://arxiv.org/abs/2305.20050) | 2023-05-31 | PRM800K. 중간 추론 단계별 보상이 MATH에서 outcome supervision보다 강하다는 결과. | OpenAI 원논문. step-level human labels가 강점이나 비용이 큼. |
| [Rewarding Progress](https://arxiv.org/abs/2410.08146) | 2024-10-10 | process reward는 “그 step 이후 정답 가능성이 얼마나 올라갔는가”를 봐야 한다는 Process Advantage Verifier 제안. | ICLR 2025. PRM 설계 관점에서 신뢰도 높음. |
| [Qwen2.5-Math Technical Report](https://arxiv.org/abs/2409.12122) | 2024-09-18 | Qwen2.5-Math가 RM/SFT/RL/self-improvement를 결합. | Qwen 팀 기술보고서. 오픈 모델 계열 실험의 주요 출처. |
| [The Lessons of Developing Process Reward Models in Mathematical Reasoning](https://arxiv.org/abs/2501.07301) | 2025-01-13, v2 2025-06-05 | Qwen2.5-Math-PRM. MC 기반 자동 PRM 라벨의 한계, LLM-as-judge/human annotation의 장단점, BoN 평가 편향 지적. | Qwen 원논문. PRM 실패 양상을 잘 보여줌. |
| [DeepSeek-R1](https://arxiv.org/abs/2501.12948) | 2025-01-22, v2 2026-01-04 | rule-based accuracy reward + format reward 중심의 대규모 RL로 reasoning behavior 유도. | arXiv 및 Nature 2025. 강한 근거지만 훈련 세부는 완전 공개 아님. |
| [Does RL Really Incentivize Reasoning Capacity Beyond the Base Model?](https://arxiv.org/abs/2504.13837) | 2025-04-18, v5 2025-11-24 | RLVR은 pass@1을 올리지만 base model의 탐색 범위 자체를 크게 확장하지 못할 수 있다는 주장. | NeurIPS 2025 Oral. RL 효과 해석에 중요한 반례. |
| [Rubrics as Rewards](https://arxiv.org/abs/2507.17746) | 2025-07-23, v2 2025-10-03 | 정답 없는 medical/science judgment에 rubric 기반 보상을 사용. | 2025 preprint. 주관적·다기준 판단으로 확장하려는 직접 관련 자료. |
| [From Verifiable Dot to Reward Chain](https://arxiv.org/abs/2601.18533) | 2026-01-26 | open-ended generation을 content/style reward chain으로 쪼개 Qwen/Llama에서 실험. | ICLR 2026 accept. 최신이며 주제 적합도 높음. |
| [Outcome Rewards Do Not Guarantee Verifiable or Causally Important Reasoning](https://arxiv.org/abs/2604.22074) | 2026-04-23 | RLVR이 정확도는 올려도 reasoning token이 실제 답에 인과적으로 중요하다고 보장하지 않음. | 매우 최신 preprint. 결론은 중요하지만 추가 재현 필요. |

## 기술 구조

실제로 학습되는 것은 “가치” 자체가 아니라 모델의 토큰 분포다. RLHF에서는 reward model이 출력 전체에 점수를 주고, PPO/GRPO류 알고리즘이 높은 점수를 받을 답변의 확률을 올린다. DPO/KTO류는 명시적 reward model 없이 “선호된 답변의 likelihood를 상대적으로 올리는” 방식이다.

Reward signal은 크게 네 가지다.

1. **Outcome reward**: 최종 답이 맞는지, 테스트를 통과하는지, 사람이 더 선호하는지. 수학/코드에 강하지만 sparse하고, 좋은 답이 나와도 reasoning이 엉망일 수 있다.
2. **Process reward**: 중간 reasoning step마다 점수. credit assignment가 좋아지고 오류 위치를 잡을 수 있지만, step label 비용이 크고 reward hacking에 취약하다.
3. **Preference/rubric reward**: “더 좋은 메모”, “더 안전한 조언”, “더 근거 있는 판단” 같은 pairwise/rubric 평가. 주관적 판단에 필요하지만 평가자 편향과 기준 drift가 들어간다.
4. **Verifier/tool reward**: 계산, 코드 테스트, citation consistency, 정책 위반, 문서 근거 일치 같은 자동 검증. 복잡한 판단의 일부만 커버한다.

Process reward가 도움이 되는 곳은 “중간 단계가 독립적으로 평가 가능할 때”다. 예: 수학 풀이의 첫 오류, 코드 수정의 test 결과, career memo에서 근거 문서 인용 여부, fact/judgment 분리 여부. 실패하는 곳은 “좋은 step처럼 보이는 글”과 “실제로 좋은 판단을 만든 사고”가 갈라질 때다.

## 이 아이디어에 주는 함의

[AI 판단] 커리어/조직/맥락 판단을 개선하려면 reward를 결론에만 걸면 안 된다. “이 회사에 지원해야 하는가?”의 최종 선택보다, 다음 절차를 rewardable unit으로 만들어야 한다.

- 관련 문서를 빠뜨리지 않았는가
- 사실, 추정, AI 판단을 분리했는가
- 사용자 제약과 장기 목표를 반영했는가
- 반대 선택지와 failure mode를 공정하게 다뤘는가
- 불확실성과 검증 필요 항목을 명시했는가
- 결론이 행동 가능한 다음 단계로 이어지는가

[AI 판단] 오픈 모델 fine-tuning 설계는 이렇게 잡는 것이 현실적이다.

1. 좋은 decision memo/나쁜 decision memo 쌍을 만든다.
2. SFT로 형식과 기본 절차를 익힌다.
3. DPO/KTO로 선호쌍을 반영한다.
4. 별도 judge/verifier가 rubric과 process checklist를 평가하게 한다.
5. 그 reward가 held-out case에서 안정적일 때만 GRPO/PPO류 RL을 얹는다.

[추정] Qwen/Gemma급 모델에서 가장 먼저 얻을 수 있는 개선은 “더 깊은 가치판단” 자체라기보다 **문서 검색 충실도, 근거 일관성, 대안 비교, 리스크 분해, 불확실성 표기** 같은 절차 품질일 가능성이 높다. 그래도 이 절차 품질이 올라가면 실제 주관적 판단의 품질도 같이 올라갈 수 있다.

## 남은 불확실성

- [AI 판단] RL이 SFT+DPO보다 주관적 판단에서 실질적으로 더 나은지는 아직 강하게 입증되지 않았다.
- Reward model이 사용자의 장기 가치와 단기 선호를 구분할 수 있는지 불확실하다.
- Process reward는 reasoning text를 좋게 만들 수 있지만, 그 reasoning이 실제 내부 계산에 인과적으로 쓰였는지는 별도 검증이 필요하다.
- Qwen 계열 RLVR 결과는 데이터 오염, base model prior, benchmark 특이성 논쟁이 있다. Gemma/Llama/OLMo 등 여러 계열에서 재현해야 한다.
- 커리어 판단의 실제 outcome은 수개월~수년 뒤에 나오며 counterfactual이 없다. 따라서 outcome reward는 매우 noisy하다.
- [AI 판단] 이 문제의 핵심은 RL 알고리즘보다 **보상 설계와 평가 데이터 설계**다. 보상 기준이 얕으면 RL은 얕은 기준을 더 능숙하게 만족시키는 모델을 만든다.


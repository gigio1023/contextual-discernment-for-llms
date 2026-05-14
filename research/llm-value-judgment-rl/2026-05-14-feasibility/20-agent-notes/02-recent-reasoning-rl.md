---
date: 2026-05-14
agent: "GPT-5.5 xhigh native subagent"
lane: "B - recent reasoning RL"
type: research-note
---

# Lane B - 2025-2026 Reasoning RL

## 결론

[AI 판단] **가능성은 있지만, “좋은 가치판단” 자체를 RL로 직접 학습시킨다기보다 “좋은 판단 절차”를 강화하는 방향이어야 한다.** DeepSeek-R1/R1-Zero, DAPO, RLVR 계열의 성과는 대부분 수학·코딩·STEM·테스트 통과처럼 정답 검증이 가능한 과제에서 확인된다. 커리어 결정, 조직 내 포지셔닝, 맥락 많은 주관 판단으로 바로 전이된다는 근거는 약하다.

[AI 판단] 사용자의 아이디어는 “Qwen/Gemma 같은 open model에 GRPO를 걸어 가치판단을 강화한다”보다, **증거 수집, 맥락 grounding, 반례 탐색, tradeoff 명시, 사용자 가치 기준 참조, 불확실성 표시 같은 판단 과정에 dense/process reward를 주는 프로젝트**로 재정의하는 편이 더 맞다.

## 확인된 흐름

DeepSeek-R1-Zero는 SFT 없이 GRPO 기반 RL로 학습했고, 보상은 주로 정답 검증과 포맷 보상이다. 논문은 자기검증, reflection, long CoT가 나타났다고 보고하지만, reward는 수학 정답·LeetCode 테스트 같은 rule-based 검증에 강하게 의존한다. DeepSeek는 neural reward model을 쓰지 않은 이유로 reward hacking 위험을 명시한다. Source: [DeepSeek-R1](https://arxiv.org/abs/2501.12948).

DAPO는 Qwen2.5-32B base로 AIME 2024 50점을 달성한 open RL 재현 계열이다. 핵심은 Clip-Higher, Dynamic Sampling, token-level policy gradient loss, overlong reward shaping이다. 이것도 수학 정답 검증 기반이다. Source: [DAPO](https://arxiv.org/abs/2503.14476).

RLVR의 한계 논쟁은 아직 끝나지 않았다. Yue et al.은 RLVR이 새 reasoning capacity를 만들기보다 base model에 있던 경로의 sampling efficiency를 높인다고 주장한다. 반대로 Wen et al.과 ProRL은 CoT-Pass@K나 prolonged RL 조건에서는 reasoning boundary 확장이 가능하다고 주장한다. 다만 양쪽 모두 주된 증거는 수학·코딩 중심이다. Sources: [Does RL Really Incentivize Reasoning Capacity?](https://arxiv.org/abs/2504.13837), [RLVR Implicitly Incentivizes Correct Reasoning](https://arxiv.org/abs/2506.14245), [ProRL](https://arxiv.org/abs/2505.24864).

Qwen 계열 결과는 특히 조심해야 한다. Spurious Rewards는 Qwen2.5-Math-7B에서 random reward만으로도 MATH-500이 크게 오른다고 보고했고, 후속 contamination 논문은 Qwen2.5 수학 벤치마크 결과가 데이터 오염 영향을 받을 수 있다고 지적한다. Sources: [Spurious Rewards](https://arxiv.org/abs/2506.10947), [Reasoning or Memorization?](https://arxiv.org/abs/2507.10532).

## “Reasoning 중 reward”의 의미

Process reward는 가능성이 크다. Qwen PRM 논문은 step-level verification의 유용성과 평가 편향 문제를 같이 보여준다. LongRLVR은 장문 맥락 과제에서 final-answer reward만으로는 grounding을 학습시키기 어렵고, 검증 가능한 context reward가 필요하다고 주장한다. VPR도 2026-05에 dense turn-level verifiable process reward를 제안했다. Sources: [Qwen PRM lessons](https://arxiv.org/abs/2501.07301), [LongRLVR](https://arxiv.org/abs/2603.02146), [VPR](https://huggingface.co/papers/2605.10325).

Agent RL에서도 같은 결론이 나온다. Agent-RLVR은 SWE-Bench Verified에서 Qwen-2.5-72B-Instruct pass@1을 9.4%에서 22.4%로 올렸지만, unit test와 guidance가 핵심이다. RAGEN은 fine-grained, reasoning-aware reward가 없으면 agent reasoning이 잘 생기지 않고 얕은 전략이나 hallucinated thought가 나타난다고 보고한다. Sources: [Agent-RLVR](https://arxiv.org/abs/2506.11425), [RAGEN](https://arxiv.org/abs/2504.20073).

## Open-ended judgment 쪽 근거

Rubrics as Rewards, DRO, J1, RLPR 같은 연구는 non-verifiable/open-ended 영역으로 확장하려는 시도다. RaR은 rubric feedback으로 HealthBench/GPQA 쪽 성능을 올렸고, DRO는 scientific writing, medicine, legal contracts, finance 같은 과제에 token-level dense reward와 rubric gate를 적용했다. J1은 LLM judge를 RL로 훈련한다. Sources: [Rubrics as Rewards](https://arxiv.org/abs/2507.17746), [DRO](https://arxiv.org/abs/2506.13351), [J1](https://arxiv.org/abs/2505.10320), [RLPR](https://arxiv.org/abs/2506.18254).

하지만 LLM-as-judge 자체가 취약하다. One Token to Fool LLM-as-a-Judge는 피상적 토큰이나 일반 reasoning opener가 false positive reward를 유도할 수 있다고 보고한다. Source: [One Token to Fool LLM-as-a-Judge](https://arxiv.org/abs/2507.08794).

## 최종 시사점

[AI 판단] 이 아이디어의 좋은 실험 형태는 “career decision 정답 맞히기”가 아니다. **복합 판단을 작은 검증 가능 행동으로 쪼개고, 그 행동들에 reward를 주는 것**이다.

[추정] 효과가 날 가능성이 높은 reward는 다음이다: source freshness 확인, career-records 근거 초과 금지, 상충 문서 탐지, 사용자 가치 기준 인용, option별 downside 작성, hidden assumption 표시, 불확실하면 질문하기, 최종 결론과 근거의 일치성.

[AI 판단] 최종 판단 자체는 RL reward로 닫으면 안 된다. 커리어·조직·가치판단은 “정답”이 아니라 preference와 risk tolerance의 함수라서, 마지막 선택은 human preference/pairwise review로 두고 모델은 **판단 문서의 질과 절차적 신뢰성**을 높이는 쪽이 현실적이다.


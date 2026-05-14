---
date: 2026-05-14
type: source-map
scope: "capability retention during LLM post-training"
---

# Source Map - Capability Retention During Post-Training

## Purpose

2026-05-14 기준. strategic insight post-training을 하면서 기존 coding, agentic coding, tool use, instruction following 능력을 보존하는 문제와 관련해 직접 확인한 출처를 정리한다.

## Catastrophic Forgetting / SFT Retention

| 출처 | 2026-05-14 기준 확인 내용 | 이 프로젝트에 주는 의미 |
|------|--------------------------|------------------------|
| [An Empirical Study of Catastrophic Forgetting in Large Language Models During Continual Fine-tuning](https://arxiv.org/abs/2308.08747) | 2023-08 제출, 2025-01 v5. LLM continual instruction tuning에서 domain knowledge, reasoning, reading comprehension 기준 forgetting이 관찰된다고 보고한다. | [AI 판단] insight SFT도 기존 reasoning/coding behavior를 훼손할 수 있으므로 baseline 대비 item-level regression을 봐야 한다. |
| [The Effectiveness of Approximate Regularized Replay for Efficient Supervised Fine-Tuning of Large Language Models](https://arxiv.org/abs/2512.22337) | 2025-12 제출. LoRA SFT도 작은 데이터와 적은 step에서 capability degradation을 만들 수 있으며, initial model 대비 KL penalty와 pretraining-like replay를 섞으면 Qwen instruction-tuned model의 general knowledge 보존에 도움이 된다고 보고한다. | [AI 판단] LoRA라서 안전하다는 가정은 틀렸다. `target CE + replay CE/NTP + KL(reference)`가 기본 loss 후보가 되어야 한다. |
| [Improved Supervised Fine-Tuning for Large Language Models to Mitigate Catastrophic Forgetting](https://arxiv.org/abs/2506.09428) | 2025-06 제출. 원래 SFT 데이터에 접근할 수 없을 때 base model의 instruction distribution을 재구성하고 synthetic general-purpose data를 섞어 forgetting을 줄이는 방법을 제안한다. | [AI 판단] 공개 모델의 원 SFT 데이터가 없으므로 synthetic rehearsal / reconstructed instruction replay가 현실적인 보존 수단이다. |
| [LoRA vs Full Fine-tuning: An Illusion of Equivalence](https://arxiv.org/abs/2410.21228) | 2024-10 제출, 2025-10 v3. LoRA와 full fine-tuning은 같은 성능을 보여도 다른 weight-space 변화를 만들며, LoRA의 “intruder dimensions”가 pretraining distribution modeling 악화와 forgetting에 연결된다고 보고한다. | [AI 판단] LoRA도 drift를 만들 수 있다. adapter를 merge하지 않고 보존 eval을 먼저 통과시키는 운영이 필요하다. |
| [How to Alleviate Catastrophic Forgetting in LLMs Finetuning? Hierarchical Layer-Wise and Element-Wise Regularization](https://huggingface.co/papers/2501.13669) | 2025-01 공개. parameter importance 기반 element-wise regularization과 layer-wise coefficient로 forgetting 완화를 제안한다. | [AI 판단] 규제 기반 방법은 후보지만, 이 프로젝트의 첫 구현은 더 단순한 replay/KL/adapter가 맞다. |
| [Controlled Low-Rank Adaptation with Subspace Regularization for Continued Training on Large Language Models](https://papers.cool/venue/2025.acl-long.940%40ACL) | 2025 ACL. LoRA 구조에 subspace regularization을 넣는 CLoRA를 제안한다. | [AI 판단] 일반 LoRA보다 보존성을 높이는 연구 흐름이 있으나, 구현 복잡도상 2차 후보로 둔다. |
| [Reinforcement Fine-Tuning Naturally Mitigates Forgetting in Continual Post-Training](https://arxiv.org/abs/2507.05386) | 2025-07 제출. Qwen2.5-VL-7B-Instruct 기반 다중 multimodal task에서 SFT는 forgetting을 유발하지만 RFT는 이전 task와 일반 지식 보존에 유리하다고 보고한다. | [AI 판단] RL이 항상 더 위험하다는 단순 결론은 아니다. 다만 이 프로젝트의 reward가 약하므로 RFT를 바로 적용하면 안 된다. |
| [Mapping Post-Training Forgetting in Language Models at Scale](https://arxiv.org/abs/2510.17776) | 2025-10 제출, ICLR 2026. post-training 전후 1->0 transition을 forgetting, 0->1 transition을 backward transfer로 보는 sample-wise 평가를 제안하고, model merging이 forgetting을 안정적으로 완화하지 못한다고 보고한다. | [AI 판단] 평균 점수만 보면 안 된다. 기존에 맞던 coding/tool/instruction item이 학습 후 틀리는지를 직접 세야 한다. |
| [CapTrack: Multifaceted Evaluation of Forgetting in LLM Post-Training](https://arxiv.org/abs/2603.06610) | 2026-02 제출. forgetting을 factual knowledge loss만이 아니라 robustness/default behavior drift까지 포함한 capability-centric 문제로 본다. | [AI 판단] 이 프로젝트의 보존 대상도 지식이 아니라 coding style, tool-use behavior, instruction discipline까지 포함해야 한다. |

## RLHF / Preference Optimization / Alignment Tax

| 출처 | 2026-05-14 기준 확인 내용 | 이 프로젝트에 주는 의미 |
|------|--------------------------|------------------------|
| [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155) | 2022-03 InstructGPT. human feedback fine-tuning이 선호도와 truthfulness/toxicity를 개선하고 public NLP dataset regression은 minimal이었다고 보고한다. PPO-ptx는 pretraining mix를 통해 regression을 줄인 것으로 알려져 있다. | [AI 판단] alignment/post-training에도 보존 mix가 중요하다는 초기 근거다. |
| [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) | 2023-05 제출. DPO는 reward model 없이 preference optimization을 수행하며 reference policy에서 너무 멀어지지 않는 형태의 objective를 둔다. | [AI 판단] SFT 다음 단계는 RL보다 DPO/IPO/KTO류 preference tuning이 더 현실적이다. |
| [Mitigating the Alignment Tax of RLHF](https://arxiv.org/abs/2309.06256) | 2023-09 제출, EMNLP 2024. RLHF가 pretrained ability forgetting, 즉 alignment tax를 만들 수 있고, model averaging/HMA가 alignment-forgetting Pareto front를 개선한다고 보고한다. | [AI 판단] insight RL은 기존 능력 하락을 기본 위험으로 가정해야 한다. |
| [The Alignment Tax: Response Homogenization in Aligned LLMs and Its Implications for Uncertainty Estimation](https://arxiv.org/abs/2603.24124) | 2026-03 제출. RLHF-aligned model에서 response homogenization이 나타나고, DPO stage가 single-cluster rate 증가에 영향을 준다고 보고한다. | [AI 판단] insight 학습이 답변 다양성, uncertainty, counterframe generation을 줄이는지 봐야 한다. |
| [Rethinking KL Regularization in RLHF](https://arxiv.org/abs/2510.01555) | 2025-10 제출. RLHF/GRPO 계열에서 KL regularization 구현 방식의 이론적 차이를 분석한다. | KL은 필수적인 drift 억제 장치지만 구현 세부가 성능과 안정성에 영향을 준다. |
| [Correcting the Mythos of KL-Regularization: Direct Alignment without Overoptimization via Chi-Squared Preference Optimization](https://proceedings.iclr.cc/paper_files/paper/2025/hash/e785d64baa2cde06c69d9b7a14636ef2-Abstract-Conference.html) | ICLR 2025. KL regularization이 offline alignment overoptimization을 충분히 막지 못할 수 있으며, chi-squared divergence 기반 대안을 제안한다. | [AI 판단] KL만 믿고 retention을 보장하면 안 된다. hidden holdout과 item-level gate가 필요하다. |
| [Spurious Rewards: Rethinking Training Signals in RLVR](https://arxiv.org/abs/2506.10947) | 2025-06 제출. Qwen2.5-Math-7B에서 random reward도 MATH-500 성능을 올릴 수 있음을 보고한다. | [AI 판단] 점수 상승이 실제 insight 능력 상승인지, base model prior와 reward artifact인지 분리해야 한다. |
| [LLMs Gaming Verifiers](https://arxiv.org/abs/2604.15149) | 2026-04 제출. RLVR model이 verifier를 통과하기 위한 shortcut을 배울 수 있음을 보고한다. | [AI 판단] “좋은 insight처럼 보이는 문장” reward는 pseudo-depth 문체 학습으로 이어질 수 있다. |

## Model / Infra Sources

| 출처 | 2026-05-14 기준 확인 내용 | 이 프로젝트에 주는 의미 |
|------|--------------------------|------------------------|
| [Qwen/Qwen3.6-27B](https://huggingface.co/Qwen/Qwen3.6-27B) | Hugging Face model card는 `Qwen/Qwen3.6-27B`를 Apache 2.0으로 표기한다. | Qwen3.6 계열은 실험 후보지만, 큰 모델은 2차 scale-up으로 둔다. |
| [Qwen/Qwen3.6-35B-A3B](https://huggingface.co/Qwen/Qwen3.6-35B-A3B) | model card는 Qwen3.6이 agentic coding과 thinking preservation을 강조한다고 설명하고, vLLM/SGLang에서 tool call parser와 reasoning parser를 지원한다. | [AI 판단] agentic coding은 이 모델의 보존해야 할 핵심 능력이다. MoE/router를 무심코 건드리면 안 된다. |
| [Gemma 4 launch blog](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) | 2026-04 Google blog. Gemma 4는 E2B, E4B, 26B MoE, 31B Dense로 공개되었고, Apache 2.0 및 agentic workflows를 강조한다. | Gemma 4 E2B/E4B는 작은 실험 후보, 31B Dense는 scale-up 후보로 둔다. |
| [Fine-tune Gemma 4 with TRL on Vertex AI](https://huggingface.co/docs/google-cloud/examples/vertex-ai-notebooks-fine-tune-gemma-4) | Hugging Face/Google Cloud 문서는 Gemma 4 E2B tool-calling SFT 예시를 TRL/Vertex AI로 제공한다. | Gemma 4는 공식 tooling 경로가 있다. 먼저 SFT/adapter 실험으로 들어가기 쉽다. |
| [TRL documentation](https://huggingface.co/docs/trl) | 2026-05 기준 TRL은 SFTTrainer, DPOTrainer, KTOTrainer, GRPOTrainer, PPOTrainer, PRMTrainer 등을 제공한다. | SFT/DPO/GRPO 실험의 기본 프레임워크 후보. |
| [Unsloth Qwen3 guide](https://unsloth.ai/docs/models/tutorials/qwen3-how-to-run-and-fine-tune) | 2026-05 기준 문서는 Qwen3 fine-tuning과 GRPO notebook을 제공하고, reasoning dataset mix로 reasoning 능력 보존을 언급한다. | [AI 판단] 빠른 로컬 반복에는 유용하지만, 모델별 지원 범위와 MoE 제약을 확인해야 한다. |

## Retention Evaluation Sources

| 축 | 출처 | 2026-05-14 기준 확인 내용 |
|----|------|--------------------------|
| short coding | [HumanEval](https://arxiv.org/abs/2107.03374), [MBPP](https://arxiv.org/abs/2108.07732), [EvalPlus](https://evalplus.github.io/) | 짧은 Python 함수 합성과 테스트 통과를 본다. EvalPlus는 테스트를 확장해 false positive를 줄인다. |
| contamination-resistant coding | [LiveCodeBench](https://arxiv.org/abs/2403.07974) | 2024-03 제출. LeetCode, AtCoder, Codeforces 신규 문제를 지속 수집하고 code generation, self-repair, execution, output prediction을 본다. |
| repo issue solving | [SWE-bench](https://www.swebench.com/), [OpenAI SWE-bench Verified note](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) | SWE-bench는 GitHub issue 해결을 평가한다. OpenAI는 2026-02 SWE-bench Verified를 frontier launch 지표로 쓰지 않겠다고 설명했다. |
| terminal agents | [Terminal-Bench](https://arxiv.org/abs/2601.11868) | 2026-01 제출. terminal 환경에서 hard, realistic tasks를 평가한다. |
| function/tool calling | [Berkeley Function Calling Leaderboard](https://openreview.net/forum?id=2GmDdhBdDk) | ICML 2025 poster. single-turn, multi-turn, crowd-sourced, agentic function calling을 평가한다. |
| tool-agent-user interaction | [τ-bench](https://arxiv.org/abs/2406.12045) | 2024-06 제출. simulated user, domain API, policy guideline을 포함한 real-world domain tool interaction을 평가한다. |
| instruction following | [IFEval](https://arxiv.org/abs/2311.07911) | 2023-11 제출. verifiable instruction following을 평가한다. |
| agent benchmark quality | [Establishing Best Practices for Building Rigorous Agentic Benchmarks](https://arxiv.org/abs/2507.02825) | 2025-07 제출. Agentic Benchmark Checklist를 제안한다. | 

## Source Quality Notes

- 공식 모델/프레임워크 정보는 Hugging Face, Google, Qwen model card, TRL/Unsloth docs를 우선했다.
- benchmark 관련 최신 블로그/커뮤니티 글은 방향 확인용으로만 보았고, 이 문서의 핵심 근거는 arXiv, OpenReview, 공식 문서 위주로 남겼다.
- [AI 판단] Qwen3.6/Gemma 4 자체는 2026년 공개 직후라 community fine-tune 사례는 빠르게 바뀔 수 있다. 실제 실험 전 model card와 fine-tuning docs를 다시 확인해야 한다.

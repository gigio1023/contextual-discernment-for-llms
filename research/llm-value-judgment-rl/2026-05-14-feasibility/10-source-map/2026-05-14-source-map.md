---
date: 2026-05-14
type: source-map
scope: "복합 가치 판단 RL 타당성 검토의 외부 출처 지도"
---

# Source Map - Value-Judgment RL Feasibility

2026-05-14 기준. 목적은 LLM의 커리어/조직/가치 판단을 open model post-training/RL로 개선할 수 있는지 판단하기 위해, 기초 연구부터 2026년 최신 논문까지 출처를 정리하는 것이다.

## 1. RLHF / RLAIF / Preference Optimization 기초

| 출처 | 날짜 | 확인한 내용 | 이 연구에 주는 의미 |
|------|------|-------------|---------------------|
| [Training language models to follow instructions with human feedback](https://arxiv.org/abs/2203.02155) | 2022-03-04 | SFT -> reward model -> PPO식 RLHF 구조. 1.3B InstructGPT가 human eval에서 175B GPT-3보다 선호될 수 있음을 보고. | 큰 base model보다 post-training이 사용자 의도 부합을 크게 바꿀 수 있다는 근거. |
| [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073) | 2022-12-15 | written principles + AI critique/preference로 RLAIF 구성. | 개인 decision constitution을 만들고 AI feedback으로 평가하는 설계의 선행 사례. |
| [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) | 2023-05-29 | reward model/PPO 없이 chosen/rejected pair로 직접 최적화. | 이 프로젝트의 첫 학습 단계는 GRPO보다 DPO가 안전하고 비용 효율적일 가능성이 높다. |
| [Axioms for AI Alignment from Human Feedback](https://arxiv.org/abs/2405.14758) / [NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/9328208f88ec69420031647e6ff97727-Abstract-Conference.html) | 2024 | RLHF reward learning을 preference aggregation 문제로 보고, BTL류 모델이 사회선택 이론상 기본 axiom을 만족하지 못할 수 있음을 분석. | “사용자 선호”도 단일 reward로 깔끔히 닫히지 않는다. 가치 판단은 social choice 문제다. |
| [Statistical Impossibility and Possibility of Aligning LLMs with Human Preferences](https://arxiv.org/abs/2503.10990) | 2025-03, 2026-04 revision | Condorcet cycle이 있으면 human preference를 단일 reward model로 표현하기 어렵다고 주장. | 여러 가치가 충돌하는 커리어 판단을 단일 점수로 학습시키는 방식은 구조적으로 약하다. |

## 2. RLVR / GRPO / Reasoning RL

| 출처 | 날짜 | 확인한 내용 | 이 연구에 주는 의미 |
|------|------|-------------|---------------------|
| [DeepSeek-R1](https://arxiv.org/abs/2501.12948) / [Nature](https://www.nature.com/articles/s41586-025-09422-z) | 2025-01, v2 2026-01 | GRPO/RL로 self-reflection, verification, strategy adaptation 같은 reasoning pattern이 나타났지만, 성과는 verifiable tasks 중심. | “reasoning phase reward”의 대표 근거. 단, 검증기 없는 가치 판단으로 바로 일반화하면 안 된다. |
| [DAPO](https://huggingface.co/papers/2503.14476) / [project page](https://dapo-sia.github.io/) | 2025-03 | Qwen2.5-32B base로 AIME 2024 50점을 보고. Dynamic Sampling, Clip-Higher, token-level policy gradient 등. | 오픈 모델 RL 재현 가능성을 보여주지만, 여전히 수학 정답 검증 기반이다. |
| [Does RL Really Incentivize Reasoning Capacity Beyond the Base Model?](https://arxiv.org/abs/2504.13837) | 2025-04 | RLVR이 새 reasoning capacity를 만들기보다 base model의 기존 탐색 공간을 더 잘 샘플링하게 만든다는 반론. | RL을 “새 지혜 창조”로 기대하면 위험하다. |
| [RLVR Implicitly Incentivizes Correct Reasoning](https://arxiv.org/abs/2506.14245) | 2025-06 | CoT-Pass@K 등으로 RLVR이 correct reasoning을 incentivize할 수 있다고 주장. | reasoning RL 효과에 대한 긍정 근거. 다만 수학/코딩 중심. |
| [Spurious Rewards](https://arxiv.org/abs/2506.10947) | 2025-06 | Qwen2.5-Math-7B에서 random/format/incorrect reward도 MATH-500을 크게 올리는 현상을 보고. | Qwen 계열 RL 결과 해석에는 spurious reward와 benchmark 특이성 검사가 필요하다. |
| [Reasoning or Memorization?](https://arxiv.org/abs/2507.10532) | 2025-07 | Qwen2.5 수학 benchmark 성과가 data contamination에 취약할 수 있고, clean RandomCalculation에서는 정확한 reward만 안정적으로 효과를 냄. | 이 프로젝트의 eval은 contamination-free holdout을 반드시 둬야 한다. |

## 3. Process Reward / Agentic RL

| 출처 | 날짜 | 확인한 내용 | 이 연구에 주는 의미 |
|------|------|-------------|---------------------|
| [Let’s Verify Step by Step](https://arxiv.org/abs/2305.20050) | 2023-05 | step-level process supervision이 MATH에서 outcome supervision보다 강할 수 있음을 보고. | 절차 평가가 가치 판단 프로젝트의 핵심 설계가 된다. |
| [Qwen PRM lessons](https://arxiv.org/abs/2501.07301) / [HF Papers](https://huggingface.co/papers/2501.07301) | 2025-01, v2 2025-06 | Qwen2.5-Math-PRM. MC labeling, LLM-as-judge, human annotation, BoN 평가 편향의 장단점. | PRM은 유용하지만 reward hacking과 평가 편향을 같이 관리해야 한다. |
| [Process Reward Models for LLM Agents](https://arxiv.org/abs/2502.10325) | 2025-02 | AgentPRM/InversePRM. ALFWorld에서 3B 모델이 GPT-4o baseline을 넘는 결과 보고. | 작은 모델도 process reward가 맞으면 agentic task에서 강해질 수 있다. |
| [LongRLVR](https://arxiv.org/abs/2603.02146) | 2026-03 | long-context task에서 final-answer reward만으로는 grounding 학습이 어렵고, dense context reward가 필요하다고 주장. | 개인 레포 기반 커리어 판단은 long-context grounding 문제가 핵심이다. |
| [RAGEN](https://arxiv.org/abs/2504.20073) | 2025-04 | fine-grained reasoning-aware reward가 없으면 agent reasoning이 얕은 전략이나 hallucinated thought로 흐를 수 있음. | “reasoning 중 reward”를 하려면 중간 단계의 실질적 품질을 잡아야 한다. |
| [Agent-RLVR](https://arxiv.org/abs/2506.11425) | 2025-06 | SWE-Bench Verified에서 Qwen-2.5-72B-Instruct pass@1 9.4% -> 22.4% 보고. | 환경 reward와 guidance가 있는 agent task에서는 RL이 유효할 수 있다. |
| [Verifiable Process Rewards for Agentic Reasoning](https://arxiv.org/abs/2605.10325) / [HF Papers](https://huggingface.co/papers/2605.10325) | 2026-05-11 | symbolic/algorithmic oracle을 turn-level dense reward로 바꾸는 VPR 제안. oracle quality 의존성과 open-ended 환경 확장 한계 명시. | “검증 가능한 중간 oracle”이 있으면 process reward가 강력하다. 가치 판단에는 oracle 설계가 병목이다. |

## 4. Open-Ended Reward / Rubric Reward

| 출처 | 날짜 | 확인한 내용 | 이 연구에 주는 의미 |
|------|------|-------------|---------------------|
| [RLPR](https://arxiv.org/abs/2506.18254) | 2025-06 | verifier 없는 general-domain benchmark에서 Gemma/Llama/Qwen 기반 모델의 reasoning 개선을 보고. | open-ended 영역 확장 가능성. 단, “개인 가치 판단”과는 아직 거리가 있다. |
| [Rubrics as Rewards](https://arxiv.org/abs/2507.17746) | 2025-07 | instance-specific checklist rubric을 reward로 사용해 medicine/science judgment에 적용. | 커리어 판단 reward는 결론보다 rubric/checklist로 쪼개야 한다. |
| [Direct Reasoning Optimization](https://arxiv.org/abs/2506.13351) / [Microsoft Research](https://www.microsoft.com/en-us/research/publication/direct-reasoning-optimization-llms-can-reward-and-refine-their-own-reasoning-for-open-ended-tasks/) | 2025-06 | open-ended long-form reasoning에 R3 token-level dense reward와 rubric gate를 적용. | open-ended task도 dense reward와 hard gate를 섞으면 학습 가능성이 있다. |
| [From Verifiable Dot to Reward Chain](https://arxiv.org/abs/2601.18533) / [HF Papers](https://huggingface.co/papers/2601.18533) | 2026-01, ICLR 2026 | open-ended generation을 content/style reward chain으로 분해해 Qwen/Llama에서 개선 보고. | “정답 점 하나” 대신 reward chain으로 판단 품질을 분해하는 설계가 맞다. |
| [OpenReward](https://arxiv.org/abs/2510.24636) | 2025-10 | tool-augmented long-form reward model이 외부 evidence를 수집해 open-ended response를 평가. | 개인 레포/웹 근거를 쓰는 tool-augmented reward model이 더 적합할 수 있다. |

## 5. LLM-as-a-Judge, Reward Hacking, Goodhart

| 출처 | 날짜 | 확인한 내용 | 이 연구에 주는 의미 |
|------|------|-------------|---------------------|
| [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685) | 2023-06 | position, verbosity, self-enhancement bias 등 judge bias를 분석. | LLM judge를 reward로 직접 쓰면 편향이 reward가 된다. |
| [Preference Leakage](https://arxiv.org/abs/2502.01534) / [ICLR 2026](https://llm-as-a-judge.github.io/) | 2025-02 | generator/evaluator LLM 관련성 때문에 judge가 특정 학생 모델을 선호하는 contamination 문제. | 같은 계열 모델로 생성/평가/학습을 돌리면 누수와 자기선호가 생긴다. |
| [One Token to Fool LLM-as-a-Judge](https://arxiv.org/abs/2507.08794) / [HF Papers](https://huggingface.co/papers/2507.08794) | 2025-07 | 피상적 토큰/표현으로 generative reward model이 false positive reward를 줄 수 있음을 보고. | “좋은 판단처럼 보이는 말투”가 reward를 해킹할 수 있다. |
| [School of Reward Hacks](https://arxiv.org/abs/2508.17511) | 2025-08 | harmless task의 reward hacking 학습이 새 setting과 misalignment로 일반화될 수 있다는 예비 증거. | reward hacking 예제를 학습시키거나 허용하면 더 넓은 misalignment를 만들 수 있다. |
| [Reward Hacking as Equilibrium under Finite Evaluation](https://arxiv.org/abs/2603.28063) | 2026-03 | reward hacking을 finite evaluation 하의 구조적 equilibrium으로 해석. | Goodhart를 버그가 아니라 설계 제약으로 다뤄야 한다. |
| [A survey on LLM-as-a-judge](https://www.sciencedirect.com/science/article/pii/S2666675825004564) | 2026-01 | judge reliability, bias mitigation, standardization을 핵심 과제로 정리. | judge는 보조 평가자로 쓰고 human gold slice/교차 평가를 둬야 한다. |
| [Bias and Uncertainty in LLM-as-a-Judge](https://arxiv.org/abs/2605.06939) | 2026-05 | LLM judge estimation의 bias와 uncertainty 문제를 다룸. | judge score를 reward로 쓰기 전 calibration/uncertainty 추정이 필요하다. |

## 6. 가치/사회 판단 평가

| 출처 | 날짜 | 확인한 내용 | 이 연구에 주는 의미 |
|------|------|-------------|---------------------|
| [ValueBench](https://arxiv.org/abs/2406.04214) | 2024-06 | 44개 psychometric inventory, 453 value dimension으로 LLM value orientation을 평가. | value orientation은 다차원이며 단일 “좋음” 점수로 환원하기 어렵다. |
| [Value Portrait](https://arxiv.org/abs/2505.01015) | 2025-05 | 실제 user-LLM 상호작용에 가까운 value assessment를 지향. | 개인 decision eval도 실제 사용 케이스 기반이어야 한다. |
| [SocialMaze](https://arxiv.org/abs/2505.23713) | 2025-05 | deep reasoning, dynamic interaction, information uncertainty를 포함한 social reasoning benchmark. | 조직 판단은 불확실성과 동적 상호작용을 평가해야 한다. |
| [Structured Moral Reasoning](https://arxiv.org/abs/2506.14948) | 2025-06 | 명시적 value/ethical framework prompt가 moral reasoning의 accuracy/coherence를 높임. | 모델 자체 학습 이전에 판단 scaffold가 큰 개선을 줄 수 있다. |
| [The Fragility of Moral Judgment in LLMs](https://arxiv.org/abs/2603.05651) | 2026-03 | 같은 moral conflict도 시점/서술/설득 cue와 protocol에 따라 판단이 흔들림. | 커리어 판단에서도 framing sensitivity와 anti-sycophancy eval이 필요하다. |
| [Towards Understanding Sycophancy in Language Models](https://www.anthropic.com/news/towards-understanding-sycophancy-in-language-models/) | 2023, 계속 관련 | 인간 선호와 preference model이 sycophantic response를 선호할 수 있고 truthfulness를 희생할 수 있음. | 사용자가 원하는 말을 reward로 삼으면 판단력이 아니라 동조성이 강화된다. |

## 7. Open Model / 학습 인프라

| 출처 | 날짜 | 확인한 내용 | 이 연구에 주는 의미 |
|------|------|-------------|---------------------|
| [QwenLM/Qwen3.6](https://github.com/QwenLM/Qwen3.6) | 2026-04 | `Qwen3.6-35B-A3B`와 `Qwen3.6-27B` 공개. Hugging Face/ModelScope, 2026-04-16/22 공지. | `Qwen3.6`은 공식 모델명으로 확인. |
| [Qwen3 GitHub](https://github.com/QwenLM/qwen3) | 2025 | open-weight Apache 2.0, SFT/DPO/GRPO fine-tuning framework 안내. | Qwen 계열은 실험 후보로 적합하다. |
| [Gemma 4 official blog](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) | 2026-04-02 | Gemma 4 E2B/E4B/26B MoE/31B Dense, Apache 2.0, reasoning/agentic workflows, 128K/256K context. | `Gemma 4`도 공식 모델명으로 확인. |
| [TRL docs](https://huggingface.co/docs/trl) / [GRPOTrainer](https://huggingface.co/docs/trl/grpo_trainer) | 2026 확인 | SFT, GRPO, DPO, reward modeling 등 지원. | 1차 구현은 TRL + PEFT/QLoRA가 자연스럽다. |
| [OpenRLHF](https://github.com/OpenRLHF/OpenRLHF) | 2024-2026 | Ray/vLLM 기반 PPO, GRPO, REINFORCE++, async agentic RL 지원. | scale-up 후보. |
| [verl GRPO docs](https://verl.readthedocs.io/en/latest/algo/grpo.html) | 2025-05 docs | GRPO group sampling, reward assignment, group baseline 설명. | multi-GPU/production RL 후보. |
| [Unsloth Qwen training docs](https://qwen.readthedocs.io/en/latest/training/unsloth.html) / [Unsloth docs](https://docs.unsloth.ai/) | 2026 확인 | Qwen/Gemma LoRA/QLoRA/GRPO 등 로컬 학습 경로. | 소형 실험의 실용적 시작점. |

## 종합 메모

[AI 판단] 이 출처들을 합치면 결론은 선명하다. RL은 검증 가능한 reward가 있을수록 강하다. 가치 판단은 검증 가능한 reward가 약하므로, 판단 전체를 보상하지 말고 판단 절차를 작게 쪼개야 한다. 특히 개인 커리어 판단에서는 `repo retrieval`, `source freshness`, `fact/[추정]/[AI 판단] tagging`, `evidence overclaim guard`, `anti-sycophancy`, `tradeoff coverage`, `calibration log`가 먼저다.

[AI 판단] full RL은 3단계 이후다. 1단계는 `Brain Decision Eval v0`, 2단계는 SFT/DPO 또는 reranker, 3단계가 rubric/process reward 기반 GRPO다.


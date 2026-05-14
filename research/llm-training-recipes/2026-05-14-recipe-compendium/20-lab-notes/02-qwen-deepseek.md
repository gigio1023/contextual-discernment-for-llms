---
date: 2026-05-14
type: lab-note
purpose: "Qwen과 DeepSeek 계열의 학습 레시피를 정리하고, insight training에서 기존 coding/agent 능력을 보존하는 단서를 추출한다."
scope: "Qwen/Qwen2/Qwen2.5/Qwen3/Qwen3.6/Qwen-Coder/Qwen-Math, DeepSeek LLM/Coder/Math/V2/V3/R1/V3.2"
---

# 02 - Qwen / DeepSeek

## 결론

[AI 판단] Qwen은 범용 모델 안에 coding, math, agent 데이터를 계속 섞어 넣고, thinking/non-thinking을 나중에 융합하는 쪽이다. DeepSeek은 MLA/MoE로 효율을 확보한 뒤 GRPO와 검증 가능한 보상으로 reasoning/code/agent를 밀어 올리는 쪽이다.

[AI 판단] 통찰 훈련을 추가하면서 coding/agent 능력을 보존하려면 순수 insight SFT/RL로 덮어씌우면 안 된다. code/math/tool trajectory replay와 실행 기반 평가를 같은 훈련 루프에 남겨야 한다.

## Qwen 계열

| 계열 | 공개 recipe 요약 |
|---|---|
| Qwen / Qwen1.5 | [Qwen Technical Report](https://arxiv.org/abs/2309.16609), [[../00-assets/pdfs/qwen-2309.16609.pdf|PDF]]. 최대 3T tokens, web/docs/encyclopedia/books/code, `tiktoken` 기반 BPE 약 152K vocab, RoPE/RMSNorm/SwiGLU/QKV bias, SFT+RLHF/PPO. [Qwen1.5 blog](https://qwenlm.github.io/blog/qwen1.5/)는 0.5B-110B, 32K context, DPO/PPO preference alignment, RAG/agent/T-Eval 평가를 공개. |
| Qwen1.5-MoE | [Qwen1.5-MoE blog](https://qwenlm.github.io/blog/qwen-moe/). Qwen1.5-MoE-A2.7B는 14.3B total / 2.7B active, Qwen-1.8B upcycling, 64 experts, 4 shared + 60 routed, routed 4 active. Qwen1.5-7B 대비 training cost 75% 감소, inference 1.74x 보고. |
| Qwen2 | [Qwen2 Technical Report](https://arxiv.org/abs/2407.10671), [[../00-assets/pdfs/qwen2-2407.10671.pdf|PDF]]. 7T tokens, 30개 언어권, Qwen tokenizer 151,643 regular tokens + 3 control tokens. Dense는 GQA/Dual Chunk Attention/SwiGLU/RoPE/RMSNorm, MoE는 shared/routed experts. Post-training은 500K+ instruction, SFT 32K, offline/online DPO. |
| Qwen2.5 | [Qwen2.5 Technical Report](https://arxiv.org/abs/2412.15115), [[../00-assets/pdfs/qwen2.5-2412.15115.pdf|PDF]], [blog](https://qwenlm.github.io/blog/qwen2.5/). 18T tokens, tokenizer control tokens 3->22, dense 0.5B-72B, 7B 이상 128K context/8K output. Post-training은 1M+ SFT, 약 150K DPO pairs, online RL/GRPO. Qwen2.5-Coder와 Qwen2.5-Math 데이터를 범용 모델에도 섞어 coding/math 강화. |
| Qwen3 | [Qwen3 Technical Report](https://arxiv.org/abs/2505.09388), [[../00-assets/pdfs/qwen3-2505.09388.pdf|PDF]], [blog](https://qwenlm.github.io/blog/qwen3/). 36T tokens, 119 languages/dialects, PDF extraction에 Qwen2.5-VL, synthetic math/code에 Qwen2.5-Math/Coder 사용. Dense 0.6B-32B, MoE 30B-A3B/235B-A22B, QK-Norm. Post-training 4단계: long-CoT cold start -> reasoning RL/GRPO -> thinking mode fusion -> general RL. |
| Qwen3.6 | [Qwen3.6-35B-A3B model card](https://huggingface.co/Qwen/Qwen3.6-35B-A3B), [Qwen3.6-27B blog](https://qwen.ai/blog?id=qwen3.6-27b). 2026-05 기준 별도 technical report PDF는 확인하지 못했다. Model card는 Agentic Coding과 Thinking Preservation을 핵심 개선으로 제시하고, native 262,144 context 및 최대 1,010,000 확장을 설명한다. |

## Qwen-Coder / Qwen-Math

| 계열 | 공개 recipe 요약 |
|---|---|
| CodeQwen1.5 | [CodeQwen1.5 blog](https://qwenlm.github.io/blog/codeqwen1.5/). Qwen1.5 기반 약 3T code-related tokens, 92 programming languages, 64K context. Repo-level long-sequence code pretraining, HumanEval/MBPP/LiveCodeBench/MultiPL-E/SWE-Bench/CodeEditorBench/Spider/BIRD 평가. |
| Qwen2.5-Coder | [Qwen2.5-Coder Technical Report](https://arxiv.org/abs/2409.12186), [[../00-assets/pdfs/qwen2.5-coder-2409.12186.pdf|PDF]]. 0.5B-32B, 5.5T tokens. 최종 mixture는 code 70% / text 20% / math 10%. Special tokens는 FIM + repo/file markers. File-level 5.2T, repo-level 300B, context 8K->32K, RoPE base 10K->1M, YaRN 128K. SFT+DPO. |
| Qwen2.5-Math | [Qwen2.5-Math Technical Report](https://arxiv.org/abs/2409.12122), [[../00-assets/pdfs/qwen2.5-math-2409.12122.pdf|PDF]]. Qwen Math Corpus v1 약 700B -> v2 1T+ math tokens. Qwen2.5에서 continuous pretraining. CoT SFT는 2M English + 500K Chinese, TIR 190K + 75K Chinese translation. RM은 361K English + 257K Chinese math problems, GRPO + rule verifier + reward model. |
| Qwen3-Coder-Next | [Qwen3-Coder-Next Technical Report](https://arxiv.org/abs/2603.00729), [[../00-assets/pdfs/qwen3-coder-next-2603.00729.pdf|PDF]], [GitHub](https://github.com/QwenLM/Qwen3-Coder). 80B total / 3B active, coding agent용 MoE. GitHub PR mining, Docker executable environments, 약 800K verifiable software-engineering tasks. Mid-training은 GitHub/PR/review/repo-level 600B tokens, context 32K->262K, FIM + agent trajectories. Post-training은 SFT, software/web/UX/single-turn RL experts, GRPO, reward-hacking blocker, expert distillation. |

## DeepSeek 계열

| 계열 | 공개 recipe 요약 |
|---|---|
| DeepSeek LLM | [DeepSeek LLM](https://arxiv.org/abs/2401.02954), [[../00-assets/pdfs/deepseek-llm-2401.02954.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-LLM). 2T tokens, Chinese/English 중심, BBPE 100K conventional tokens + 15 special tokens. SFT는 1.5M instruction, helpful 1.2M 중 general 31.2%, math 46.6%, coding 22.2%; DPO 1 epoch. |
| DeepSeek-Coder | [DeepSeek-Coder](https://arxiv.org/abs/2401.14196), [[../00-assets/pdfs/deepseek-coder-2401.14196.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-Coder). 1.3B/6.7B/33B, 2T tokens, 87 programming languages, 87% code / 10% code-related English NL / 3% Chinese NL. Project-level corpus, dependency ordering, repo dedup, 16K context, next-token + FIM. |
| DeepSeekMath | [DeepSeekMath](https://arxiv.org/abs/2402.03300), [[../00-assets/pdfs/deepseekmath-2402.03300.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-Math). Common Crawl에서 fastText iterative classifier로 120B math tokens 수집. DeepSeek-Coder-Base-v1.5 7B에서 시작해 500B tokens 추가 학습, mixture는 56% math / 34% code / 10% natural language. GRPO 도입. |
| DeepSeek-V2 | [DeepSeek-V2](https://arxiv.org/abs/2405.04434), [[../00-assets/pdfs/deepseek-v2-2405.04434.pdf|PDF]]. 236B total / 21B active, 8.1T tokens, BBPE 100K, 128K context. MLA + DeepSeekMoE, SFT 후 GRPO RL. |
| DeepSeek-Coder-V2 | [DeepSeek-Coder-V2](https://arxiv.org/abs/2406.11931), [[../00-assets/pdfs/deepseek-coder-v2-2406.11931.pdf|PDF]]. DeepSeek-V2 intermediate checkpoint에서 6T tokens 추가. 60% source code / 10% math / 30% natural language, 총 노출 10.2T tokens. SFT 300M tokens, GRPO는 code/math prompts와 test/compiler/RM reward 사용. |
| DeepSeek-V3 | [DeepSeek-V3](https://arxiv.org/abs/2412.19437), [[../00-assets/pdfs/deepseek-v3-2412.19437.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-V3). 671B total / 37B active, 14.8T tokens, BBPE 128K, MLA + DeepSeekMoE, auxiliary-loss-free load balancing, MTP, FP8 training, DualPipe. SFT 1.5M instances, RL은 rule-based RM for math/code + model-based RM for free-form. |
| DeepSeek-R1 | [DeepSeek-R1](https://arxiv.org/abs/2501.12948), [[../00-assets/pdfs/deepseek-r1-2501.12948.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-R1). DeepSeek-V3-Base 기반. R1-Zero는 SFT 없이 GRPO/RL만으로 reasoning을 유도, reward는 accuracy + format 중심. 최종 R1은 cold-start SFT -> reasoning RL -> rejection sampling + 800K SFT -> second RL. |
| DeepSeek-V3.2 | [DeepSeek-V3.2](https://arxiv.org/abs/2512.02556), [[../00-assets/pdfs/deepseek-v3.2-2512.02556.pdf|PDF]], [official release](https://api-docs.deepseek.com/news/news251201). DeepSeek Sparse Attention를 MLA 위에 얹고 128K context 효율 개선. Continued pretraining은 indexer warm-up + sparse stage, post-training은 specialist distillation + mixed GRPO RL. Agentic synthesis는 code/search/general agent tasks와 thinking/non-thinking tool-use를 포함. |

## 보존 원칙

- [AI 판단] insight/reasoning 데이터만 늘리는 방식은 coding/agent 능력 보존에 취약하다. Qwen2.5-Coder의 70/20/10, DeepSeekMath의 56/34/10, DeepSeek-Coder-V2의 60/10/30처럼 specialist 훈련에서도 general/code/math replay를 유지한 사례가 더 강한 근거다.
- [AI 판단] agentic 능력은 정답 문장보다 실행 환경 feedback으로 보존해야 한다. Qwen3-Coder-Next와 DeepSeek-V3.2 모두 Docker/test/tool/search/Jupyter류 검증 가능한 환경을 RL/SFT에 넣었다.
- [AI 판단] 통찰 훈련은 Qwen3/R1처럼 별도 reasoning 단계에서 만든 뒤 thinking/non-thinking fusion 또는 distillation으로 합치는 편이 낫다. 그렇지 않으면 응답이 길어지고 tool-use latency와 instruction-following이 흔들릴 수 있다.
- [AI 판단] 최소 평가 게이트는 LiveCodeBench, HumanEval/MBPP+, Aider, SWE-Bench Verified/Multilingual, Terminal-Bench, function/tool-call format, long-context repo editing, math/verifier benchmark를 같이 둬야 한다.

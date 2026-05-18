---
date: 2026-05-14
type: lab-note
purpose: "Summarize Qwen and DeepSeek training recipes and extract retention lessons for insight training."
scope: "Qwen/Qwen2/Qwen2.5/Qwen3/Qwen3.6/Qwen-Coder/Qwen-Math, DeepSeek LLM/Coder/Math/V2/V3/R1/V3.2."
---

# 02 - Qwen / DeepSeek

## Conclusion

Qwen repeatedly mixes coding, math, and agent data into general models, then later separates and fuses thinking/non-thinking behavior. DeepSeek focuses on efficiency through MLA/MoE and then uses GRPO with verifiable rewards to improve reasoning, code, and agent behavior.

The retention lesson is direct: do not overwrite a coding or agentic base model with pure insight SFT/RL. Keep code, math, and tool-trajectory replay in the training loop and evaluate with executable tasks.

## Qwen Family

| Family | Public recipe summary |
|---|---|
| Qwen / Qwen1.5 | [Qwen Technical Report](https://arxiv.org/abs/2309.16609), [[../00-assets/pdfs/qwen-2309.16609.pdf|PDF]]. Up to 3T tokens from web, documents, encyclopedias, books, and code; `tiktoken`-based BPE with roughly 152K vocabulary; RoPE/RMSNorm/SwiGLU/QKV bias; SFT plus RLHF/PPO. The [Qwen1.5 blog](https://qwenlm.github.io/blog/qwen1.5/) covers 0.5B-110B models, 32K context, DPO/PPO preference alignment, RAG, agent use, and T-Eval. |
| Qwen1.5-MoE | [Qwen1.5-MoE blog](https://qwenlm.github.io/blog/qwen-moe/). Qwen1.5-MoE-A2.7B has 14.3B total and 2.7B active parameters, uses Qwen-1.8B upcycling, 64 experts, 4 shared experts, 60 routed experts, and 4 active routed experts. The report claims a 75% training-cost reduction and 1.74x inference speedup versus Qwen1.5-7B. |
| Qwen2 | [Qwen2 Technical Report](https://arxiv.org/abs/2407.10671), [[../00-assets/pdfs/qwen2-2407.10671.pdf|PDF]]. 7T tokens across roughly 30 language groups; tokenizer with 151,643 regular tokens plus 3 control tokens; dense models use GQA, Dual Chunk Attention, SwiGLU, RoPE, and RMSNorm; MoE models use shared and routed experts. Post-training includes 500K+ instruction examples, 32K-context SFT, and offline/online DPO. |
| Qwen2.5 | [Qwen2.5 Technical Report](https://arxiv.org/abs/2412.15115), [[../00-assets/pdfs/qwen2.5-2412.15115.pdf|PDF]], [blog](https://qwenlm.github.io/blog/qwen2.5/). 18T tokens; tokenizer control tokens expanded from 3 to 22; dense 0.5B-72B models; 7B+ models support 128K context and 8K output. Post-training uses 1M+ SFT examples, roughly 150K DPO pairs, and online RL/GRPO. Qwen2.5-Coder and Qwen2.5-Math data are reused in the general model. |
| Qwen3 | [Qwen3 Technical Report](https://arxiv.org/abs/2505.09388), [[../00-assets/pdfs/qwen3-2505.09388.pdf|PDF]], [blog](https://qwenlm.github.io/blog/qwen3/). 36T tokens, 119 languages and dialects, Qwen2.5-VL for PDF extraction, and Qwen2.5-Math/Coder for synthetic math/code data. Dense models range from 0.6B to 32B; MoE models include 30B-A3B and 235B-A22B. Post-training has four stages: long-CoT cold start, reasoning RL/GRPO, thinking-mode fusion, and general RL. |
| Qwen3.6 | [Qwen3.6-35B-A3B model card](https://huggingface.co/Qwen/Qwen3.6-35B-A3B), [Qwen3.6-27B blog](https://qwen.ai/blog?id=qwen3.6-27b). As of May 2026, no separate technical-report PDF was found. The model card emphasizes agentic coding and thinking preservation, with 262,144 native context and up to 1,010,000 extended context. |

## Qwen-Coder / Qwen-Math

| Family | Public recipe summary |
|---|---|
| CodeQwen1.5 | [CodeQwen1.5 blog](https://qwenlm.github.io/blog/codeqwen1.5/). Qwen1.5-based model trained on roughly 3T code-related tokens across 92 programming languages, with 64K context, repo-level long-sequence code pretraining, and evaluation on HumanEval, MBPP, LiveCodeBench, MultiPL-E, SWE-Bench, CodeEditorBench, Spider, and BIRD. |
| Qwen2.5-Coder | [Qwen2.5-Coder Technical Report](https://arxiv.org/abs/2409.12186), [[../00-assets/pdfs/qwen2.5-coder-2409.12186.pdf|PDF]]. 0.5B-32B models trained on 5.5T tokens. Final mixture: 70% code, 20% text, 10% math. Uses FIM and repo/file markers, 5.2T file-level tokens, 300B repo-level tokens, context extension from 8K to 32K, RoPE base 10K to 1M, YaRN to 128K, then SFT and DPO. |
| Qwen2.5-Math | [Qwen2.5-Math Technical Report](https://arxiv.org/abs/2409.12122), [[../00-assets/pdfs/qwen2.5-math-2409.12122.pdf|PDF]]. Math corpus grows from roughly 700B to 1T+ tokens, followed by continuous pretraining from Qwen2.5. CoT SFT uses 2M English and 500K Chinese examples; TIR uses 190K examples plus 75K Chinese translations. Reward modeling uses 361K English and 257K Chinese math problems, GRPO, rule verifiers, and reward models. |
| Qwen3-Coder-Next | [Qwen3-Coder-Next Technical Report](https://arxiv.org/abs/2603.00729), [[../00-assets/pdfs/qwen3-coder-next-2603.00729.pdf|PDF]], [GitHub](https://github.com/QwenLM/Qwen3-Coder). 80B total / 3B active MoE model for coding agents. Uses GitHub PR mining, Docker executable environments, roughly 800K verifiable software-engineering tasks, 600B mid-training tokens from GitHub/PR/review/repo-level data, context extension from 32K to 262K, FIM, agent trajectories, SFT, software/web/UX/single-turn RL experts, GRPO, reward-hacking blockers, and expert distillation. |

## DeepSeek Family

| Family | Public recipe summary |
|---|---|
| DeepSeek LLM | [DeepSeek LLM](https://arxiv.org/abs/2401.02954), [[../00-assets/pdfs/deepseek-llm-2401.02954.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-LLM). 2T-token Chinese/English-focused base with BBPE 100K conventional tokens and 15 special tokens. SFT uses 1.5M instruction examples; the 1.2M helpful subset includes 31.2% general, 46.6% math, and 22.2% coding examples; DPO runs for one epoch. |
| DeepSeek-Coder | [DeepSeek-Coder](https://arxiv.org/abs/2401.14196), [[../00-assets/pdfs/deepseek-coder-2401.14196.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-Coder). 1.3B/6.7B/33B models trained on 2T tokens across 87 programming languages; 87% code, 10% code-related English natural language, and 3% Chinese natural language. Uses project-level corpus construction, dependency ordering, repo deduplication, 16K context, next-token prediction, and FIM. |
| DeepSeekMath | [DeepSeekMath](https://arxiv.org/abs/2402.03300), [[../00-assets/pdfs/deepseekmath-2402.03300.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-Math). Collects 120B math tokens from Common Crawl through iterative fastText classification. Starts from DeepSeek-Coder-Base-v1.5 7B and adds 500B training tokens with a 56% math / 34% code / 10% natural-language mixture. Introduces GRPO. |
| DeepSeek-V2 | [DeepSeek-V2](https://arxiv.org/abs/2405.04434), [[../00-assets/pdfs/deepseek-v2-2405.04434.pdf|PDF]]. 236B total / 21B active, 8.1T tokens, BBPE 100K, 128K context, MLA + DeepSeekMoE, followed by SFT and GRPO RL. |
| DeepSeek-Coder-V2 | [DeepSeek-Coder-V2](https://arxiv.org/abs/2406.11931), [[../00-assets/pdfs/deepseek-coder-v2-2406.11931.pdf|PDF]]. Adds 6T tokens to a DeepSeek-V2 intermediate checkpoint. Mixture: 60% source code, 10% math, 30% natural language, with 10.2T total token exposure. SFT uses 300M tokens; GRPO uses code/math prompts and rewards from tests, compilers, and reward models. |
| DeepSeek-V3 | [DeepSeek-V3](https://arxiv.org/abs/2412.19437), [[../00-assets/pdfs/deepseek-v3-2412.19437.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-V3). 671B total / 37B active, 14.8T tokens, BBPE 128K, MLA + DeepSeekMoE, auxiliary-loss-free load balancing, MTP, FP8 training, and DualPipe. SFT uses 1.5M instances. RL uses rule-based reward models for math/code and model-based reward models for free-form outputs. |
| DeepSeek-R1 | [DeepSeek-R1](https://arxiv.org/abs/2501.12948), [[../00-assets/pdfs/deepseek-r1-2501.12948.pdf|PDF]], [GitHub](https://github.com/deepseek-ai/DeepSeek-R1). Based on DeepSeek-V3-Base. R1-Zero induces reasoning with GRPO/RL and accuracy/format rewards without SFT. Final R1 uses cold-start SFT, reasoning RL, rejection sampling plus roughly 800K SFT examples, then a second RL stage. |
| DeepSeek-V3.2 | [DeepSeek-V3.2](https://arxiv.org/abs/2512.02556), [[../00-assets/pdfs/deepseek-v3.2-2512.02556.pdf|PDF]], [official release](https://api-docs.deepseek.com/news/news251201). Adds DeepSeek Sparse Attention on top of MLA for efficient 128K context. Continued pretraining uses indexer warm-up and a sparse stage; post-training uses specialist distillation and mixed GRPO RL. Agentic synthesis includes code, search, general-agent tasks, and thinking/non-thinking tool use. |

## Retention Principles

- Insight-only SFT/RL is risky for coding and agent retention. Qwen2.5-Coder's 70/20/10 mix, DeepSeekMath's 56/34/10 mix, and DeepSeek-Coder-V2's 60/10/30 mix all show that specialist training keeps general/code/math replay.
- Agentic behavior should be preserved through executable feedback, not only by preferred answer text. Qwen3-Coder-Next and DeepSeek-V3.2 both include Docker, tests, tools, search, or notebook-like environments in SFT/RL.
- Insight behavior should be trained as a separate reasoning mode, then fused or distilled carefully. Otherwise responses may become longer, tool-use latency may increase, and instruction-following may drift.
- The minimum retention gate should include LiveCodeBench, HumanEval/MBPP+, Aider, SWE-Bench Verified or multilingual variants, Terminal-Bench, function/tool-call format checks, long-context repo editing, and math/verifier benchmarks.

---
date: 2026-05-14
type: agent-note
lane: D
scope: "Qwen3.6/Gemma 4 post-training practicalities"
model: "gpt-5.5 xhigh subagent"
---

# Lane D - Open Model Practicalities

## Verdict

Do not begin by running RL directly on `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, or `google/gemma-4-31B-it`. Start with a smaller model, adapter isolation, and SFT/DPO for the insight procedure. Add GRPO only after the reward has been tested.

## Model Starting Points

| Use | Candidates |
| --- | --- |
| first fast experiment | `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it` |
| Qwen comparison | `Qwen/Qwen3.5-4B` or Qwen3 4B/8B family |
| later scale-up | `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, `google/gemma-4-26B-A4B-it`, `google/gemma-4-31B-it` |

## Training Order

1. Stage 0: Build a no-training baseline with a frontier model, repository retrieval, and an insight protocol.
2. Stage 1 SFT: Use roughly 300-1,000 high-quality insight traces. The target is the procedure, not the final conclusion: candidate frames, counterframes, selected insight, and action implications.
3. Stage 2 DPO/IPO/KTO: Use roughly 1,000-3,000 chosen/rejected pairs. Rejected examples should include sycophancy, pseudo-depth, unsupported claims, and abstract advice without action implications.
4. Stage 3 GRPO: Do not reward final verdicts. Reward process features such as groundedness, anti-pseudo-depth, counterexamples, evidence separation, and stale-context penalties.

## Adapter Strategy

- Keep base weights frozen.
- Save `insight-sft`, `insight-dpo`, and `process-grpo` adapters separately.
- Operate through adapter loading and switching by default.
- Merge only after the release retention suite passes.
- Use PEFT/TRL as the default candidate stack for adapter-based SFT, DPO, and RL experiments.
- Do not use multi-adapter merge as a first operating mode; sign conflicts, special-token or embedding conflicts, and MoE delta materialization are plausible risks.

## Model-Specific Notes

As of 2026-05, the Hugging Face card for `Qwen/Qwen3.6-27B` lists Apache 2.0. It is a good scale-up candidate, but not the first experiment.

The `Qwen/Qwen3.6-35B-A3B` model card emphasizes agentic coding and thinking preservation. It also documents vLLM/SGLang support for reasoning and tool-call parsers. This model should be treated as a strong capability baseline to preserve, not as the first target for insight RL.

Google's 2026-04 Gemma 4 announcement presents E2B, E4B, 26B MoE, and 31B Dense models under Apache 2.0, with emphasis on agentic workflows and function calling. Hugging Face/Google Cloud also provide a Gemma 4 E2B tool-calling fine-tuning example.

## Framework Choice

| Purpose | Candidate |
| --- | --- |
| fast iteration | TRL + PEFT/QLoRA |
| local or VRAM-constrained training | Unsloth |
| multi-GPU RL | verl or OpenRLHF |
| sample-level evaluation logging | Lighteval |

## Retention Gate

The preservation target should be: adapter-on improves insight evaluation while general capability stays effectively unchanged from the frozen baseline.

Candidate checks:

- MMLU-Pro, GPQA, AIME, and LiveCodeBench
- long-context MRCR/NIAH
- Korean-language or bilingual reasoning, if relevant to the operating domain
- tool and function calling
- repository-grounded QA
- MMMU/OCRBench/chart or document QA for multimodal models

If core benchmarks fall by more than roughly 2-5%, or if tool-calling and long-context failures repeatedly increase, do not merge. Keep the adapter separate and revisit data, rank, and learning rate.

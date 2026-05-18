---
date: 2026-05-14
type: analysis
purpose: "Extract patterns that repeat across public LLM training recipes."
scope: "Hugging Face, AI2, Qwen, DeepSeek, Meta, Google, Cohere, NVIDIA, Microsoft, Apple, Databricks/MosaicML."
---

# Cross-Lab Patterns

## 1. Capability Target and Evaluation Come First

Smol Training Playbook, Tülu 3, Qwen3, DeepSeek-R1, and Command A all start from a concrete target: what the model should do and how the team will measure it.

For this project, "better career judgment" is too broad. The evaluation axes need to be decomposed first: groundedness, frame quality, discriminative power, counterframe quality, action implication, anti-pseudo-depth, and anti-sycophancy.

## 2. Specialist Training Keeps Replay

Qwen2.5-Coder keeps code/text/math in the mixture. DeepSeekMath keeps math/code/natural language. DeepSeek-Coder-V2 keeps code/math/natural language.

This is the central retention pattern. If insight SFT/RL only sees career or strategy documents, the model may start answering agentic coding prompts with long abstract memos. Replay is not optional.

## 3. Reasoning RL Is a Staged Pipeline

DeepSeek-R1 uses cold-start SFT, reasoning RL, rejection sampling plus SFT, then final RL. Qwen3 uses long-CoT cold start, reasoning RL, thinking-mode fusion, then general RL. Tülu 3 uses SFT, DPO, then RLVR.

The lesson is that reward alone is not the system. Format, readability, mode control, post-RL data filtering, and integration all matter.

## 4. RL Works Best Where Rewards Are Verifiable

DeepSeekMath, DeepSeek-R1, Qwen2.5-Math, DAPO, and Tülu 3 rely on verifiable math, code, tool, or format rewards.

The final conclusion of an organizational or career judgment is not verifiable in the same way. Use process rewards instead: source freshness, evidence-overclaim penalties, clear separation of facts from estimates and recommendations, counterframe generation, and tool-call correctness.

## 5. Synthetic Data Is Standard, but Filtering Is the Core Work

Phi-4, Nemotron, Llama 3, Qwen3, DeepSeek-R1, and Gemma 3 all use synthetic data or distillation.

Synthetic insight traces are possible, but large volumes of polished advice can teach pseudo-depth. The pipeline needs adversarial rejection, source-grounded review, hidden evaluation, and style containment.

## 6. Thinking and Non-Thinking Modes Are Separated

Qwen3 explicitly handles thinking/non-thinking fusion. Qwen3.6 emphasizes thinking preservation. DeepSeek-V3.2 treats thinking and non-thinking tool use together.

Insight behavior should be a separate mode. Coding/tool requests should stay concise and executable; career or organizational strategy requests can activate sensemaking mode.

## 7. Agentic Ability Is Evaluated Through Execution

Qwen3-Coder-Next and DeepSeek-V3.2 include executable software tasks, Docker, tests, search, and tool feedback. Repo-level, terminal, and tool-call-format benchmarks are now more relevant than simple code-generation tasks.

Capability retention should be a checkpoint gate, not only a release gate. LiveCodeBench, Aider, SWE-Bench Verified or multilingual variants, Terminal-Bench, BFCL/function calling, and long-context repo editing should all be tracked.

## 8. Openness and Performance Are Different Axes

Gemini, GPT-4, and Grok are important models, but their training recipes are not very open. OLMo, OpenELM, Nemotron 3, FineWeb, and Tülu may be less dominant in raw capability, but they are more valuable as recipe assets.

For this compendium, "strong model" and "learnable recipe" must be kept separate.

## 9. Post-Training Is Not One SFT Run

Llama 3, Tülu 3, Command A, Qwen3, and DeepSeek-R1 combine SFT rounds, rejection sampling, DPO/PPO/GRPO/RLVR, distillation, and sometimes model merging.

Insight capability should follow a similar staged flow: candidate generation, critique, preference/rerank, limited process RL, and retention audit.

## 10. Retention Is Item-Level Regression, Not Only Average Score

The retention literature and the post-training recipes point to the same conclusion: average benchmark score is not enough.

The capability-retention gate must count cases where an earlier checkpoint was correct and a later checkpoint is wrong. Coding and tool-format regressions should not be hidden inside aggregate gains.

## Pattern Summary

The repeated structure across labs is:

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

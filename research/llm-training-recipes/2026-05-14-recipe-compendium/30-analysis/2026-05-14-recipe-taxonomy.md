---
date: 2026-05-14
type: analysis
purpose: "Classify LLM training recipes into reusable types."
scope: "Public technical reports, playbooks, model cards, and code repositories collected in the 2026-05-14 compendium."
---

# Recipe Taxonomy

## 1. Transparent Base Pretraining Recipes

Examples: OLMo, OLMo 2, Apple OpenELM, FineWeb, Nemotron 3.

Common traits:
- Data composition and filtering are documented as carefully as model architecture.
- Recipe value rises when config, code, logs, checkpoints, and evaluation are public together.
- Downstream evaluation informs training decisions instead of being treated as an afterthought.

This project is unlikely to repeat base pretraining, but this family defines when a training experiment becomes reusable knowledge rather than a one-off result.

## 2. Data-Centric Small-Model Recipes

Examples: SmolLM2/3, Phi-3/Phi-4, Gemma 2/3, OpenELM.

Common traits:
- For small models, data quality, curriculum, teacher distillation, and mixture timing can matter more than token budget.
- Synthetic data is not just augmentation; it is a core part of the curriculum.
- Without scientific evaluation and ablations, a small-model report is closer to an anecdote than a recipe.

For insight training, the core data problem is not volume. It is building examples that separate genuine insight from pseudo-insight.

## 3. Specialist Continued-Pretraining Recipes

Examples: Qwen2.5-Coder, Qwen2.5-Math, DeepSeek-Coder, DeepSeekMath, DeepSeek-Coder-V2.

Common traits:
- Specialist models are not trained only on specialist data.
- Qwen2.5-Coder keeps a code/text/math mixture; DeepSeekMath keeps a math/code/natural-language mixture.
- Repo-level context, FIM, test/compiler feedback, and rule verifiers bring task structure into training.

This is the clearest retention lesson. If insight training uses only career or strategy documents, coding/tool/instruction behavior can drift. Coding, tool, and general replay should stay in the mixture.

## 4. Reasoning RL / RLVR Recipes

Examples: DeepSeek-R1, Qwen3, DAPO, Tülu 3, Open-R1.

Common traits:
- They do not start with raw RL. Cold-start traces or SFT first establish language, format, and readability.
- Rewards are strongest when verifiable: math/code rule verifiers, execution results for tool use, and parsers for format.
- After RL, many pipelines use rejection sampling to create new SFT data or fuse thinking/non-thinking modes.

For open-ended advisory work, final-answer rewards are too weak. Rewards should be limited to procedure: source freshness, evidence use, counterframe coverage, overclaim penalties, and instruction/tool compliance.

## 5. Preference / Reranking Recipes

Examples: InstructGPT, Llama 2/3, Command A, DPO, SimPO, KTO, ORPO, Unpacking DPO/PPO.

Common traits:
- Preference-data quality often matters more than the algorithm choice.
- If rejected answers are not designed carefully, the model may learn stylistic cues rather than judgment quality.
- DPO-style methods are simpler than RL, but they do not automatically prevent forgetting or style overwrite.

Insight work should use preference learning or a reranker before RL. Rejected examples should include vague profundity, forced autobiographical fit, user-pleasing sycophancy, and strategic-memo answers to coding prompts.

## 6. Synthetic Data / Distillation Recipes

Examples: Phi-4, Nemotron, Llama 3, Qwen3 strong-to-weak distillation, DeepSeek-R1 distillation, Gemma 3.

Common traits:
- Strong teachers generate synthetic data, then reward models, filters, or model committees reduce noise.
- Synthetic data needs diversity and filtering more than raw quantity.
- Distillation transfers both capability and style.

Strategic insight labels will be expensive. A practical pipeline can use brain-derived source packets, a frontier teacher, adversarial reviewers, and verifiers, but it also needs style-containment checks so the model does not merely copy teacher voice.

## 7. Agentic Coding / Executable-Environment Recipes

Examples: Qwen3-Coder-Next, DeepSeek-V3.2, Qwen3.6 model card, parts of Tülu/Open-Instruct, SWE/Terminal/LiveCodeBench-style tasks.

Common traits:
- The target is not plausible code text. It is executable trajectories in Docker, tests, search, tools, or notebook-like environments.
- Long-context repo handling, patch generation, tool-call format, and terminal use are treated as separate abilities.

Because this project must preserve agentic coding behavior, this family should anchor the retention set. MMLU-like averages will not catch these regressions.

## 8. Infrastructure / Scaling Recipes

Examples: Nanotron/Ultra-Scale Playbook, DeepSeek-V3 FP8/DualPipe, DBRX/MosaicML LLM Foundry, Nemotron.

Common traits:
- Distributed strategy, memory, storage, checkpointing, node failures, throughput, and MFU are part of the recipe.
- Some apparent model-quality issues are actually infrastructure or data-loader issues.

For this repo, the near-term priority is not reproducing full pretraining infrastructure. It is building clean LoRA/adapter/reranker/SFT/GRPO experiment harnesses with logs, checkpoints, and reproducibility metadata from the beginning.

## Bottom Line

This project needs a combination of recipe families:

- Reproducibility standards: OLMo, OpenELM, Nemotron, FineWeb
- Insight data quality: Smol, Phi, Gemma, FineWeb
- Specialist retention: Qwen-Coder/Math, DeepSeek-Coder/Math
- Reasoning RL: DeepSeek-R1, Qwen3, DAPO, Tülu 3
- Agentic retention: Qwen3-Coder-Next, DeepSeek-V3.2, Qwen3.6 model cards
- Infrastructure: Nanotron, LLM Foundry, DeepSeek-V3

---
date: 2026-05-14
purpose: "Organize public LLM training recipes by lab, training stage, and level of reproducibility for later insight-training design."
scope: "Public recipes relevant to adding strategic insight capability while preserving agentic coding ability."
---

# 2026-05-14 Recipe Compendium

This compendium collects public recipes for LLM pretraining, continued pretraining, instruction tuning, preference optimization, RLHF/RLVR, reasoning RL, and agentic coding training.

- **Parent**: [[../INDEX|llm-training-recipes]]
- **Related synthesis**: [[../../llm-value-judgment-rl/2026-05-14-capability-retention/90-synthesis/2026-05-14-final-memo|Capability retention final memo]]

## Directory

| Path | Description |
|------|------|
| [[00-assets/INDEX|00-assets/]] | PDF inventory and external source assets. |
| [[10-source-map/INDEX|10-source-map/]] | Primary sources, PDF/URL status, openness, and recipe relevance. |
| [[20-lab-notes/INDEX|20-lab-notes/]] | Research notes grouped by lab or model family. |
| [[30-analysis/INDEX|30-analysis/]] | Recipe taxonomy, cross-lab patterns, and implications for insight training. |
| [[90-synthesis/INDEX|90-synthesis/]] | Final judgment and recommended reading order. |

## Short Takeaway

The main lesson is not simply how to make a model smarter. It is how to add a new capability without damaging capabilities the base model already has. Qwen, DeepSeek, Nemotron, Tülu, Llama 3, and Command A all keep some mix of general, code, math, tool, or instruction replay when they train specialist behavior.

For this project, the safer design is to borrow selectively from Qwen-style thinking/non-thinking separation, DeepSeek-R1-style cold-start reasoning and GRPO, Tülu/Open-Instruct-style SFT-DPO-RLVR pipelines, and Qwen3-Coder-Next/DeepSeek-V3.2-style executable agent tasks, while keeping the base model frozen or isolating changes in an unmerged adapter.

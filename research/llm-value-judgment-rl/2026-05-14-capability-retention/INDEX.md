---
date: 2026-05-14
type: research-hub
scope: "How to preserve coding, agentic, and instruction-following ability while adding strategic insight behavior."
---

# 2026-05-14 Capability Retention

As of 2026-05-14, this track studies how to add abductive sensemaking and strategic insight behavior to open models such as `Qwen/Qwen3.6-*` and `google/gemma-4-*` without damaging programming, agentic coding, tool-use, or instruction-following ability.

## Short Conclusion

The default operating principle should be frozen base, isolated adapter, replay/KL, and hard capability-retention gates. Training should not proceed on the assumption that a useful new behavior will leave existing behavior intact.

The safer path is not to full fine-tune or run RL directly on `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, or `google/gemma-4-31B-it`. First test smaller models or unmerged adapters, show measurable improvement on `Brain Insight Eval v0`, and require every checkpoint to pass coding, tool-use, and instruction-following gates.

## Directory

| Path | Description |
|------|------|
| [[./10-source-map/INDEX|10-source-map]] | Sources on catastrophic forgetting, alignment tax, evaluation benchmarks, Qwen/Gemma, TRL, and PEFT. |
| [[./20-agent-notes/INDEX|20-agent-notes]] | Parallel GPT-5.5 xhigh research notes. |
| [[./30-analysis/INDEX|30-analysis]] | Capability-retention strategy and retention-gate design. |
| [[./90-synthesis/INDEX|90-synthesis]] | Final synthesis memo. |

## Key Outputs

| File | Description |
|------|------|
| [[./90-synthesis/2026-05-14-final-memo|final memo]] | Recommended architecture and training order for adding insight behavior without losing existing abilities. |
| [[./30-analysis/2026-05-14-retention-strategy|retention strategy]] | Execution strategy covering adapters, replay, KL, model merging, and RL limits. |
| [[./30-analysis/2026-05-14-evaluation-gates|evaluation gates]] | Evaluation bundles for preserving coding, agentic coding, tool use, and instruction following. |
| [[./10-source-map/2026-05-14-source-map|source map]] | Key sources checked during this review. |

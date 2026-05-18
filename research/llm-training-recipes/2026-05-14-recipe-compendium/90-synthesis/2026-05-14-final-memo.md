---
date: 2026-05-14
type: synthesis
purpose: "Summarize the public LLM training recipe review into a final judgment."
scope: "Research on adding strategic insight capability while preserving existing agentic coding ability."
---

# Final Memo - LLM Training Recipe Compendium

## Verdict

The idea is directionally sound, but the framing should change. The target is not "reinforcement learning for value judgment." The target is a safe strategic sensemaking, insight selection, and evidence-grounded judgment mode on top of an agentic coding-capable model.

Public recipes make one risk clear: running insight-only SFT/RL directly on Qwen3.6/Gemma-style models is not the safe first move. The safer structure is:

```text
Frozen coding/agent-capable base
+ retrieval
+ insight scaffold
+ verifier
+ preference reranker or unmerged adapter
+ hard retention gates
```

## What Was Loaded

As of 2026-05-14, 51 PDFs are stored under `00-assets/pdfs/`.

Core groups:
- Hugging Face/AI2: Smol Training Playbook, SmolLM2, FineWeb, OLMo, OLMo 2, OLMoE, Tülu 3
- Qwen: Qwen, Qwen2, Qwen2.5, Qwen2.5-Coder, Qwen2.5-Math, Qwen3, Qwen3-Coder-Next
- DeepSeek: DeepSeek LLM, Coder, Math, V2, Coder-V2, V3, R1, V3.2
- Frontier/open labs: Llama 2/3, Gemma/Gemini, Mistral/Mixtral, Command A, Nemotron, Phi, OpenELM, Apple foundation models
- Alignment/methods: InstructGPT, Constitutional AI, DPO, SimPO, KTO, ORPO, DAPO, Unpacking DPO/PPO

Some sources are URL-only because the model card, blog, or code repository is the better primary source: Qwen3.6, Nanotron/Ultra-Scale Playbook, Open-R1, DBRX/MPT, xAI Grok, and related materials.

## Best Sources by Use

| Purpose | Read first |
|------|------|
| Reproducible base pretraining standards | OLMo, OLMo 2, OpenELM, Nemotron 3 |
| Data quality and small-model recipes | Smol Training Playbook, SmolLM2, FineWeb, Phi-4, Gemma 3 |
| Preserving existing ability during specialist training | Qwen2.5-Coder, Qwen2.5-Math, DeepSeekMath, DeepSeek-Coder-V2 |
| Reasoning RL / RLVR | DeepSeek-R1, Qwen3, Tülu 3, DAPO, Open-R1 |
| Agentic coding retention | Qwen3-Coder-Next, DeepSeek-V3.2, Qwen3.6 model cards |
| Preference/reranker work | InstructGPT, DPO, Unpacking DPO/PPO, Command A, Llama 3 |
| Infrastructure/scaling | Nanotron/Ultra-Scale, DeepSeek-V3, DBRX/MosaicML LLM Foundry, Nemotron |

## Key Insight

The strongest recipes repeat the same pattern:

1. Define the target capability and evaluation first.
2. Treat data mixture and filtering as more important than raw volume.
3. Keep general/code/math/tool replay even when training a specialist behavior.
4. Treat reasoning RL as a staged pipeline with cold start, SFT, rejection sampling, and mode fusion.
5. Use RL only where the process reward is verifiable.
6. Measure capability retention through item-level regression, not only average benchmark score.

## Direct Answer to the Original Idea

RL is not the answer by itself. It is a late-stage tool that should be used narrowly.

The better execution plan is:

1. Build `Brain Insight Eval v0`.
2. Build `Capability Retention Gate v0`.
3. Build a no-weight retrieval/scaffold/reranker baseline.
4. Use unmerged adapter SFT only if the no-weight baseline is insufficient.
5. Use preference learning or a reranker to distinguish real insight from pseudo-insight.
6. Use RL only for process rewards such as source freshness, overclaim penalties, evidence-language discipline, counterframes, and tool-call correctness.
7. At every checkpoint, count `1->0 regression` for coding, tool-use, and instruction-following items.

## Reading Order

1. [[../10-source-map/2026-05-14-source-map|source map]]
2. [[../30-analysis/2026-05-14-recipe-taxonomy|recipe taxonomy]]
3. [[../30-analysis/2026-05-14-cross-lab-patterns|cross-lab patterns]]
4. [[../30-analysis/2026-05-14-implications-for-insight-model|implications for insight model]]
5. Drop into [[../20-lab-notes/INDEX|lab notes]] when a specific model family or method matters.

## Bottom Line

To add insight without losing agentic coding ability, do not overwrite the model with a new "personality." Add a separate insight mode, reranker, or adapter, and treat replay, KL, and retention gates as hard constraints.

The next artifacts should be design documents, not more paper summaries: `Brain Insight Eval v0` and `Capability Retention Gate v0`.

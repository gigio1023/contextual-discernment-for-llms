---
date: 2026-05-14
purpose: "Project-specific training policy for contextual discernment experiments."
scope: "What agents may scaffold or run"
---

# Project Training Policy

Apply this policy under `docs/research/research-goal-prompt-v0.md` and `docs/training/ml-intern-harness-adaptation-v0.md`. The project goal prompt and ML Intern-inspired operating model are broader and higher priority: hypothesis, literature, data audit, smoke run, ablation, one experiment, miss analysis, critique, and paper-ready notes first; Hugging Face execution second.

## Allowed Immediately

- Read and summarize research.
- Create eval design docs.
- Create dataset schema docs.
- Create no-weight baseline scaffolds.
- Create dry-run scripts that operate on toy/public data.
- Create configs marked `scaffold` or `dry_run`.

## Requires Gate Docs

Weight-updating SFT, DPO/IPO/KTO/SimPO, reward model training, or GRPO requires:

- `Brain Insight Eval v0`
- `Capability Retention Gate v0`
- `Personal Drift Gate + Data Pipeline v0`

## Requires Explicit User Confirmation

- Running paid GPU jobs
- Uploading anything to Hugging Face Hub
- Training on personal/private decision traces
- Creating adapters from private data
- Any command that may expose private data to an external API

## Forbidden by Default

- Full fine-tuning a coding-capable base model
- Merging insight adapters into base models
- Rewarding final life/career verdicts directly
- Training on pending decisions as ground truth
- Mixing investment data into the general insight adapter
- Committing private data, checkpoints, weights, adapters, tokens, or raw logs

## Required Report Format for Training/Eval Work

When proposing or completing a training/eval task, report:

- hypothesis
- goal prompt or research question
- literature or official-doc evidence checked
- model
- data source
- dataset audit status
- whether personal/private data is involved
- gate status
- smoke-run status
- expected compute
- expected output files
- metric and miss-analysis plan
- ablation arms and decision rule
- critique or reviewer-risk plan
- retention evaluation plan
- personal drift evaluation plan
- paper-ready note or artifact path
- unresolved risks

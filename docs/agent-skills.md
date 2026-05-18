---
date: 2026-05-14
purpose: "Document the project agent skill stack under the ML Intern-inspired research operating model."
scope: "Codex/Claude-compatible skills installed under .agents/skills"
---

# Agent Skills

This repo uses project-level skills so agents can follow the same operating rules across sessions.

Read this together with `AGENTS.md`, `CONTRIBUTING.md`, `docs/research/agentic-contextual-judgment-agenda-v0.md`, `docs/research/research-goal-prompt-v0.md`, and `docs/training/ml-intern-harness-adaptation-v0.md`.

The project goal prompt and ML Intern-inspired operating model come first. Agent skills are execution aids under that model, not the strategy itself.

## Skill Roles

| Skill | Role |
|------|------|
| `docs/research/agentic-contextual-judgment-agenda-v0.md` | Canonical project agenda. Use to preserve the long-horizon agentic contextual judgment target and avoid drifting back into APD-only iteration. |
| `docs/evals/agentic-contextual-judgment-benchmark-v0.md` | Current benchmark design. Use for episode schema, failure labels, source/tool capture, and the first 10-episode public-synthetic seed plan. |
| `docs/research/research-goal-prompt-v0.md` | Canonical project goal prompt. Use to preserve the measurement standard, ablation arms, and active agentic episode benchmark objective. |
| `docs/training/ml-intern-harness-adaptation-v0.md` | Primary research operating model. Use before skill-specific work to structure hypotheses, evidence gathering, data audit, experiments, miss analysis, and paper-ready notes. |
| `docs/research/research-process-review-v0.md` | Current process review. Use to understand why the next milestone is a small evidence loop rather than more scaffolding or training readiness. |
| `.agents/skills/contextual-discernment-research/` | Project research skill. Use for hypothesis design, validation planning, ablation setup, miss analysis, critique, and paper-ready writeups. It integrates ML Intern discipline with Archora-style synthesis, hypothesis, validation, stats, counterargument, and peer-review checks. |
| `.agents/skills/hf-post-training/` | Hugging Face execution guardrail. Use after the ML Intern operating model for TRL, PEFT, Unsloth, vLLM, dataset, evaluation, SFT, DPO, GRPO, LoRA/QLoRA, or post-training work. |
| `.agents/skills/hf-cli/` | Official Hugging Face Hub CLI workflow for auth, model/dataset/repo management, Jobs, uploads, downloads, papers, and Hub metadata. |
| `.agents/skills/huggingface-datasets/` | Official Hugging Face Dataset Viewer workflow for dataset discovery, split/config inspection, row previews, filtering, parquet links, and size/statistics checks. |
| `.agents/skills/huggingface-community-evals/` | Official Hugging Face local eval workflow for `inspect-ai`, `lighteval`, and backend selection across vLLM, Transformers, and accelerate. |
| `.agents/skills/huggingface-llm-trainer/` | Official Hugging Face training workflow for TRL/Unsloth SFT, DPO, GRPO, reward modeling, HF Jobs, cost estimates, Trackio, and Hub persistence. |

## Operating Rule

For any research, evaluation, dataset, or model-training-adjacent task, agents should apply the operating model and skills in this order:

1. Read repo guardrails in `AGENTS.md`.
2. Read contribution rules in `CONTRIBUTING.md`.
3. Read `docs/research/agentic-contextual-judgment-agenda-v0.md`.
4. Read `docs/evals/agentic-contextual-judgment-benchmark-v0.md`.
5. Read `docs/research/research-goal-prompt-v0.md`.
6. Read `docs/training/ml-intern-harness-adaptation-v0.md`.
7. Read `docs/research/research-process-review-v0.md` when choosing the next branch.
8. Use `contextual-discernment-research` for hypothesis, validation, ablation, miss analysis, critique, or paper-ready notes.
9. State the hypothesis, evidence need, dataset audit, model/runtime check, smoke path, artifact plan, ablation arms, and decision rule.
10. Use `hf-post-training` to classify whether HF execution or training is allowed now.
11. If exact Hugging Face APIs, commands, dataset behavior, eval runners, model support, cloud hardware, or prices matter, verify current official docs before relying on memory.
12. Use the official Hugging Face skill that matches the task: `hf-cli`, `huggingface-datasets`, `huggingface-community-evals`, or `huggingface-llm-trainer`.

LLM operation testing must use `test.ipynb` on an actual GPU runtime. Do not use local Ollama runs as operation-test or model evidence for this project.

## Testing Rule

Testing in this repo is a reliability guard, not a coverage target. Keep tests concise, necessary, and behavior-facing.

Prefer Detroit-style smoke or integration tests that exercise real repo code through public inputs, temporary files, CLI boundaries, generated reports, schemas, and gate decisions. Do not add mock-heavy tests, tests that mostly prove the mock, tests that mirror private helper implementation details, or broad suites written only to raise coverage.

Mock only unavoidable external boundaries such as paid model providers, network APIs, or unavailable GPUs. Even then, keep the actual script, schema, report, or gate behavior under test.

## Skill Selection

| Task | Skill to use |
|------|--------------|
| Research goal framing, hypothesis design, validation protocol, ablation design, miss taxonomy, critique, paper-ready notes | `contextual-discernment-research` |
| Hub authentication, repo setup, uploads, downloads, Jobs, cache, model or dataset metadata | `hf-cli` |
| Dataset inspection, split/config discovery, row previews, filters, parquet URLs, size/statistics checks | `huggingface-datasets` |
| Local evaluation with `inspect-ai`, `lighteval`, vLLM, Transformers, or accelerate | `huggingface-community-evals` |
| TRL or Unsloth training scaffold, SFT, DPO, GRPO, reward modeling, cost estimates, Trackio, HF Jobs | `huggingface-llm-trainer` |
| Any research, eval, data, or training task | ML Intern operating model first |
| Any task that might update model weights or affect the project training plan | ML Intern operating model, then `hf-post-training`, then the relevant official Hugging Face skill |

## Current Training Boundary

Do not run training jobs that update model weights until these documents and their smoke runners exist, unless the user explicitly asks for scaffold only:

- `Brain Insight Eval v0`
- `Capability Retention Gate v0`
- `Personal Drift Gate + Data Pipeline v0`

The official training skill can be used before those gates only for environment checks, documentation lookup, cost estimation, dataset inspection, eval scaffolds, or non-running training scaffolds.

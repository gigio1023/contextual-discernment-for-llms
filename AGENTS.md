# contextual-discernment-for-llms - Agent Operating Guide

## Project

This repo researches contextual discernment for LLMs: context-dependent judgment under underspecification in long-horizon agentic workflows. The target behavior is identifying decision-relevant context, retrieving missing facts when they can change the decision, maintaining state across intermediate findings, separating factual uncertainty from preference or policy tradeoffs, resisting pseudo-depth and sycophancy, and preserving coding/tool-use/instruction-following capabilities.

The durable project agenda is `docs/research/agentic-contextual-judgment-agenda-v0.md`, and the durable goal prompt is `docs/research/research-goal-prompt-v0.md`. Treat them as the project-level objective for future agent sessions, experiment planning, and paper-ready notes.

Write durable repo documentation in natural English. Notes imported from earlier Korean research should be rewritten into clear English when they are touched.

## Read First

Before doing substantive work, read in this order:

1. `README.md`
2. `docs/session-handoff.md`
3. `docs/research/agentic-contextual-judgment-agenda-v0.md`
4. `docs/evals/agentic-contextual-judgment-benchmark-v0.md`
5. `docs/research/research-goal-prompt-v0.md`
6. `docs/research/persistent-goal-state-v0.md`
7. `docs/research/current-research-state-v0.json`
8. `docs/training/ml-intern-harness-adaptation-v0.md`
9. `docs/research/research-process-review-v0.md`
10. `research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md`
11. Relevant research INDEX files under `research/`

Do not broad-grep the whole repo first. Use INDEX files and `docs/research-map.md`.

## Current Thesis

The project should not start with RL. Strong models can already perform some context-dependent judgment, but the behavior is unstable and insufficiently measured, especially in long-horizon agentic episodes where the model must acquire context, preserve state, and make repeated judgment calls. The immediate path is to quantify where it fails by domain, task type, failure mode, and episode phase; run no-weight baselines and test-time-compute ablations; use mixed quantitative and qualitative evaluation where exact scoring is hard; and only then consider targeted post-training.

Target architecture:

```text
Frozen agentic coding-capable base
+ self-reasoned or web/tool-grounded context expansion
+ structured output / decision scaffold
+ verifier
+ preference reranker or unmerged adapter
+ retention and personal-drift gates
```

## Primary Operating Model

Use `docs/research/agentic-contextual-judgment-agenda-v0.md` and `docs/research/research-goal-prompt-v0.md` as the canonical agenda/goal prompt, and use `docs/training/ml-intern-harness-adaptation-v0.md` as the primary research operating model for this repo.

The ML Intern-inspired model is broader than Hugging Face post-training. The Archora-derived research checks add hypothesis, validation, counterargument, stats, peer-review, and synthesis discipline. Together they govern how agents should turn ideas into LLM-learning research:

1. State a falsifiable hypothesis.
2. Check relevant literature, benchmarks, docs, and working examples.
3. Audit data before assuming schemas, labels, or difficulty.
4. Validate model and runtime assumptions.
5. Run a tiny smoke path.
6. Run one experiment before any batch, sweep, or ablation.
7. Preserve ablation arms, configs, commands, artifacts, metrics, miss analysis, critiques, and decisions.
8. Write results so they can become a future paper section.

Some target tasks are hard to quantify because they involve ethics, philosophy, career decisions, organizational conflicts, and other partly normative decision criteria. Do not force false precision. Use numerical metrics where the row design supports them, and pair them with rubric dimensions, pairwise preferences, manual miss taxonomy, calibration notes, qualitative critique, and reviewer-risk checks.

Code should stay simple. Prefer small deterministic scripts, JSON configs, and behavior-facing checks over broad frameworks or abstraction layers.

## Persistent Goal Mode

For long-running Codex goal work, use the lightweight Ralph-style state packet:

```text
docs/research/current-research-state-v0.json
```

This is not a general autonomous runtime. It records the active bounded research batch, phase, blocker, next decisive artifact, strict gate command, and completion gate. Use it to resume from evidence rather than repeating broad scans or drifting into new scaffolds.

Current default: the active bounded batch is `Agentic Contextual Judgment Benchmark Design v0`. The next decisive artifacts are:

```text
docs/evals/agentic-contextual-judgment-benchmark-v0.md
data/evals/agentic_contextual_judgment_v0/public_synthetic_episode_seed.jsonl
experiments/agentic_contextual_judgment_v0/<run-id>/episode-results.jsonl
```

If the episode seed or run artifact is absent, state the blocker and exact next path; do not add model-selection work, training scripts, or adjacent infrastructure unless the benchmark/run exposes the need. If a new episode run artifact exists, run the strict gate named in the state packet and let the gate result drive the next decision.

## Direct Execution Bias

Do not keep adding adjacent scaffolds when the next useful evidence requires running the actual path. If a task calls for GPU-backed LLM operation testing, run `test.ipynb` on an actual GPU runtime as soon as the minimal prerequisites are present. If the current environment cannot access that GPU runtime, state that blocker directly, record the exact next command or notebook cell, and stop expanding guardrails unless they remove a concrete blocker found by the run.

Use research process to sharpen experiments, not to avoid execution. Prefer one direct smoke run and one clear failure over several speculative validators.

## GPU Runtime Access

GPU access is scarce and opportunistic. The preferred practical path is `test.ipynb` opened in VS Code with a Colab-backed Jupyter/ipykernel connection when the user has connected one. Treat every Colab kernel as new and ephemeral:

- check that the notebook is still connected before relying on it;
- verify the runtime with the notebook diagnostics and CUDA smoke report;
- expect automatic disconnects and lost `/content` state;
- if a run unexpectedly loses GPU or stalls, inspect or reconnect the kernel before changing repo code;
- if using Codex Desktop and the VS Code workflow is available, Computer Use may be used to inspect VS Code and reconnect/select the Colab GPU kernel;
- after reconnecting, rerun setup, diagnostics, CUDA smoke, and the relevant approved notebook path before treating outputs as evidence.

For static micro-studies and one-item smoke paths, a T4-class Colab GPU can be acceptable. For long-context multi-sample agentic episode evaluation, treat T4 as a constrained smoke path; provider-backed inference or A100-class hardware may be required for decision-quality throughput. Record the actual GPU name in runtime artifacts; do not assume the runtime stayed connected across sessions.

## Required Gates Before Training

Do not write or run training code that updates model weights unless the relevant gate documents and smoke runners exist, or the user explicitly asks for a scaffold only.

Required gates:

- `Brain Insight Eval v0`
- `Capability Retention Gate v0`
- `Personal Drift Gate + Data Pipeline v0`

If asked to train before those gates have working runners, state the risk and create the gate/eval scaffold first.

## Contribution Rules

Follow `CONTRIBUTING.md` for commit scope and repository hygiene. Keep changes small, do not mix unrelated milestones, and never commit secrets, private data, checkpoints, model weights, adapters, optimizer states, or generated private datasets.

## Testing Discipline

Use tests sparingly and pragmatically. Prefer concise Detroit-style smoke or integration tests that exercise behavior through public inputs and outputs: deterministic scripts, CLI boundaries, schemas, reports, and data gates.

Do not add tests just to increase coverage. Do not write mock-heavy tests that mostly prove the mock or mirror the implementation. Mocking is allowed only at unavoidable external boundaries such as paid model providers, network APIs, or unavailable GPUs, and the test should still exercise the real repo code through realistic public-synthetic fixtures or temporary files.

Good tests in this repo should be:

- necessary: they protect behavior that could silently corrupt data, scores, gates, reports, privacy boundaries, or experiment decisions;
- small: one clear behavior per test or per small integration path;
- black-box enough: assert outputs and observable artifacts rather than private helper call order;
- cheap: no paid APIs, long training, broad sweeps, or heavyweight fixtures;
- honest: no overbroad claims from narrow smoke checks.

## Python Environment

Use `uv` for Python environments and command execution. Do not document or run repo Python workflows through ad hoc system `python`, `python3`, or `pip` commands.

For lightweight stdlib-only eval scripts, use:

```bash
uv run --no-sync python scripts/evals/<script>.py
```

For full project dependencies, use:

```bash
uv venv --python 3.11
uv sync --extra dev
```

## Evidence Language

Use plain English rather than bracket tags. Keep verified facts, estimates, and recommendations distinct in the prose:

- State sourced facts directly and cite the source where relevant.
- Mark estimates with natural wording such as "roughly," "estimated," or "likely."
- Mark recommendations with natural wording such as "the recommended approach" or "the safer default."
- Date-stamp facts that can drift, for example "as of May 2026."

## Hugging Face / Training Work

For any Hugging Face, TRL, PEFT, Transformers, datasets, SFT, DPO, GRPO, LoRA/QLoRA, vLLM, or evaluation harness work, apply the ML Intern research operating model first:

- `docs/research/research-goal-prompt-v0.md`
- `docs/research/agentic-contextual-judgment-agenda-v0.md`
- `docs/training/ml-intern-harness-adaptation-v0.md`

For research planning, ablation design, miss analysis, critique, and paper-ready notes, use the project research skill:

- `.agents/skills/contextual-discernment-research/SKILL.md`

Then use the project policy skill as the Hugging Face execution guardrail:

- `.agents/skills/hf-post-training/SKILL.md`

Then use the official Hugging Face skills installed under `.agents/skills/` for the specific workflow:

- `hf-cli`
- `huggingface-datasets`
- `huggingface-community-evals`
- `huggingface-llm-trainer`

See `docs/agent-skills.md` for the current skill map and usage order.

LLM operation testing must run through `test.ipynb` on an actual GPU runtime. Do not use local Ollama runs as operation-test or model evidence for this project.

Before relying on library APIs, model support, cloud prices, or version-specific behavior, verify current official docs. Prefer Context7 or official Hugging Face/NVIDIA/PyTorch documentation over memory.

## Data and Privacy

Never commit:

- Hugging Face tokens or API keys
- raw personal data
- private decision traces
- checkpoints, model weights, adapters, optimizer states
- generated datasets containing personal information

Use `data/private/` for local sensitive files. It is gitignored.

## Research Assets

PDFs and public papers under `research/llm-training-recipes/**/00-assets/pdfs/` are intentionally committed as research assets unless the user decides to externalize them later.

## Naming

Use the public project name:

**Contextual Discernment for LLMs**

Avoid over-narrow labels such as career advice, value judgment RL, or personal coach unless discussing historical notes.

## Git

Default branch is `main`.

Prefer small commits by milestone:

1. repo/bootstrap
2. research import
3. eval/data scaffold
4. training scaffold

Do not rewrite history or delete imported research unless the user asks.

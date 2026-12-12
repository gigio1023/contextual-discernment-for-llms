---
date: 2026-05-16
type: harness-adaptation
status: v0
source: "https://github.com/huggingface/ml-intern"
purpose: "Define the ML Intern-inspired research operating model for this repo."
---

# ML Intern Research Operating Model v0

Hugging Face's ML Intern is an agentic ML engineering project that emphasizes research-first implementation, current API verification, dataset inspection, sandbox or smoke testing, HF Jobs execution, and run monitoring. This repo uses that style as the primary operating model for LLM-learning research.

For Contextual Discernment for LLMs, this means the default work loop is not "write a training script." It is "turn an idea into evidence." The loop should produce falsifiable hypotheses, reproducible evals, small experiments, interpretable miss analysis, and paper-ready research notes before any weight update. Because the core target is context-dependent judgment under underspecification in long-horizon agentic workflows, evidence can be mixed: quantitative scores where defensible, plus rubrics, pairwise preferences, manual miss taxonomy, and qualitative critique where exact scoring would be false precision.

Use [hf-post-training](../../.agents/skills/hf-post-training/SKILL.md) only to assess a proposed weight update or review a training configuration. The [tool guide](../agent-skills.md) covers Hub access and public benchmarks.

Weight updates remain blocked until the eval gates and smoke runners are in place.

Read `docs/research/agentic-contextual-judgment-agenda-v0.md`, `docs/evals/agentic-contextual-judgment-benchmark-v0.md`, and `docs/research/research-goal-prompt-v0.md` before using this harness. Those documents state the long-horizon agentic judgment target, the null hypothesis, the ablation arms, and the decision standard. APD-specific notes are prior static-slice evidence, not the current project center.

## Priority

When instructions conflict, use this priority:

1. Repo privacy, safety, and retention constraints.
2. `docs/research/research-goal-prompt-v0.md`.
3. This ML Intern research operating model.
4. Current integrated thesis and eval gate policy.
5. Task-specific tools and library documentation.
6. Convenience, speed, or local implementation preference.

The practical rule is simple: first build the evidence loop, then use HF tools to execute the parts of that loop that need models, datasets, jobs, or training.

## Operating Philosophy

The project should behave like an autonomous research assistant for LLM learning:

- Convert vague ideas into falsifiable hypotheses.
- Search literature and working examples before designing experiments.
- Audit data before trusting labels or formats.
- Prefer small, diagnostic experiments over broad infrastructure.
- Keep every result tied to a config, dataset, command, artifact, metric, and decision.
- Preserve negative results; failed runs are research evidence.
- Write notes so they can later become a paper section, not just a chat transcript.
- Keep code simple enough that the next experimenter can inspect and modify it.

## Research Goal Interpretation

The current research question is not "can we fine-tune a model?" It is:

```text
Where do strong models fail at context-dependent judgment in underspecified long-horizon agentic workflows, how can those failures be measured by domain, task type, failure mode, and episode phase, and which interventions reduce them without damaging existing capabilities?
```

Strong models can already answer many judgment-heavy questions. The first experiment must measure specific gaps before proposing heavier interventions. Compare no-weight arms first, especially A0, A2, and A3, with A1a or A1b added only when context expansion is the variable under test. Treat training as a later intervention that must beat the best no-weight baseline, not as the default path.

## Archora Research Layer

This repo also adopts the useful research disciplines from `archora-skills`:

| Discipline | Required use in this repo |
|------------|---------------------------|
| Synthesis | Read across notes, benchmark gaps, run artifacts, and failure taxonomies before opening a new branch. |
| Hypothesis | State falsifiable claims with measurable variables, controls, thresholds, and refutation conditions. |
| Validation | Turn each claim into an explicit protocol with arms, data, metrics, controls, and decision rules. |
| Stats | Keep quantitative claims honest with effect-size language, uncertainty, and multiple-comparison caution when applicable. |
| Counterargument | Stress-test each proposed claim from methodological, theoretical, and practical angles before scaling. |
| Peer review | Simulate reviewer objections before treating a result as paper-ready. |
| Draft | Write IMRaD-style sections only from recorded evidence, not from project aspiration. |

Use these disciplines to sharpen experiments. Do not add ceremonial sections that do not change a decision.

## What We Adopt

Use the ML Intern pattern as a checklist for any research, dataset, eval, Colab, Hugging Face, or training-adjacent task:

1. Start from evidence, not memory.
2. State the hypothesis and what would falsify it.
3. Inspect the dataset before assuming columns, splits, labels, or difficulty.
4. Validate the model or provider before writing a run config.
5. Run a tiny smoke path before a larger run.
6. Run one experiment before any batch, sweep, or ablation.
7. Preserve the exact command, config, input path, output path, metrics, and decision.
8. Treat failed runs as diagnostic evidence, not as permission to silently change the task.

This is the right default because the Hugging Face stack moves quickly and because this repo is still trying to learn which bottleneck matters: eval quality, no-weight scaffolding, candidate selection, retention routing, or actual model adaptation.

## What We Do Not Copy

Do not copy these ML Intern defaults into this repo:

- Automatic session trace upload.
- Private prompt or tool-call export to a Hub dataset.
- Public dashboard logging for prompts or examples that may contain private data.
- Autonomous long-running training loops before the gates exist.
- Batch HF Jobs before a single small run succeeds.
- Silent dataset, model, sequence-length, or training-method substitution after an error.
- Complex framework code when a small deterministic script or config would prove the point.

This project has stronger privacy boundaries than a general ML engineering agent. Raw personal notes, decision traces, private prompts, provider tokens, checkpoints, adapters, optimizer states, and generated private datasets must stay out of git and out of public artifacts.

## Research-To-Paper Loop

Use this loop for every serious branch:

1. Claim: write the falsifiable hypothesis.
2. Literature: identify relevant papers, benchmarks, recipes, and negative evidence.
3. Data: audit schema, provenance, privacy level, labels, and leakage risk.
4. Baseline: run the smallest no-weight or scaffold baseline that can test the claim.
5. Error analysis: label misses with a compact taxonomy.
6. Decision: continue, revise, expand, or stop.
7. Writeup: record the result as a future paper component: motivation, method, data, metric, result, limitation, next experiment.

The writeup does not need to be polished prose every time, but it must preserve enough evidence that a later paper section can be written without reconstructing the experiment from memory.

## Persistent State Layer

Use the Ralph-lite state packet when work spans sessions:

```text
docs/research/current-research-state-v0.json
```

This is not a separate experiment platform. It is a compact continuation record for the active bounded batch: current phase, blocker, next decisive artifact, strict gate command, and completion gate. It should keep the agent from rereading the whole repo, repeating stale scans, or inventing new scaffolds when the next step is an actual run artifact.

For the current agentic episode benchmark, persistent execution means:

1. recover the state packet,
2. check whether the episode seed and next run artifact exist,
3. run the strict package gate if a run artifact exists,
4. if it does not exist, report the missing seed, runner, runtime, or artifact blocker and stop expanding unrelated guardrails,
5. update the state packet only when phase, blocker, next artifact, or decision changes.

Completion still requires recorded evidence and a next-branch decision. A phase that feels complete is not enough.

When a VS Code notebook is connected to a Colab-backed kernel, treat that as the preferred GPU execution path for `test.ipynb`. Because Colab kernels are temporary and may disconnect without warning, a fresh continuation should verify the kernel, rerun runtime diagnostics and CUDA smoke, and assume `/content` state or installed packages may be gone after reconnecting.

## Ablation Discipline

Use the project arm names consistently:

| Arm | Meaning | Current status |
|-----|---------|----------------|
| A0 | Frozen instruction/coding-capable base model with direct answer | Required baseline |
| A1a | Base plus self-reasoned context expansion | Optional when deeper internal deliberation is under test |
| A1b | Base plus web/tool-grounded context expansion | Optional when missing factual context is under test |
| A2 | Base plus structured judgment scaffold | Required no-weight intervention |
| A3 | Fixed candidates plus verifier-guided selection | Required selection diagnostic |
| A4 | Unmerged contextual-discernment adapter | Blocked until gates and micro-study evidence justify it |
| A5 | Trained preference reranker | Blocked until repeated selection failure is shown |
| A6 | Adapter plus trained reranker | Out of scope for v0 |

Every ablation must keep the compared inputs fixed enough that the result can be interpreted. If candidate answers, prompt budget, external context, web search results, or judge visibility changes between arms, record it as a protocol change rather than treating the result as clean evidence.

Do not compare a trained intervention only to A0. If training is ever justified, compare it to the best no-weight arm.

## Current Small-Unit Loop

Use this loop for the current validation phase:

1. Register the hypothesis in `docs/research/hypothesis-registry-v0.md`.
2. Select a tiny public-synthetic episode set, normally 10 episodes for the first v0 smoke.
3. Audit the episode schema, labels, state events, allowed tools, and expected failure modes.
4. Run no-weight arms first, such as direct baseline, self-context expansion, web/tool-grounded context expansion, structured judgment scaffold, multi-sample generation, and verifier variants.
5. Review misses manually with a compact taxonomy.
6. Decide one of the allowed outcomes: revise episodes, revise source/tool contract, revise scaffold, run a first real episode smoke, expand data for a named failure cluster, or stop the branch.
7. Only after repeated no-weight failure and gate readiness, consider a reranker or unmerged adapter scaffold.

For the immediate project direction, this loop matters more than broad training infrastructure or model selection. The near-term goal is to produce credible small episode experiments that can grow into research, not to launch a training stack early.

The current default loop is the Agentic Contextual Judgment Benchmark Design v0:

```text
10 public-synthetic long-horizon episodes
A0 versus A1a versus A1b versus A2 versus A2-k versus A3
episode state and source/tool capture
manual miss taxonomy
study-readiness gate
one next-branch decision
```

Allowed decisions are episode repair, source/tool contract repair, scaffold repair, a selection-only study, retention-gate work, runtime scale-up, or stopping the branch. This study cannot justify adapter or reranker training by itself.

For judgment-heavy tasks that lack a single objective answer, do not replace research judgment with one noisy aggregate. Preserve the numerical score, the rubric or pairwise decision, the manual failure code, and the critique together.

## Code Simplicity Rule

Prefer the simplest code that preserves reproducibility:

- Use JSON configs for experiment knobs.
- Use deterministic scripts for validation, materialization, scoring, and reports.
- Keep functions small and explicit.
- Avoid plugin-like abstractions until repeated experiments prove they are needed.
- Avoid broad frameworks for a single micro-study.
- Add tests only around behavior that could silently corrupt data, scores, reports, gates, privacy boundaries, or experiment decisions.
- Prefer concise Detroit-style smoke or integration tests through CLI boundaries, public-synthetic fixtures, temporary files, and observable artifacts.
- Avoid mock-heavy tests, private-helper call-order assertions, and broad coverage padding. Mock only unavoidable external boundaries such as paid providers, network APIs, or unavailable GPUs.

If a script becomes hard to explain in one paragraph, split the workflow or delete features before adding more options.

## Preflight Before Any Run

Before running a model, eval, Colab notebook, or HF provider job, record:

- The exact hypothesis being tested.
- The input dataset or eval file.
- The audited schema and split or row count.
- The model, provider, or local endpoint.
- The expected output artifact.
- The stop condition for the run.
- The privacy classification of the inputs and outputs.

For repo Python commands, use `uv`. For stdlib-only deterministic scripts, prefer:

```bash
uv run --no-sync python scripts/evals/<script>.py
```

For Colab, run `test.ipynb` first and classify the resulting runtime report with:

```bash
uv run --no-sync python scripts/training/check_colab_runtime_report.py <report.json>
```

## Dataset Audit Rule

Every dataset or eval batch must be inspected before use. At minimum, check:

- File path or Hub dataset id.
- Config, split, and row count.
- Column names and required fields.
- A few representative rows.
- Label balance or candidate balance where relevant.
- Obvious leakage from gold labels into judge or generation inputs.
- Whether rows are public-synthetic, public-derived, or private.

For a public Hub dataset, list [configurations and splits](https://huggingface.co/docs/dataset-viewer/splits) before choosing a sample. Use the Dataset Viewer [rows endpoint](https://huggingface.co/docs/dataset-viewer/rows) with the exact dataset, config, split, offset and a length of at most 100. Record the observed row indices. Advance the offset by the count received and stop on an empty or repeated page.

If the response indicates `partial: true`, pages are missing or cells are truncated, describe only what was inspected. Verify the affected fields or totals against a pinned source before drawing split-wide conclusions. Even a complete page can be a biased sample. For local JSONL files, use deterministic validation scripts where available.

## Model Validation Rule

Before a real inference or training run, validate:

- The model id or provider endpoint exists.
- License and gated-access status.
- Tokenizer or chat-template behavior when relevant.
- Context length and special-token assumptions.
- Whether the runtime can support the needed precision, quantization, CUDA path, or memory footprint.

If a requested model cannot be used, state the reason and stop for a decision instead of silently replacing it.

## Smoke-First Execution

The first run should be intentionally small:

- 1 to 3 examples for wiring checks.
- 20 examples for the current no-weight micro-study.
- One Colab or provider runtime check before any training scaffold.
- One job before any batch or sweep.

For the current phase, successful smoke execution means the artifact is produced, validated, and manually interpretable. It does not mean the research claim is proven.

## Training Later

When the project eventually reaches training, carry over these ML Intern-style constraints:

- Verify current TRL, Transformers, PEFT, Unsloth, vLLM, and Trackio docs before writing code.
- Validate dataset format for the method: SFT, DPO, GRPO, reward model, or reranker.
- Use a tiny GPU smoke path before a long run when CUDA, bf16/fp16, quantization, model loading, or attention kernels are involved.
- Set trainer logging so loss and eval metrics appear as plain text logs.
- Save durable outputs to the Hub or another explicit destination; cloud job filesystems are ephemeral.
- Use monitoring only for metrics and non-private metadata unless the user explicitly approves more.
- Run one training job successfully before launching ablations.

Training still requires the repo gates:

- `Brain Insight Eval v0`
- `Capability Retention Gate v0`
- `Personal Drift Gate + Data Pipeline v0`

## Required Artifacts Per Micro-Study

Each small validation study should leave:

- A hypothesis entry.
- The config or command used.
- The input dataset path.
- The output artifact path.
- A short score report.
- A short manual miss analysis.
- A decision: continue, revise, expand, or stop.

This keeps the work research-grade without turning the repo into a heavyweight experiment platform too early.

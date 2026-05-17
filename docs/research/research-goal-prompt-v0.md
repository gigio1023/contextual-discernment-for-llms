---
date: 2026-05-17
type: research-goal-prompt
status: v0
purpose: "Define the durable research goal prompt for Contextual Discernment for LLMs."
sources:
  - docs/training/ml-intern-harness-adaptation-v0.md
  - docs/research/ml-intern-direction-review-v0.md
  - docs/research/hypothesis-registry-v0.md
  - docs/research/no-weight-micro-study-v0.md
  - docs/research/persistent-goal-state-v0.md
  - docs/research/current-research-state-v0.json
  - docs/evals/validation-protocol-v0.md
  - /Users/naem1023/git/ml-intern/agent/prompts/system_prompt_v3.yaml
  - /Users/naem1023/git/archora-skills/README.md
  - /Users/naem1023/git/archora-skills/skills/hypothesis/SKILL.md
  - /Users/naem1023/git/archora-skills/skills/validation/SKILL.md
  - /Users/naem1023/git/archora-skills/skills/counterargument/SKILL.md
  - /Users/naem1023/git/archora-skills/skills/stats/SKILL.md
  - /Users/naem1023/git/archora-skills/skills/peer-review/SKILL.md
---

# Research Goal Prompt v0

## Canonical Goal

Use this goal prompt for future agent sessions, experiment planning, and research notes:

```text
Research whether LLMs can be made better at context-dependent judgment in underspecified, open-ended decision tasks: identifying decision-relevant context, retrieving missing facts when they matter, separating factual uncertainty from preference or policy tradeoffs, comparing competing frames, rejecting fluent but non-operational pseudo-depth, challenging weak premises without becoming reflexively contrarian, and preserving coding, tool-use, and instruction-following capability.

The central question is not whether strong models can sometimes do this. They already can. The research question is where they fail, how those failures can be measured by domain, task type, and failure mode, and which interventions measurably reduce the failures without false precision or capability loss.

Proceed as professional LLM-learning research. Start with literature and benchmark anchors, then run small falsifiable studies before scaling. Prefer no-weight baselines, ablation experiments, manual miss analysis, and retention gates before any weight update. Every claim must map to a hypothesis, domain/task slice, dataset or eval version, intervention arm, metric or rubric, artifact, critique, and decision.

The first concrete objective is not to train. It is to complete a paper-shaped evidence loop for Anti-Pseudo-Depth v0 as one measurable slice of context-dependent decision failure: A0 direct answer versus A2 structured output / decision scaffold versus A3 verifier-guided selection on a small public-synthetic seed, followed by manual error taxonomy, study readiness, critique, and a decision about whether to repair items, improve scaffolding, study selection, strengthen retention gates, or stop the branch.

Prefer simple deterministic scripts, JSON configs, uv-based Python commands, minimal Detroit-style tests, and clear research notes over broad infrastructure. Some target tasks cannot be reduced honestly to one numerical score. Use quantitative metrics where row design supports them, and combine them with pairwise preferences, rubric dimensions, manual miss taxonomy, calibration notes, qualitative critique, and reviewer-style validity checks.

Run persistent goal work in a Ralph-lite research mode: keep one bounded evidence batch active, store the current phase/blocker/next decisive artifact in `docs/research/current-research-state-v0.json`, and treat completion as an evidence-package gate rather than as a natural-language "done" signal. If the next evidence requires an actual GPU/model runtime, prefer `test.ipynb` in VS Code connected to a Colab-backed Jupyter kernel when available; Colab kernels are ephemeral and may auto-disconnect, so verify the active kernel, rerun runtime diagnostics and CUDA smoke after reconnecting, and record the real GPU name. If the current environment cannot operate or reconnect that runtime, state the blocker and exact next artifact path instead of adding adjacent scaffolds.
```

## Research Background

Modern LLMs often perform well when the target behavior has executable or verifiable feedback: code tests, math answers, tool calls, structured extraction, and instruction compliance. They also often give reasonable answers to judgment-heavy questions. The weaker and less clearly measured behavior appears when the user asks for a defensible answer under incomplete context, partial norms, delayed outcomes, and sparse ground truth:

- recognizing which variable should decide an ambiguous case,
- deciding which missing context is worth researching before answering,
- distinguishing useful framing from ornamental analysis,
- asking for missing information only when it changes the decision,
- separating factual uncertainty from value tradeoffs,
- resisting user pressure without turning into blanket disagreement,
- producing an action-guiding recommendation when the evidence is imperfect,
- staying operational when the task is coding, tool use, or specification following,
- avoiding personal-data drift when prior notes or long-term user records are available.

Representative domains include ethics, philosophy, career decisions, organizational conflict, company or role evaluation, personal strategy, product and technical tradeoffs, and other cases where a single objective answer may not exist or may require context that is not initially provided.

The project's original motivation can be stated as a research problem:

```text
Build the smallest credible benchmark and experimental loop for context-dependent judgment in underspecified decision tasks. Do not try to prove that models can sometimes answer these questions; assume they can. Instead, quantify where they fail, identify the failure mode, test whether self-reasoning, web/tool-grounded context expansion, structured output scaffolds, or verifier-guided selection reduce the failure, and only then consider targeted preference data, preference reranking, scaffold distillation, or unmerged adapters.
```

## Null Hypothesis

Use a conservative null hypothesis:

```text
A strong frozen instruction/coding-capable model with self-reasoned context expansion, optional web/tool-grounded context expansion, a structured output / decision scaffold, and verifier-guided selection is sufficient. Weight updates are unnecessary, add noise, or harm retention.
```

Any adapter, trained reranker, or process-reward method must beat the best no-weight baseline while passing capability-retention and personal-drift gates.

## Current Research Unit

The current unit of research is intentionally small:

```text
Anti-Pseudo-Depth Micro-Study v0
20 public-synthetic items
A0 versus A2 versus A3
manual miss taxonomy
study-readiness gate
one decision about the next branch
```

This unit can support only narrow decisions:

- repair eval items,
- repair the no-weight scaffold,
- run a larger selection-only candidate-pool study,
- strengthen retention mode-routing checks,
- stop or reframe the branch.

It cannot justify adapter training, large preference-data production, or model-improvement claims.

## Persistent Goal State

Use `docs/research/persistent-goal-state-v0.md` and `docs/research/current-research-state-v0.json` as the lightweight continuation layer for long-running Codex goal work.

The state packet exists to prevent two opposite failures:

- stopping early because one phase or document looks complete,
- expanding endlessly into new scaffolds when the next useful evidence is a bounded run artifact.

For the current phase, the next decisive artifact is:

```text
experiments/no_weight_baseline_v0/<run-id>/evidence-package.json
```

If that artifact is absent, do not infer that the evidence loop is complete. If it is present, inspect it and run the strict evidence-package gate before making any next-branch claim.

## Experimental Spine

All substantial work should preserve the same spine:

1. State the falsifiable hypothesis and what would refute it.
2. Anchor the question in relevant literature, benchmarks, and known gaps.
3. Audit the dataset before assuming labels, difficulty, or format.
4. Validate model, provider, and runtime assumptions before running inference or training.
5. Run a tiny smoke path.
6. Run one experiment before any batch, sweep, or ablation expansion.
7. Compare arms with fixed inputs, hidden labels, and item-level results.
8. Label misses manually with one primary failure code.
9. Run critique: methodological, theoretical, practical, statistical where applicable, and reviewer-style objections.
10. Record the command, config, artifact path, metrics, miss analysis, limitation, and decision.
11. Write results so they can become Methods, Results, Limitations, or Future Work in a paper.

## Measurement Standard

Do not treat hard-to-quantify judgment tasks as if they were exact-answer math problems. Evaluation should be explicit about what kind of evidence each row supports.

Use these evidence types together:

- deterministic checks for schema, leakage, prompt contract, and artifact completeness,
- quantitative metrics where labels are defensible, such as pseudo-depth selection rate or unsupported-claim rate,
- rubric dimensions for frame quality, evidence discipline, tradeoff clarity, action usefulness, calibration, and premise challenge,
- pairwise preferences when one answer is more defensible than another but no single final answer is uniquely correct,
- manual miss taxonomy to name the failure that should drive the next edit,
- qualitative critique to surface construct validity, judge noise, domain coverage, and false-precision risks.

Every score should answer a local question: which domain, task type, or failure mode improved, and which claim remains unsupported?

## Ablation Discipline

Use the existing arm names consistently:

| Arm | Meaning | Role now |
|-----|---------|----------|
| A0 | Frozen base instruction/coding model with direct answer | Required baseline |
| A1a | Self-reasoned context expansion without external tools | Optional when deeper internal deliberation is under test |
| A1b | Web/tool-grounded context expansion, including LLM-directed web search or document lookup | Optional when missing factual context is under test |
| A2 | Structured output / decision scaffold over available context | Required no-weight intervention |
| A3 | Multi-candidate generation plus verifier-guided selection | Required selection check |
| A4 | Unmerged contextual-discernment adapter | Blocked until gates and micro-study evidence justify it |
| A5 | Trained preference reranker | Blocked until selection failure is shown repeatedly |
| A6 | Adapter plus trained reranker | Out of scope for v0 |

Do not compare a trained intervention only against A0. If training is ever reached, compare it against the best no-weight arm.

## ML Intern Layer

Adopt ML Intern as the engineering harness:

- start from literature and working examples instead of memory,
- verify current APIs and dataset formats before implementation,
- inspect data before writing training or eval code,
- smoke test the exact runtime path,
- run one job before any batch,
- preserve run artifacts and logs,
- avoid silent model, dataset, method, or sequence-length substitution,
- keep cloud, Hub, and trace behavior privacy-aware.

For this repo, the ML Intern style is not a mandate to train. It is a mandate to make each step empirical, reproducible, and inspectable.

## Archora Research Layer

Adopt the useful research disciplines from `archora-skills` as a thinking layer:

| Discipline | How this repo uses it |
|------------|-----------------------|
| Synthesis | Read across notes, evals, training constraints, and benchmark gaps before proposing a new branch. |
| Hypothesis | Convert broad ideas into falsifiable claims with variables, metrics, controls, thresholds, and refutation conditions. |
| Validation | Turn each hypothesis into a concrete protocol with arms, sample size rationale, controls, and expected outcomes. |
| Stats | Check whether quantitative claims need confidence intervals, effect sizes, multiple-comparison handling, or a weaker claim. |
| Counterargument | Stress-test claims from methodological, theoretical, and practical angles before scaling or writing. |
| Peer review | Simulate reviewer objections before treating a result as paper-ready. |
| Draft | Use only after evidence exists; draft IMRaD-style sections from recorded artifacts, not from aspiration. |

This layer should make the research stricter, not more verbose.

## Decision Standard

A result is useful only if it changes the next action. Each study must end with one of these decisions:

- revise item construction,
- revise scaffold or verifier prompt,
- run a second micro-study,
- expand a benchmark,
- prepare a selection-only candidate-pool study,
- strengthen a retention or drift gate,
- stop the branch,
- only later, prepare a training scaffold.

No study should end with "collect more data" unless the miss analysis identifies exactly which failure bucket the new data will test.

## Testing Standard

Testing supports research reliability; it is not a coverage contest.

Use tests only when they protect behavior that could silently corrupt data, scores, reports, gates, privacy boundaries, or experiment decisions. Prefer Detroit-style smoke and integration tests that exercise real repo behavior through public inputs and observable outputs.

Good tests use public-synthetic fixtures, temporary files, CLI/script boundaries, and artifact assertions. Avoid tests that inspect private helper call order, duplicate the implementation, or pass mainly because mocks were configured to pass. Mock only unavoidable external boundaries such as paid model providers, network APIs, or unavailable GPUs.

## Scope Boundaries

This project is not:

- a generic personal coach,
- a career-advice model,
- a generic "value judgment RL" project,
- a raw pretrained base-model training project,
- a preference-data factory,
- a reason to merge adapters into a strong base model,
- a reason to treat personal notes as ground truth.

The project is a professional research program for a narrow but expandable question: how to measure and improve context-dependent judgment in underspecified decision tasks without sacrificing capabilities that already work.

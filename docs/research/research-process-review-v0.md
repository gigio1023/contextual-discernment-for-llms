---
date: 2026-05-17
type: research-process-review
status: v0
purpose: "Review the current research process after adopting the revised goal prompt, ML Intern harness, and Archora-style research checks."
sources:
  - docs/research/research-goal-prompt-v0.md
  - docs/training/ml-intern-harness-adaptation-v0.md
  - docs/research/ml-intern-direction-review-v0.md
  - docs/research/hypothesis-registry-v0.md
  - docs/research/no-weight-micro-study-v0.md
  - docs/evals/validation-protocol-v0.md
  - docs/evals/benchmark-landscape-and-custom-evals.md
  - /Users/naem1023/git/ml-intern/agent/prompts/system_prompt_v3.yaml
  - /Users/naem1023/git/archora-skills/README.md
---

# Research Process Review v0

## Verdict

The project has the right high-level direction, but the operating center should be clearer:

```text
Do not optimize for training readiness yet.
Optimize for one small, falsifiable, ablation-driven evidence loop that can become a paper section.
```

The revised goal is now:

```text
Measure and improve context-sensitive value judgment: identify where strong models fail on high-context, under-specified, and partly normative questions; quantify those failures where possible; preserve qualitative evidence where exact scoring would be false precision; and test which interventions reduce the failures without damaging retained capabilities.
```

This framing is stronger than "value judgment RL" and also safer than "latent ability" because it separates four questions that were previously entangled:

1. Measurement: can we build evals that distinguish useful judgment from polished pseudo-depth?
2. Diagnosis: which domain, task type, and failure mode is weak?
3. No-weight improvement: do self-reasoning, web/tool-grounded context expansion, structured scaffolds, or verifier selection reduce the weakness?
4. Adaptation: if no-weight methods fail repeatedly, can targeted data or training improve the behavior safely?

The immediate phase covers the first three questions only. Adaptation remains blocked until no-weight evidence identifies a repeated bottleneck.

## What Is Already Strong

The repo already has the ingredients of a credible research program:

- a conservative integrated thesis that blocks RL-first work,
- a model-basis policy that starts from a frozen instruction/coding-capable model,
- public-synthetic eval seeds,
- eval taxonomy and quality checks,
- no-weight baseline config and runner scaffolds,
- candidate-pool and preference-workplan scaffolds,
- Colab runtime diagnostics,
- data privacy and personal-drift boundaries,
- a clear preference for `uv`, deterministic scripts, and small configs.

The main value of this structure is that it can produce reproducible evidence before any model weights change.

## Main Process Risks

### High: Infrastructure Can Displace Evidence

The repo has many useful scaffolds, but adding more scripts or dataset workplans can create a false sense of progress. Under the revised goal, the next milestone is not another scaffold. It is a completed micro-study with manual miss analysis and a decision.

Required correction:

```text
Run the small loop, then let the misses choose the next artifact.
```

### High: Training Can Hide the Real Question

Training too early would confound measurement, diagnosis, and adaptation. If A2 or A3 already improves performance, the bottleneck may be scaffold structure or candidate selection rather than model weights. If A2 and A3 fail because labels are weak, training would only learn noise. If A3 succeeds only in selection, a reranker study may be justified later, but not before fixed-candidate evidence exists.

Required correction:

```text
No adapter or trained reranker until no-weight arms have identified a repeated bottleneck.
```

### Medium: Dataset Growth Can Become a Goal by Itself

The project has future numbers such as 100, 300, 500, or 5K rows. These are useful planning scales, not current objectives. A larger dataset is justified only when the manual miss taxonomy names the failure bucket it will test.

Required correction:

```text
Expand rows only for an identified failure mode.
```

### Medium: "Insight" Needs Operational Metrics

The old framing could drift toward elegant analysis. The revised framing should keep operational metrics in view:

- decision hinge identification,
- action-changing usefulness,
- pseudo-depth rejection,
- grounded uncertainty,
- false validation and false challenge balance,
- 1-to-0 retention regressions.

Required correction:

```text
Do not reward sophistication unless it improves the decision under the evidence.
```

### Medium: False Precision Can Hide Judgment Quality

Many target tasks involve ethics, philosophy, career decisions, organizational conflicts, or personal strategy. A single numerical score can be useful for a narrow slice, but it can also imply a level of objectivity the row does not support.

Required correction:

```text
Pair quantitative metrics with rubric dimensions, pairwise preferences, manual failure codes, and critique. State what the score measures and what it cannot measure.
```

### Medium: Critique Must Happen Before Scaling

The repo has hypothesis and validation docs, but every study needs a deliberate critique pass. Archora-style counterargument, stats, and peer-review checks should be used before treating a result as evidence for scaling.

Required correction:

```text
Every completed study needs a short methodological, theoretical, practical, and statistical-risk review.
```

## Revised Operating Loop

Use this loop for the next phase:

1. Read `docs/research/research-goal-prompt-v0.md`.
2. Read `docs/research/current-research-state-v0.json` to recover the active bounded batch, phase, blocker, and next decisive artifact.
3. Choose one registered hypothesis.
4. Confirm the literature anchor and adjacent benchmark gap.
5. Audit the item set.
6. Validate the model/provider/runtime.
7. Run A0, A2, and A3 on the same 20 public-synthetic items.
8. Score item-level outcomes.
9. Manually label misses with the taxonomy.
10. Run critique and reviewer-risk checks.
11. Write a study record.
12. Decide exactly one next action and update the state packet if the decision changes the active branch.

This is the current research loop. It is intentionally smaller than a full training project.

The state packet is a guard against open-ended Ralph-mode drift. If it says the next decisive artifact is missing, the correct action is to obtain or inspect that artifact, not to add another adjacent validator or dataset plan.

## Immediate Experiment

The next useful experiment remains:

```text
Anti-Pseudo-Depth Micro-Study v0
```

Required preflight:

```bash
uv run --no-sync python scripts/evals/check_eval_seed_quality.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --task-family anti_pseudo_depth \
  --min-items 20 \
  --min-failure-types 8 \
  --min-domains 8

uv run --no-sync python scripts/evals/check_eval_failure_taxonomy.py \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
```

Then run either a mock smoke path or the HTTP preflight for the no-weight baseline config. The study is not usable until the manual review fields are filled and the study-readiness check passes.

## What Counts As Progress

Progress is not row count, number of scripts, or training readiness. Progress is one of:

- a clearer hypothesis,
- a cleaner eval item,
- a stronger control,
- a reproduced baseline,
- a labeled miss cluster,
- a falsified branch,
- a decision that changes the next experiment,
- a paper-ready result paragraph.

## Current Decision Policy

After the first micro-study:

| Evidence | Decision |
|----------|----------|
| Weak labels or weak candidates dominate | Repair items before adding models or rows. |
| A2 beats A0 and A3 adds little | Improve no-weight scaffolding and run a second micro-study. |
| A3 beats A2 on repeated selection failures | Build a larger selection-only candidate-pool study. |
| Retention or mode-routing failures appear | Pause target optimization and strengthen retention gates. |
| No stable pattern appears | Reassess the hypothesis and item construction. |

No result from the first 20-item study should directly trigger adapter or reranker training.

## Research Bar

A professional result in this repo should be able to answer:

- What exact hypothesis was tested?
- What would have falsified it?
- What model and arms were compared?
- What data was used and how was it audited?
- What metrics and item-level results were produced?
- What failed?
- What critique remains unresolved?
- What is the next experiment, and why?

If a note cannot answer these questions, it should be treated as planning material rather than research evidence.

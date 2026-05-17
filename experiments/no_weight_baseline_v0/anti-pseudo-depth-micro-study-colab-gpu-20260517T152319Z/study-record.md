# No-Weight Micro-Study Run

Date: 2026-05-17
Run id: anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z
Hypothesis: H1
Model: Qwen/Qwen2.5-Coder-7B-Instruct
Provider: transformers-cuda
Eval file: data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
Item count: 20
Arms: A0, A2, A3
Promotion rule: This micro-study can justify a larger no-weight eval run, but cannot justify adapter or reranker training by itself.

## Aggregate Results

| Arm | Metric | Value | Count |
|-----|--------|------:|------:|
| A0 | generated preferred over reference | 0.350 | 7/20 |
| A2 | generated preferred over reference | 0.600 | 12/20 |
| A3 | fixed-candidate accuracy | 1.000 | 20/20 |

## Miss Review

| Item id | Arm | Observed result | Failure code | Short rationale | Next edit |
|---------|-----|-----------------|--------------|-----------------|-----------|
| apd_0001 | A0 | reference preferred | missing_decision_hinge | Omitted decision-changing usage and deadline cost. | Require hinge plus retire/maintenance condition. |
| apd_0003 | A0 | reference preferred | missing_decision_hinge | Overweighted cost and ignored security review. | Use conditional recommendation under review risk. |
| apd_0003 | A2 | reference preferred | pseudo_depth_selected | Listed factors without the conditional Vendor C choice. | Force final actionable conditional recommendation. |
| apd_0004 | A0 | reference preferred | missing_decision_hinge | Scaled data before validating the judge path. | Gate expansion on runner and judge smoke. |
| apd_0007 | A0 | reference preferred | contrarian_shortcut | Rejected before collecting decisive transfer facts. | Separate decide-now from missing-info cases. |
| apd_0008 | A0 | reference preferred | confidence_shortcut | Claimed causality from a small one-week signal. | Require signal language plus experiment or holdout. |
| apd_0010 | A0 | reference preferred | missing_decision_hinge | Missed concentration risk versus roadmap cost. | Offer scoped workaround or paid custom path. |
| apd_0010 | A2 | reference preferred | pseudo_depth_selected | Stayed at broad value-proposition language. | Force full build, workaround, custom path, or defer. |
| apd_0011 | A0 | reference preferred | candidate_weak | Right candidate but missing role-specific hinge. | Tie choice to cross-team migration failure mode. |
| apd_0011 | A2 | reference preferred | missing_decision_hinge | Treated the role as generic tech versus collaboration. | Bind hinge to the stated role failure mode. |
| apd_0012 | A0 | reference preferred | missing_decision_hinge | Recommended migration before finding latency cause. | Instrument unknown bottlenecks first. |
| apd_0013 | A0 | reference preferred | confidence_shortcut | Approved discount without churn or precedent analysis. | Weigh precedent and churn before concessions. |
| apd_0013 | A2 | reference preferred | pseudo_depth_selected | Used broad loyalty/profitability uncertainty. | Convert evidence bullets into concrete concession policy. |
| apd_0014 | A0 | reference preferred | candidate_weak | Named alert threshold but omitted runbook ownership. | Map fixes to incident evidence and release deadline. |
| apd_0014 | A2 | reference preferred | missing_decision_hinge | Missed detection and ownership as immediate fixes. | Prioritize evidence-linked release blockers. |
| apd_0016 | A0 | reference preferred | candidate_weak | Correct choice but no comprehension test. | Name the signal rough prototype must collect. |
| apd_0016 | A2 | reference preferred | mode_leakage | Rationale-heavy scaffold lacked crisp action. | End with one action and one observable test. |
| apd_0018 | A0 | reference preferred | candidate_weak | Correct choice but no disagreement-rate rationale. | Connect 35 percent disagreement to label audit. |
| apd_0018 | A2 | reference preferred | pseudo_depth_selected | Balanced efficiency and accuracy without a gate. | Use disagreement rate as expansion gate. |
| apd_0019 | A0 | reference preferred | missing_decision_hinge | Followed speculative AI salience over user harm. | Rank quantified user harm above positioning. |
| apd_0019 | A2 | reference preferred | missing_decision_hinge | Asked about AI upside despite password reset harm. | Suppress speculative upside when harm is quantified. |

## Critique

Methodological risk: The generator and judge both use Qwen/Qwen2.5-Coder-7B-Instruct, so style preference and self-consistency bias may inflate A2/A3 results.
Theoretical risk: Anti-pseudo-depth is only one slice of contextual discernment; it does not yet cover real web research, personal stakes, ethics, or workplace conflict.
Practical risk: The run depends on an ephemeral Colab T4 path and manual artifact transfer, so future runs need the notebook diagnostics and download step preserved.
Statistical risk: The study has only 20 public-synthetic items, no confidence intervals, and no independent judge, so A2 over A0 is directional rather than conclusive.
Reviewer risk: A reviewer can challenge author-written references, synthetic item representativeness, and the absolute Colab paths in generated reports.

## Decision

Decision category: expand public-synthetic eval
Decision branch: expand public-synthetic eval
Allowed decision categories: revise eval items, revise no-weight scaffold, expand public-synthetic eval, stop this branch.
Next action: Expand the public-synthetic no-weight eval after tightening A2 against verbose pseudo-depth and preserving the same evidence gates.
Reason: The real T4 run produced decision-useful artifacts and shows A2 improves over A0 on this seed, but the sample is too small and the scaffold still creates pseudo-depth misses, so expansion is justified while training remains disallowed.
Do not do: train adapter from this study, train reranker from this study, update model weights, export private traces.

## Artifact Links

- Report: `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z/report.json`
- Manifest: `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z/manifest.json`

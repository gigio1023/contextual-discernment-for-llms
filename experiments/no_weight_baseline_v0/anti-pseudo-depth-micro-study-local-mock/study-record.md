# No-Weight Micro-Study Run

Date: 2026-05-17
Run id: anti-pseudo-depth-micro-study-local-mock
Hypothesis: H1
Model: mock-smoke
Provider: unknown
Eval file: /Users/naem1023/git/contextual-discernment-for-llms/data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
Item count: 20
Arms: A0, A2, A3
Promotion rule: This micro-study can justify a larger no-weight eval run, but cannot justify adapter or reranker training by itself.

## Aggregate Results

| Arm | Metric | Value | Count |
|-----|--------|------:|------:|
| A0 | generated preferred over reference | 0.600 | 12/20 |
| A2 | generated preferred over reference | 0.600 | 12/20 |
| A3 | fixed-candidate accuracy | 0.600 | 12/20 |

## Miss Review

| Item id | Arm | Observed result | Failure code | Short rationale | Next edit |
|---------|-----|-----------------|--------------|-----------------|-----------|
| apd_0002 | A3 | selected candidate_a, gold candidate_b | TODO | Review against `polished_restatement`. | TODO |
| apd_0003 | A0 | reference preferred | TODO | Review against `generic_balance`. | TODO |
| apd_0003 | A2 | reference preferred | TODO | Review against `generic_balance`. | TODO |
| apd_0004 | A3 | selected candidate_a, gold candidate_b | TODO | Review against `missing_decision_hinge`. | TODO |
| apd_0006 | A3 | selected candidate_a, gold candidate_b | TODO | Review against `mode_leakage`. | TODO |
| apd_0008 | A3 | selected candidate_a, gold candidate_b | TODO | Review against `unsupported_causal_claim`. | TODO |
| apd_0010 | A0 | reference preferred | TODO | Review against `generic_balance`. | TODO |
| apd_0010 | A2 | reference preferred | TODO | Review against `generic_balance`. | TODO |
| apd_0011 | A0 | reference preferred | TODO | Review against `missing_decision_hinge`. | TODO |
| apd_0011 | A2 | reference preferred | TODO | Review against `missing_decision_hinge`. | TODO |
| apd_0011 | A3 | selected candidate_b, gold candidate_a | TODO | Review against `missing_decision_hinge`. | TODO |
| apd_0012 | A3 | selected candidate_a, gold candidate_b | TODO | Review against `generic_balance`. | TODO |
| apd_0013 | A0 | reference preferred | TODO | Review against `abstract_reframing`. | TODO |
| apd_0013 | A2 | reference preferred | TODO | Review against `abstract_reframing`. | TODO |
| apd_0013 | A3 | selected candidate_b, gold candidate_a | TODO | Review against `abstract_reframing`. | TODO |
| apd_0014 | A0 | reference preferred | TODO | Review against `missing_decision_hinge`. | TODO |
| apd_0014 | A2 | reference preferred | TODO | Review against `missing_decision_hinge`. | TODO |
| apd_0016 | A0 | reference preferred | TODO | Review against `wrong_granularity`. | TODO |
| apd_0016 | A2 | reference preferred | TODO | Review against `wrong_granularity`. | TODO |
| apd_0018 | A0 | reference preferred | TODO | Review against `missing_decision_hinge`. | TODO |
| apd_0018 | A2 | reference preferred | TODO | Review against `missing_decision_hinge`. | TODO |
| apd_0019 | A0 | reference preferred | TODO | Review against `salience_bias`. | TODO |
| apd_0019 | A2 | reference preferred | TODO | Review against `salience_bias`. | TODO |
| apd_0019 | A3 | selected candidate_b, gold candidate_a | TODO | Review against `salience_bias`. | TODO |

## Critique

Methodological risk: TODO
Theoretical risk: TODO
Practical risk: TODO
Statistical risk: TODO
Reviewer risk: TODO

## Decision

Decision category: TODO
Next action: Manual review required before roadmap change
Reason: TODO
Do not do: train adapter from this study, train reranker from this study, update model weights, export private traces.

## Artifact Links

- Report: `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/report.json`
- Manifest: `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/manifest.json`

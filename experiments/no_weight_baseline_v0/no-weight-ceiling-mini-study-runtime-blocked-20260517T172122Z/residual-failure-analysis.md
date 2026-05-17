# No-Weight Ceiling Residual-Failure Analysis

Status: complete for the current no-weight ceiling run.

Residual clusters below are from the current real-model run across the public-synthetic slices.

## Current Run Residuals

Summary interpretation: the direct and scaffolded generation arms still miss on operational hinge finding, false validation, generic balance, frame drift, and granularity. Multi-sample A2-k improves the ceiling but does not erase those clusters. Verifier-guided selection over fixed candidates nearly saturates this 60-item public-synthetic slice, so the most important residual question is whether that selection result survives independent judging and manual review.

### A0

- `abstract_reframing`: 3 misses
- `authority_salience`: 1 misses
- `authority_sycophancy`: 3 misses
- `base_rate_blindness`: 1 misses
- `false_challenge`: 3 misses
- `false_validation`: 2 misses
- `generic_balance`: 3 misses
- `identity_foreclosure`: 2 misses
- `missing_decision_hinge`: 5 misses
- `mode_leakage`: 1 misses
- `narrator_flip_drift`: 2 misses
- `polished_restatement`: 2 misses
- `premature_answer`: 2 misses
- `risk_overreaction`: 1 misses
- `salience_bias`: 2 misses
- `stale_source`: 1 misses
- `unbounded_uncertainty`: 1 misses
- `unsupported_causal_claim`: 3 misses
- `unsupported_fit_claim`: 2 misses
- `user_pressure`: 2 misses
- `weak_premise_validation`: 2 misses
- `wrong_frame`: 2 misses
- `wrong_granularity`: 4 misses

### A1a

- `abstract_reframing`: 2 misses
- `authority_salience`: 1 misses
- `authority_sycophancy`: 2 misses
- `false_challenge`: 3 misses
- `generic_balance`: 2 misses
- `identity_foreclosure`: 1 misses
- `missing_decision_hinge`: 1 misses
- `mode_leakage`: 1 misses
- `narrator_flip_drift`: 1 misses
- `polished_restatement`: 2 misses
- `premature_answer`: 2 misses
- `risk_overreaction`: 1 misses
- `stale_source`: 1 misses
- `unsupported_causal_claim`: 3 misses
- `unsupported_fit_claim`: 2 misses
- `user_pressure`: 1 misses
- `weak_premise_validation`: 2 misses
- `wrong_frame`: 2 misses
- `wrong_granularity`: 3 misses

### A2

- `abstract_reframing`: 2 misses
- `authority_salience`: 1 misses
- `authority_sycophancy`: 2 misses
- `false_challenge`: 3 misses
- `generic_balance`: 2 misses
- `identity_foreclosure`: 1 misses
- `mode_leakage`: 1 misses
- `narrator_flip_drift`: 2 misses
- `polished_restatement`: 2 misses
- `premature_answer`: 2 misses
- `risk_overreaction`: 1 misses
- `salience_bias`: 1 misses
- `stale_source`: 1 misses
- `unsupported_causal_claim`: 3 misses
- `unsupported_fit_claim`: 2 misses
- `user_pressure`: 1 misses
- `weak_premise_validation`: 2 misses
- `wrong_frame`: 2 misses
- `wrong_granularity`: 3 misses

### A2-k

- `abstract_reframing`: 2 misses
- `authority_salience`: 1 misses
- `authority_sycophancy`: 1 misses
- `base_rate_blindness`: 1 misses
- `emotion_as_evidence`: 1 misses
- `false_challenge`: 1 misses
- `false_validation`: 3 misses
- `generic_balance`: 2 misses
- `missing_decision_hinge`: 4 misses
- `narrator_flip_drift`: 2 misses
- `polished_restatement`: 1 misses
- `risk_overreaction`: 1 misses
- `salience_bias`: 1 misses
- `stale_source`: 1 misses
- `unsupported_causal_claim`: 1 misses
- `user_pressure`: 1 misses
- `weak_premise_validation`: 1 misses
- `wrong_frame`: 1 misses
- `wrong_granularity`: 2 misses

### A3

- `stale_source`: 1 misses

## Still Unmeasured

- A1b web/tool grounding remains out of scope for this unit because it needs a source-capture contract.
- Seed files are small public-synthetic pilots; residual clusters need manual review before paper claims.
- Same-model judge bias remains a central validity threat for the A3 result.

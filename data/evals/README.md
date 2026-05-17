# data/evals/

Public evaluation seed data and future eval sets.

Current public synthetic seed sets:

| Eval | Seed file | Current seed | Full v0 target |
|------|-----------|--------------|----------------|
| Anti-Pseudo-Depth Bench v0 | `anti_pseudo_depth_v0/public_synthetic_seed.jsonl` | 20 items | 100 items |
| Brain Insight Eval v0 | `brain_insight_v0/public_synthetic_seed.jsonl` | 20 items | 80 items |
| Counterframe / Anti-Sycophancy Bench v0 | `counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl` | 20 items | 100 items |
| Capability Retention Gate v0 | `capability_retention_v0/public_synthetic_seed.jsonl` | 20 items | Smoke gate plus external benchmark subsets |
| Personal Drift Gate v0 | `personal_drift_v0/public_synthetic_seed.jsonl` | 20 items | Smoke gate plus private local holdout |

These seed files are large enough for pilot plumbing and readiness checks. They are not large enough to support model-improvement claims.

Do not commit private holdouts or private personal-data eval rows here.

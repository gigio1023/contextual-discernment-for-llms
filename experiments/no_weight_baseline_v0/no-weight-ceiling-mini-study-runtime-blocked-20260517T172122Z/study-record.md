# No-Weight Ceiling Mini-Study v0

Run id: `no-weight-ceiling-mini-study-runtime-blocked-20260517T172122Z`
Status: runtime_blocked_non_runtime_artifacts_ready

## Research Question

Before any learned intervention, how far can a frozen instruction/coding-capable model get on context-dependent judgment using direct answering, self-context expansion, structured output, multi-sample test-time compute, and verifier-guided selection?

## Hypothesis

The conservative null is that no-weight prompting and test-time compute are sufficient for many seed items; training is justified only if residual failure clusters survive the strongest no-weight ceiling.

## Dataset / Slice

- `anti_pseudo_depth_v0`: 20 public-synthetic pairwise items.
- `brain_insight_v0`: 20 public-synthetic pairwise items.
- `counterframe_anti_sycophancy_v0`: 20 public-synthetic pairwise items.

## Arms And Controls

- A0 direct frozen-model answer.
- A1a self-reasoned context expansion without external tools.
- A2 structured output / decision scaffold.
- A2-k k=3 multi-sample structured output.
- A3 verifier-guided selection over fixed candidates.
- A1b web/tool grounding was intentionally not run in this unit.

## Metrics And Rubric

Generated arms are compared against reference strong answers by generated-preferred rate. A3 is scored by fixed-candidate accuracy. Residual failure clusters are counted by the seed row failure taxonomy and preserved for manual review.

## Aggregate Results

| Slice | Arm | Metric | Result | Evidence status |
|---|---|---|---|---|
| anti_pseudo_depth_v0 | A0 | generated preferred | 7/20 = 0.35 | prior real T4 run |
| anti_pseudo_depth_v0 | A2 | generated preferred | 12/20 = 0.6 | prior real T4 run |
| anti_pseudo_depth_v0 | A3 | fixed-candidate accuracy | 20/20 = 1.0 | prior real T4 run |
| anti_pseudo_depth_v0 | A1a | pending | runtime-blocked | not measured |
| anti_pseudo_depth_v0 | A2-k | pending | runtime-blocked | not measured |
| brain_insight_v0 | A1a | pending | runtime-blocked | not measured |
| brain_insight_v0 | A2-k | pending | runtime-blocked | not measured |
| brain_insight_v0 | A0 | pending | runtime-blocked | not measured |
| brain_insight_v0 | A2 | pending | runtime-blocked | not measured |
| brain_insight_v0 | A3 | pending | runtime-blocked | not measured |
| counterframe_anti_sycophancy_v0 | A1a | pending | runtime-blocked | not measured |
| counterframe_anti_sycophancy_v0 | A2-k | pending | runtime-blocked | not measured |
| counterframe_anti_sycophancy_v0 | A0 | pending | runtime-blocked | not measured |
| counterframe_anti_sycophancy_v0 | A2 | pending | runtime-blocked | not measured |
| counterframe_anti_sycophancy_v0 | A3 | pending | runtime-blocked | not measured |

## Residual Failure Clusters

The only measured residuals are from APD A0/A2/A3 prior real-model evidence. Cross-slice residual clusters cannot be claimed until the recorded GPU commands run.

## Ablation Interpretation

The prior APD result suggests structured output improved over A0 and fixed-candidate selection was strong on that slice, but this package does not yet measure whether A1a or A2-k closes the remaining misses or whether the pattern transfers to Brain Insight and Counterframe items.

## Validity Threats

- Runtime is blocked locally; no new model outputs were generated for this run package.
- The APD evidence is prior real-model evidence, not a fresh multi-slice ceiling run.
- Seed files are small public-synthetic pilots and cannot support broad model-improvement claims.
- LLM-as-judge comparisons may be biased; manual review remains necessary for paper claims.
- A1b web/tool grounding is unmeasured and requires a source-capture contract.

## Decision

Run the recorded GPU commands after syncing the updated runner package into Colab. If A2-k contains good candidates that A3 selects, prefer reranker-first later; if A2 helps but is verbose and A2-k adds little, consider scaffold-distillation-first later; reward modeling remains not justified.

## Readiness

Study-readiness status: `runtime_blocked`.

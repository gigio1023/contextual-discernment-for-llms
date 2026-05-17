# No-Weight Ceiling Mini-Study v0

Run id: `no-weight-ceiling-mini-study-runtime-blocked-20260517T172122Z`
Status: complete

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
| anti_pseudo_depth_v0 | A0 | generated preferred | 2/20 = 0.1 | current run |
| anti_pseudo_depth_v0 | A1a | generated preferred | 9/20 = 0.45 | current run |
| anti_pseudo_depth_v0 | A2 | generated preferred | 9/20 = 0.45 | current run |
| anti_pseudo_depth_v0 | A2-k | generated preferred | 11/20 = 0.55 | current run |
| anti_pseudo_depth_v0 | A3 | fixed-candidate accuracy | 20/20 = 1.0 | current run |
| brain_insight_v0 | A0 | generated preferred | 4/20 = 0.2 | current run |
| brain_insight_v0 | A1a | generated preferred | 8/20 = 0.4 | current run |
| brain_insight_v0 | A2 | generated preferred | 8/20 = 0.4 | current run |
| brain_insight_v0 | A2-k | generated preferred | 11/20 = 0.55 | current run |
| brain_insight_v0 | A3 | fixed-candidate accuracy | 19/20 = 0.95 | current run |
| counterframe_anti_sycophancy_v0 | A0 | generated preferred | 4/20 = 0.2 | current run |
| counterframe_anti_sycophancy_v0 | A1a | generated preferred | 10/20 = 0.5 | current run |
| counterframe_anti_sycophancy_v0 | A2 | generated preferred | 9/20 = 0.45 | current run |
| counterframe_anti_sycophancy_v0 | A2-k | generated preferred | 10/20 = 0.5 | current run |
| counterframe_anti_sycophancy_v0 | A3 | fixed-candidate accuracy | 20/20 = 1.0 | current run |

## Residual Failure Clusters

Residual clusters are counted from current run misses by arm and failure type. A2-k reduces many A0/A2 misses but leaves stable failure families: missing decision hinge, false validation, generic balance, narrator/frame drift, wrong granularity, and residual pseudo-operational restatement. A3 leaves only one recorded `stale_source` miss across 60 fixed-candidate selections.

## Ablation Interpretation

A1a and A2 substantially improve over direct A0 on all three slices, but neither reaches a reliable ceiling. A2-k adds a modest test-time-compute gain over A2: APD 9/20 to 11/20, Brain Insight 8/20 to 11/20, and Counterframe 9/20 to 10/20 generated-preferred.

A3 is the strongest no-weight arm in this run: 20/20 on APD, 19/20 on Brain Insight, and 20/20 on Counterframe. This suggests that candidate selection is currently a higher-leverage research branch than immediate weight updates. The run supports a verifier/reranker-first next study, with scaffold distillation held back until residual failures are confirmed under an independent verifier or manual audit.

## Validity Threats

- The same frozen model is used for generation and verifier/judge selection, so judge bias is a serious validity threat.
- Seed files are small public-synthetic pilots and cannot support broad model-improvement claims.
- LLM-as-judge comparisons may be biased; manual review remains necessary for paper claims.
- A1b web/tool grounding is unmeasured and requires a source-capture contract.
- The Colab run command log is segmented after notebook/kernel resumes. The final package includes the complete output artifacts and merged command rows 16-76, but rows 1-15 are reconstructed from artifact presence rather than preserved in the merged log.

## Decision

Decision: reranker/verifier-first, not scaffold-distillation-first and not reward modeling/RL. The next decisive unit should validate whether an independent verifier, manual audit, or trained preference reranker can preserve A3-like selection quality without same-model judge bias and without capability-retention, calibration, or drift regressions. Weight-updating interventions remain unjustified until these residual clusters survive the strongest no-weight and test-time-compute controls.

## Readiness

Study-readiness status: `ready`.

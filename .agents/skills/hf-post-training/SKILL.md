---
name: hf-post-training
description: >
  Decide whether the evidence justifies a weight update or review a proposed
  post-training configuration in this repository. Skip model lookups, dataset
  previews, serving setup and ordinary benchmark runs.
---

# Post-training review

Apply the [project training policy](references/project-training-policy.md). A review ends with a decision and its evidence. Launch jobs or publish artifacts only within explicit authorization for those actions.

## Evidence for a weight update

Read the current branch decision and restrictions in `docs/research/current-research-state-v0.json`. Identify the residual failure after the strongest comparable no-weight intervention. Check whether retrieval, state tracking, candidate coverage, selection or the rubric explains it. If a simpler intervention remains plausible, propose the smallest comparison that would settle it.

For each required evaluation, locate its definition, runnable check and observed result. Distinguish a missing runner, a runner with no output, a failed check and a passing run on the relevant model and data. Report the first missing prerequisite and the artifact needed to resolve it. A design or a mock run cannot establish retention.

## Configuration and handoff

Check the proposed intervention against the [runtime and data checks](references/hf-stack.md). Separate research readiness, permission to update weights, approval for paid compute and approval for any external transfer. Record an unresolved requirement as a blocker for the affected action. Preserve the option to deliver a review or explicitly requested dry run.

For an authorized implementation, pass along the pinned inputs, method, budget, recovery location and stop conditions. Compare the base and trained model on matched held-out items. Keep stable IDs for both regressions and recoveries, including coding, tool use and instruction following. Report missing results separately. Include the rollback decision if a retention or drift check fails.

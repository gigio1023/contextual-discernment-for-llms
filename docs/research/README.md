# docs/research/

Research design docs that turn the project thesis into falsifiable hypotheses and validation protocols. The current target is context-dependent judgment under underspecification in long-horizon agentic workflows, where evaluation may require quantitative metrics plus rubrics, pairwise preferences, manual taxonomy, and critique.

Start here:

- `research-goal-prompt-v0.md`
- `agentic-contextual-judgment-agenda-v0.md`
- `2026-05-22-hf-papers-agenda-review-v0.md`
- `persistent-goal-state-v0.md`
- `current-research-state-v0.json`
- `research-process-review-v0.md`
- `hypothesis-registry-v0.md`
- `ml-intern-direction-review-v0.md`
- `post-training-ablation-literature-and-day-plan-v0.md`
- `no-weight-micro-study-v0.md`
- `literature-anchor-anti-pseudo-depth-v0.md`
- `anti-pseudo-depth-seed-audit-v0.md`
- `anti-pseudo-depth-prompt-contract-audit-v0.md`
- `anti-pseudo-depth-real-run-readiness-v0.md`

Then read:

- `../evals/agentic-contextual-judgment-benchmark-v0.md`
- `../evals/validation-protocol-v0.md`
- `../evals/benchmark-landscape-and-custom-evals.md`
- `../training/model-basis-and-training-targets.md`
- `../data/dataset-format-and-samples.md`

The purpose of this directory is to keep the project from drifting from research into training by intuition. Every major model, data, or evaluation decision should map back to the research goal prompt, a falsifiable hypothesis, a domain/task/failure-mode slice, an ablation arm, an artifact, a miss analysis, a critique, and a decision rule.

Use `current-research-state-v0.json` as the lightweight Ralph-style continuation packet. It records the active bounded batch, blocker, next decisive artifact, and completion gate so future sessions can resume from evidence instead of open-ended exploration. APD-specific documents are now historical static-slice evidence unless the state packet explicitly names an APD batch as active.

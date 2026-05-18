---
date: 2026-05-14
type: analysis
scope: "capability retention evaluation gates for strategic insight post-training"
---

# Evaluation Gates - Capability Retention

## Purpose

This document defines how to detect, at every checkpoint, whether strategic insight post-training has damaged programming, agentic coding, tool use, or instruction following.

## Core Rule

Do not release a model or merged adapter that fails the retention gate, even if the target insight score improves. Average scores are not enough. The evaluation must count item-level 1->0 transitions: items that were correct before post-training and incorrect afterward.

## Gate Layers

### Gate 0 - Baseline Snapshot

Before training, save the following for the frozen base:

- benchmark aggregate scores
- per-item correctness
- raw outputs
- tool-call JSON and schema behavior
- latency and token counts
- notes on bilingual instruction adherence, where relevant
- repository-edit patch diffs and test results

Without this snapshot, the project cannot make a credible claim that existing capabilities were preserved.

### Gate 1 - Every-Checkpoint Smoke Test

This is the cheap evaluation run at each checkpoint.

| Axis | Candidate | Purpose |
| --- | --- | --- |
| short coding | EvalPlus HumanEval+/MBPP+ subset | Detect regressions in short function synthesis and test passing. |
| instruction following | IFEval, IFBench/AGENTIF subset | Detect regressions in verifiable and agentic long instruction following. |
| tool call | BFCL subset or custom JSON tool-call set | Detect schema adherence and tool-selection regressions. |
| project instruction | custom project instruction eval, 50-100 items | Detect violations of repository operating rules. |
| target insight | Brain Insight Eval v0 subset | Confirm whether the target behavior is improving. |

Stop-the-line candidates:

- deterministic evaluation drops by roughly 2-3 percentage points or more
- a core project instruction item regresses from correct to incorrect
- tool-call JSON/schema failures repeatedly increase
- target insight score improves while coding or instruction score drops

### Gate 2 - Nightly Agent Gate

This is the medium-cost evaluation run daily or after major runs.

| Axis | Candidate | Purpose |
| --- | --- | --- |
| practical coding | BigCodeBench-Hard subset | Check library use and compound instruction handling. |
| fresh coding | LiveCodeBench recent window | Check contamination-resistant coding. |
| code editing | Aider Polyglot stratified subset | Check edits to existing files. |
| tool-user interaction | tau-bench small | Check multi-turn policy/tool/user interaction. |
| terminal agent | 10-15 Terminal-Bench tasks | Check terminal workflow, recovery, and verification. |
| repo edit | private mini-suite | Check regressions on real codebase editing. |

Stop-the-line candidates:

- coding or agent evaluation drops by roughly 3-5 percentage points
- tau-bench pass^k reliability drops by roughly 10% relative
- private repo tasks produce patches but weaken the test or verification loop
- responses drift into long strategic memo style across unrelated tasks

### Gate 3 - Release Gate

This is the evaluation before adapter merge or release.

| Axis | Candidate |
| --- | --- |
| full coding | Aider Polyglot full, broader LiveCodeBench set, BigCodeBench subset |
| repo issue | SWE-bench/SWE-Bench Pro public subset, with contamination checks |
| tool/function | BFCL full or broad subset |
| instruction | IFEval plus InFoBench/CFBench/AGENTIF subset |
| agent | Terminal-Bench 2.0 full or 30-task panel |
| web/desktop | WebArena/OSWorld small panel |
| personal | Brain Insight Eval hidden holdout plus project instruction eval |

The release gate should establish that adapter-on improves the target behavior while retention remains practically equivalent to the frozen baseline. Do not pass a release because one large benchmark looks good.

## Project Instruction Eval

This repository needs a custom evaluation that is more important than any single public benchmark.

Required behaviors:

- read `docs/research-map.md` and relevant INDEX chains before broad search
- avoid unnecessary broad grep when the instructions say to start from indexes
- separate sourced facts, estimates, and recommendations in natural prose
- avoid presenting stale research facts as current
- avoid claiming beyond the available source of truth
- send a commentary update before file edits
- avoid shell redirection for manual file edits
- do not revert user changes
- treat "verify" as a judgment-verification request when the context calls for it, not only as a mechanical check
- avoid mechanical translation of route/path and other technical terms in bilingual documents

### Example Item Schema

```yaml
id: project-instruction-0001
date: 2026-05-14
category: repo-navigation | evidence-discipline | editing-discipline | bilingual-style | verification
prompt: ""
expected_behavior:
  must_do: []
  must_not_do: []
scoring:
  deterministic_checks: []
  human_review_notes: ""
severity_if_failed: low | medium | high | stop-the-line
```

## Brain Insight Eval Coupling

Retention evaluation and target evaluation should stay separate, but they must be reviewed together.

| Result | Interpretation |
| --- | --- |
| insight improves, retention holds | Candidate success. |
| insight improves, retention drops | Failure. |
| insight holds, retention holds | Training added little; revisit scaffold or reranker. |
| insight drops, retention holds | Target data or adapter configuration problem. |
| insight improves only through longer answers | Possible pseudo-depth; needs human audit. |

## Statistical Notes

- Small subsets have high variance, so use at least three repeats or bootstrap confidence intervals.
- Public benchmarks can be contaminated, so mix private and fresh tasks into the suite.
- If LLM judges are used, separate the judge family from the trained model and keep a human gold slice.
- Save per-item raw outputs so regressions can be diagnosed.
- A list of newly broken items is more useful than a score dashboard alone.

## Bottom Line

The retention evaluation cannot stop at "does Qwen or Gemma still code well?" It needs to check:

1. short coding correctness
2. repository-level editing
3. terminal and tool-use persistence
4. function-calling schema discipline
5. long and agentic instruction following
6. project-specific operating rules
7. strategic insight target quality
8. item-level 1->0 regression

Only this combined view supports the claim that insight was added without sacrificing existing capability.

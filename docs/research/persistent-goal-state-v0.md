---
date: 2026-05-17
type: research-operating-state
status: v0
purpose: "Define a lightweight persistent-goal state layer for Ralph-style research continuation without adding a heavy runtime."
sources:
  - docs/research/research-goal-prompt-v0.md
  - docs/training/ml-intern-harness-adaptation-v0.md
  - docs/research/no-weight-micro-study-v0.md
  - /Users/naem1023/git/harness/knowledge-vault-ralph-beyond-ralph.md
  - /Users/naem1023/git/harness/ralph-claude-code/README.md
  - /Users/naem1023/git/harness/ralph-claude-code/CLAUDE.md
  - /Users/naem1023/git/harness/oh-my-codex/docs/STATE_MODEL.md
  - /Users/naem1023/git/harness/oh-my-codex/docs/contracts/autoresearch-command-contract.md
  - /Users/naem1023/git/harness/oh-my-codex/docs/contracts/ralph-state-contract.md
  - /Users/naem1023/git/harness/oh-my-claudecode/README.md
---

# Persistent Goal State v0

## Purpose

This repo needs Ralph-style persistence only in the narrow sense: a fresh agent should keep advancing the same research objective without drifting into new scaffolds, training, or repeated context scans. It does not need a daemon, tmux supervisor, auto-commits, or a full workflow engine.

The lightweight state file is:

```text
docs/research/current-research-state-v0.json
```

Treat that file as the current research state packet. It is intentionally small, reviewable, and git-friendly.

## What We Adopt

The useful pattern from the harness projects is not "loop forever." It is:

1. Keep one bounded batch active at a time.
2. Make the current phase, blocker, and next decisive artifact explicit.
3. Resume from the state packet and newest artifacts instead of rereading the whole repo.
4. Treat completion as an evidence gate, not a natural-language "done" signal.
5. Stop expanding infrastructure when the next evidence requires the actual model/runtime path.

For this repo, the active bounded batch is the Anti-Pseudo-Depth Micro-Study v0: one measurable slice of context-sensitive value judgment failure. The batch should quantify what it can, but preserve manual taxonomy and critique where exact scoring would be misleading.

## What We Do Not Adopt

Do not import heavy autonomous-runtime machinery into this repo:

- no project-local Ralph or OMX runtime state machine,
- no auto-commit or backup-branch loop,
- no public trace upload,
- no dashboard or daemon requirement,
- no long-running worker fleet,
- no automatic transition to training.

The research loop stays document- and artifact-driven.

## Phase Vocabulary

Use these state phases in `current-research-state-v0.json`:

| Phase | Meaning |
|-------|---------|
| `planning` | The next bounded batch is being selected or clarified. |
| `preflight` | Dataset, config, prompt, model, or runtime assumptions are being checked. |
| `waiting_for_runtime` | The next evidence requires an actual model or GPU runtime that the current agent cannot operate directly. |
| `running` | The approved run is executing. |
| `waiting_for_review` | Artifacts exist, but manual review or taxonomy labeling is still needed. |
| `packaging` | Miss analysis, readiness, and evidence-package artifacts are being generated. |
| `ready_for_decision` | The evidence package is ready and needs a next-branch decision. |
| `decided` | The bounded batch ended with a recorded decision. |
| `blocked` | Work cannot advance without missing authority, credentials, runtime, artifact, or user input. |
| `stopped` | The branch is intentionally stopped. |

Unknown phases should be treated as invalid until this document is updated.

## Current Ralph-Lite Loop

At the start of a research continuation:

1. Read `docs/research/current-research-state-v0.json`.
2. Read `docs/session-handoff.md` only for context that the state packet points to or that is needed to interpret the next artifact.
3. If the `next_decisive_artifact` exists, inspect it and run the strict gate named in the state packet.
4. If the artifact does not exist and the phase is `waiting_for_runtime` or `blocked`, report the blocker and the exact next artifact or notebook toggle. Do not add new validators, datasets, training scripts, or broad scaffolds.
5. If the gate passes, write or update the study record, critique, and next-branch decision, then update the state packet.
6. If the gate fails, update only the smallest blocker-specific repair path and keep the batch bounded.

The loop is allowed to be persistent across sessions, but each iteration must still be a bounded research batch.

## Completion Gate

The active goal is not complete just because scripts, docs, or mock artifacts exist. Completion for the current objective requires:

- real A0, A2, and A3 item-level outputs for the 20-item Anti-Pseudo-Depth seed,
- command/config/runtime artifacts for the real run,
- manual miss taxonomy,
- study-readiness output,
- critique,
- a ready `evidence-package.json`,
- one explicit next-branch decision.

Only then can an agent claim that the current evidence loop is complete.

## Human Approval Gates

These actions need explicit user approval or a completed gate decision:

- expanding public-synthetic datasets beyond the bounded micro-study,
- using private or brain-derived data,
- training or updating any model weights,
- training a reranker,
- starting RL or process-reward work,
- deleting imported research or rewriting history.

## Update Rule

Update `current-research-state-v0.json` when one of these changes:

- active bounded batch,
- phase,
- blocker,
- next decisive artifact,
- strict gate command,
- next-branch decision.

Keep the JSON state concise. Do not put secrets, private data, raw traces, model weights, or notebook outputs in it.

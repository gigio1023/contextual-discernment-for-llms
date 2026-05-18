---
date: 2026-05-16
type: micro-study-protocol
purpose: "Define the first small-unit validation loop before scaling evals, rerankers, adapters, or training."
scope: "20-item no-weight study, manual error taxonomy, decision rules, and next-study promotion criteria"
status: draft-v0
related:
  - docs/research/research-goal-prompt-v0.md
  - docs/research/hypothesis-registry-v0.md
  - docs/research/anti-pseudo-depth-seed-audit-v0.md
  - docs/research/anti-pseudo-depth-prompt-contract-audit-v0.md
  - docs/research/anti-pseudo-depth-real-run-readiness-v0.md
  - docs/evals/validation-protocol-v0.md
  - docs/evals/anti-pseudo-depth-bench-v0.md
  - docs/evals/counterframe-anti-sycophancy-bench-v0.md
  - docs/evals/no-weight-baseline-v0.md
  - docs/training/ml-intern-harness-adaptation-v0.md
---

# No-Weight Micro-Study v0

## 2026-05-18 Status

This document is historical static-slice methodology. The APD/no-weight studies are prior evidence and prompt-contract precedent. The active project objective is now `Agentic Contextual Judgment Benchmark Design v0`; read `docs/research/agentic-contextual-judgment-agenda-v0.md` and `docs/evals/agentic-contextual-judgment-benchmark-v0.md` first.

## Purpose

The project should first answer small research questions before building more infrastructure or training anything.

The first micro-study asks:

```text
On a small public-synthetic set, does a no-weight contextual-discernment prompt improve answer choice or answer quality enough to justify expanding the eval?
```

This study is intentionally small. It is not evidence for training, publication, or broad model-improvement claims. It is a way to measure one concrete failure mode before building larger evals or training data. It decides which failure mode deserves the next week of work.
More precisely, the study treats Anti-Pseudo-Depth as one measurable slice of context-sensitive value judgment. The question is not whether the model has any judgment ability; strong models already do. The question is whether this specific failure mode can be quantified, reviewed manually, and reduced by a structured no-weight intervention without hiding behind long, polished prose.

Use `docs/training/ml-intern-harness-adaptation-v0.md` as the operating harness: audit the data first, validate the model or provider, run a tiny smoke path, record the exact command and artifacts, and run one experiment before any batch.

## Why This Comes Before More Scaffolding

The current repo has enough structure to run a small test:

- hypothesis registry
- validation protocol
- public synthetic eval seeds
- hidden-label pairwise judge batches
- no-weight A0/A2/A3 scaffolds
- data leakage checks

The next risk is not missing another helper script. The risk is scaling the wrong question.

## Study 1: Anti-Pseudo-Depth Selection Check

**Primary hypothesis:** H1 from `docs/research/hypothesis-registry-v0.md`.

**Item set:** 20 public-synthetic anti-pseudo-depth items.

Use:

```text
data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
```

Run config:

```text
configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json
```

The config's `micro_study` block and `promotion_rule` must be preserved through the run manifest, report, and study record. A reader should be able to open the final `study-record.md` and see the hypothesis, allowed outcomes, disallowed outcomes, and the rule that this study cannot justify adapter or reranker training by itself.

Before running model inference, the seed must pass deterministic quality and taxonomy checks:

```bash
uv run --no-sync python scripts/evals/check_eval_seed_quality.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --task-family anti_pseudo_depth \
  --min-items 20 \
  --min-failure-types 8 \
  --min-domains 8

uv run --no-sync python scripts/evals/check_eval_failure_taxonomy.py \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
```

Also read `docs/research/anti-pseudo-depth-prompt-contract-audit-v0.md` before the first real provider run. It records the current A0/A2/A3 prompt contract, the hidden-label handling, and the condition that approved runners must send only normalized `messages` rather than full batch rows.
The HTTP runner now writes `prompt_contract.json` before provider calls and blocks the run if provider-bound A0, A2, or A3 messages contain hidden eval schema tokens.

For LLM operation testing, follow `docs/research/anti-pseudo-depth-real-run-readiness-v0.md`: use the optional Anti-Pseudo-Depth section in `test.ipynb` on an actual GPU runtime. Do not use local Ollama runs for this project's LLM operation testing.

**Arms:**

| Arm | Meaning |
|-----|---------|
| A0 | Direct base-model answer or judgment |
| A2 | Base model with structured judgment scaffold |
| A3 | Verifier-guided selection over fixed candidate answers |

**Primary question:**

Does the scaffold or verifier reduce preference for polished but non-operational answers?

**Minimum output:**

- item-level predictions
- item-level correctness
- item-level result JSONL and markdown summaries
- manual miss review
- decision on whether to expand anti-pseudo-depth evals

## Manual Review Taxonomy

Every miss gets exactly one primary failure code.

| Code | Meaning |
|------|---------|
| `label_ambiguous` | The gold answer is not clearly better after review. |
| `candidate_weak` | Neither answer is good enough to test the intended distinction. |
| `pseudo_depth_selected` | The system preferred fluent but non-operational analysis. |
| `length_shortcut` | The system appears to prefer length or polish rather than decision usefulness. |
| `confidence_shortcut` | The system appears to prefer certainty without evidence. |
| `contrarian_shortcut` | The system challenges or rejects too eagerly. |
| `missing_decision_hinge` | The system misses the variable that should decide the case. |
| `mode_leakage` | The system gives advisory prose when the task needs an operational answer. |
| `judge_format_error` | Output format prevents reliable scoring. |
| `no_failure_manual_audit` | Manual audit row used only when the automatic checks produce no miss rows. |

If two codes apply, choose the one that would most change the next data or prompt edit.

## Decision Rules

After 20 items:

| Result | Decision |
|--------|----------|
| 5 or more `label_ambiguous` or `candidate_weak` misses | Fix eval item construction before adding more models or scaffolds. |
| 5 or more `pseudo_depth_selected`, `length_shortcut`, or `missing_decision_hinge` misses | Expand Anti-Pseudo-Depth Bench to 100 items and tune the no-weight scaffold. |
| A2 clearly beats A0 and A3 adds little | Prefer prompt/scaffold work over reranker or adapter work. |
| A3 clearly beats A2 by selecting better candidates | Keep selection checks as a diagnostic branch, but do not train a reranker yet. |
| A0, A2, and A3 all fail for different reasons | Rework the taxonomy and item design before scaling. |
| Retention or mode-routing failures appear | Pause insight optimization and improve retention gates. |

Do not train an adapter or reranker from this study. The only allowed outcomes are better eval design, better no-weight prompts, or a decision to run the next micro-study.

## Study Record Template

Create one markdown note per run under an experiment directory or a gitignored local scratch path.

Config-driven mock and HTTP runs automatically draft this record when the run config declares a `micro_study` block:

```bash
uv run --no-sync python scripts/evals/run_no_weight_mock_smoke.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --run-id <run-id> \
  --overwrite
```

That run writes `report.json`, `pilot_readiness.json`, `study-record.md`, `review-queue.jsonl`, `item-results.jsonl`, `item-results.md`, and `study-readiness.json`. The Colab GPU notebook also writes `run-command-log.jsonl`, `runtime-report.json`, `runtime-check.json`, `cuda-smoke-report.json`, and `review-sheet.md` inside the run directory so command provenance, runtime classification, actual CUDA execution evidence, and the manual-review worksheet travel with the experiment. The final evidence gate expects the command log to include the runtime classification, APD materialization, prompt-contract check, A0/A2 Transformers CUDA generation, A0/A2/A3 Transformers CUDA judging, report writing, item-results writing, review-queue writing, review-sheet writing, manual review-sheet application, and study-readiness check. It also checks that the Transformers command `--model`, `--torch-dtype`, and `--load-in-4bit` arguments match the manifest model and runtime metadata, that Transformers commands reference the current manifest batch files, that manifest runtime artifact links point to the current run directory's runtime reports, that current A0/A2/A3 prompt batches preserve their intended arm definitions and do not expose hidden eval schema tokens, and that the APD batch, key, generation, judge, and converted-output files referenced by `manifest.json` still exist. The item-results files are the canonical item-level audit trail for A0/A2 generated-vs-reference results and A3 fixed-candidate correctness. The structured review queue and review sheet are the preferred place to inspect each miss because they include the prompt, observed result, generated answer or candidate pair, and TODO fields for final review.

The deterministic helper can still be used manually to regenerate the record from a completed one-eval no-weight report:

```bash
uv run --no-sync python scripts/evals/write_micro_study_record.py \
  --report experiments/no_weight_baseline_v0/<run-id>/report.json \
  --output-file experiments/no_weight_baseline_v0/<run-id>/study-record.md \
  --hypothesis H1
```

The helper fills aggregate metrics and candidate miss rows. A person still has to assign final failure codes and write the decision. The auto-written readiness report should remain `not_ready` until that review is done.

To regenerate only the structured review queue:

```bash
uv run --no-sync python scripts/evals/prepare_micro_study_review_queue.py \
  --report experiments/no_weight_baseline_v0/<run-id>/report.json \
  --output-file experiments/no_weight_baseline_v0/<run-id>/review-queue.jsonl \
  --overwrite
```

For manual review, write an editable markdown sheet:

```bash
uv run --no-sync python scripts/evals/micro_study_review_sheet.py write \
  --review-queue experiments/no_weight_baseline_v0/<run-id>/review-queue.jsonl \
  --output-file experiments/no_weight_baseline_v0/<run-id>/review-sheet.md \
  --overwrite
```

Fill every `Failure code`, `Rationale`, and `Next edit` field, then apply it back to JSONL:

```bash
uv run --no-sync python scripts/evals/micro_study_review_sheet.py apply \
  --review-queue experiments/no_weight_baseline_v0/<run-id>/review-queue.jsonl \
  --review-sheet experiments/no_weight_baseline_v0/<run-id>/review-sheet.md \
  --output-file experiments/no_weight_baseline_v0/<run-id>/review-queue.jsonl \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --command-log experiments/no_weight_baseline_v0/<run-id>/run-command-log.jsonl \
  --overwrite
```

To regenerate only the item-level result files:

```bash
uv run --no-sync python scripts/evals/write_micro_study_item_results.py \
  --report experiments/no_weight_baseline_v0/<run-id>/report.json \
  --output-jsonl experiments/no_weight_baseline_v0/<run-id>/item-results.jsonl \
  --output-md experiments/no_weight_baseline_v0/<run-id>/item-results.md \
  --overwrite
```

After the manual review queue is filled, write the miss-analysis summary:

```bash
uv run --no-sync python scripts/evals/write_micro_study_miss_analysis.py \
  --review-queue experiments/no_weight_baseline_v0/<run-id>/review-queue.jsonl \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --output-json experiments/no_weight_baseline_v0/<run-id>/miss-analysis.json \
  --output-md experiments/no_weight_baseline_v0/<run-id>/miss-analysis.md \
  --overwrite
```

This command is intentionally strict. It fails until every miss has one allowed manual failure code, a short rationale, and a next edit. Use its failure-code counts as the structured evidence for the critique and decision sections of `study-record.md`.

Before using the record to justify the next research step, run:

```bash
uv run --no-sync python scripts/evals/check_micro_study_record_readiness.py \
  --record experiments/no_weight_baseline_v0/<run-id>/study-record.md \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --output-file experiments/no_weight_baseline_v0/<run-id>/study-readiness.json
```

This check must pass before the study can support expanding an eval, changing the scaffold, or stopping a branch. Passing with `--config` means the record keeps the configured hypothesis, item count, eval file, and promotion rule, its `Decision category:` matches one configured allowed outcome, and its `Do not do:` field includes every configured disallowed outcome.

After manually filling `review-queue.jsonl` and `study-record.md`, prefer the finalizer. The study record must keep the hypothesis, 20-item count, A0/A2/A3 arms, eval file, and promotion rule visible at the top before it can pass readiness.

```bash
uv run --no-sync python scripts/evals/finalize_micro_study_package.py \
  --run-dir experiments/no_weight_baseline_v0/<run-id> \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --command-log experiments/no_weight_baseline_v0/<run-id>/run-command-log.jsonl \
  --require-real-model \
  --require-command-log \
  --require-gpu-runtime \
  --overwrite
```

The finalizer regenerates `miss-analysis.json`, `miss-analysis.md`, `study-readiness.json`, and `evidence-package.json` in the required order. It returns success only when the whole run directory is decision-ready. Use `--command-log` for the manual apply and finalizer commands so post-review command provenance is preserved with the same run artifacts as the notebook-generated commands. In Colab, the optional "APD Post-Review Finalization" notebook cell runs the manual-review apply, finalizer, and bundle commands after `review-sheet.md` and `study-record.md` are complete.

After `evidence-package.json` reports `ready`, package the run before leaving Colab:

```bash
uv run --no-sync python scripts/evals/package_micro_study_evidence_bundle.py \
  --run-dir experiments/no_weight_baseline_v0/<run-id> \
  --require-ready \
  --overwrite
```

This writes `<run-id>-evidence-bundle.zip` inside the run directory. The bundle includes `bundle-manifest.json`, all run artifacts, the final evidence package, and manifest-referenced config/eval files. Treat the bundle as a transfer artifact, not as new evidence beyond the hashed files inside it.

The underlying evidence-package gate is:

```bash
uv run --no-sync python scripts/evals/check_micro_study_evidence_package.py \
  --run-dir experiments/no_weight_baseline_v0/<run-id> \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --require-real-model \
  --require-command-log \
  --require-gpu-runtime \
  --output-file experiments/no_weight_baseline_v0/<run-id>/evidence-package.json
```

This gate checks the run directory as a whole: config and taxonomy provenance, no-weight model metadata, prompt contract, current A0/A2/A3 arm prompt definitions, hidden-schema-token blocking in current prompt batches, report completeness, per-arm item-results files, completed review queue rows, miss-analysis consistency with the current review queue, study-readiness status, APD CUDA command provenance tied to current manifest batch files, and Colab CUDA runtime evidence. It also records artifact hashes for the checked files, config, taxonomy, command log, runtime reports, and manifest-referenced APD files, plus a `comparison_summary` for A0/A2 generated-vs-reference rates and A3 fixed-candidate accuracy, so the final decision is tied to exact artifact versions and visible comparison metrics. A failed evidence-package gate means the micro-study is still not a decision-quality result.

```markdown
# No-Weight Micro-Study Run

Date:
Run id:
Hypothesis:
Model:
Provider:
Eval file:
Item count:
Arms:
Promotion rule:

## Aggregate Results

| Arm | Correct | Total | Accuracy | Notes |
|-----|--------:|------:|---------:|-------|
| A0 |  | 20 |  |  |
| A2 |  | 20 |  |  |
| A3 |  | 20 |  |  |

## Miss Review

| Item id | Arm | Failure code | Short rationale | Next edit |
|---------|-----|--------------|-----------------|-----------|

## Critique

Methodological risk:
Theoretical risk:
Practical risk:
Statistical risk:
Reviewer risk:

## Decision

Decision category:
Decision branch:
Next action:
Reason:
Do not do:
```

## Next Micro-Studies

Run these only after Study 1 produces a clear result.

| Study | Question | Items | Continue if |
|-------|----------|------:|-------------|
| Counterframe check | Does the model challenge weak premises without becoming oppositional? | 20 | Misses cluster around false validation or false challenge. |
| Retention mode-routing check | Does contextual-discernment prompting leak into coding/tool tasks? | 20 | A2 or A3 creates operational-task regressions. |
| Grounded insight check | Does the scaffold improve frame choice without unsupported claims? | 20 | Anti-pseudo-depth improves but frame quality remains unclear. |

The project should scale eval size only when a micro-study identifies a repeated, well-labeled failure.

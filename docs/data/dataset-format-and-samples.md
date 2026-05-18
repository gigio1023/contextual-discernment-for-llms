---
date: 2026-05-14
type: dataset-design
purpose: "Define initial dataset row formats and provide public synthetic examples for contextual discernment training."
scope: "SFT rows, preference rows, metadata conventions, and sample files"
status: draft-v0
---

# Dataset Format and Samples

## 2026-05-18 Status

This document describes later training and preference-data formats. The active data format to add next is an episode seed format for `Agentic Contextual Judgment Benchmark v0`, not SFT or preference training rows.

## Format Decision

Use two canonical JSONL formats for early work:

1. SFT prompt-completion rows
2. Preference rows for DPO, SimPO, KTO-style conversion, reranking, or offline judging

Both should use conversational message objects:

```json
{"role": "user", "content": "Question text"}
```

Hugging Face TRL supports SFT datasets as language-modeling or prompt-completion datasets, in either standard text or conversational format. TRL preference trainers expect preference data with `prompt`, `chosen`, and `rejected`; explicit prompts are recommended. Conversational rows can be rendered through the model chat template.

For this project, use explicit conversational prompt-completion and preference formats because they preserve:

- system policy
- user framing
- externally gathered evidence when the row uses web/tool-grounded context expansion
- assistant answer boundaries
- compatibility with instruction-tuned chat models

## Files

Current public synthetic samples:

```text
data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl
data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl
data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl
```

The sample files are small examples only. The seed batch is the first workplan-linked public-synthetic preference batch, but it is still far below reranker pilot size.

Validate them before using them as templates:

```bash
uv run --no-sync python scripts/data/validate_training_jsonl.py \
  --format sft \
  data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl

uv run --no-sync python scripts/data/validate_training_jsonl.py \
  --format preference \
  data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl

uv run --no-sync python scripts/data/validate_training_jsonl.py \
  --format preference \
  data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl
```

The validator rejects `private_seeded` and `private_holdout` rows by default. Use `--allow-private` only for local files under gitignored `data/private/`.

Then run a decontamination check against held-out eval seeds:

```bash
uv run --no-sync python scripts/data/check_decontamination.py \
  --train-file data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/brain_insight_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/capability_retention_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/personal_drift_v0/public_synthetic_seed.jsonl
```

The decontamination checker fails on exact copied text, substring reuse, and high lexical token overlap. It is a required first-pass gate before any adapter or reranker pilot, but larger datasets still need semantic similarity review with embeddings plus manual review of high-similarity pairs.

For semantic review, first prepare a segment batch:

```bash
uv run --no-sync python scripts/data/check_semantic_overlap.py prepare \
  --train-file data/processed/public_synthetic/contextual_discernment_sft_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --train-file data/processed/public_synthetic/contextual_discernment_preference_seed_batch_0001.jsonl \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/brain_insight_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/counterframe_anti_sycophancy_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/capability_retention_v0/public_synthetic_seed.jsonl \
  --eval-file data/evals/personal_drift_v0/public_synthetic_seed.jsonl \
  --output-file /tmp/contextual-discernment-segments.jsonl
```

Generate embeddings for each segment row in a separate local, Colab, or Hugging Face workflow, then add an `embedding` numeric array to each row and run:

```bash
uv run --no-sync python scripts/data/check_semantic_overlap.py check \
  --embedding-file /tmp/contextual-discernment-segments-with-embeddings.jsonl \
  --report-file /tmp/contextual-discernment-semantic-overlap-report.json
```

Treat high-cosine pairs as review candidates, not automatic deletion instructions. A human should decide whether the overlap is true eval leakage, a generic shared template, or acceptable domain similarity.

## SFT Row Format

Use this for supervised fine-tuning of a contextual-discernment adapter.

```json
{
  "id": "sft_0001",
  "task_family": "anti_pseudo_depth",
  "privacy_level": "public_synthetic",
  "split": "train_sample",
  "prompt": [
    {"role": "system", "content": "System policy."},
    {"role": "user", "content": "User scenario."}
  ],
  "completion": [
    {"role": "assistant", "content": "Target assistant answer."}
  ],
  "rubric_tags": ["action_changing", "evidence_discipline"],
  "source_notes": "Synthetic example for schema testing."
}
```

Training scripts may drop metadata columns and keep only `prompt` and `completion`.

## Preference Row Format

Use this for DPO/SimPO-style preference data, reranker training, and judge calibration.

```json
{
  "id": "pref_0001",
  "task_family": "anti_pseudo_depth",
  "privacy_level": "public_synthetic",
  "split": "train_sample",
  "prompt": [
    {"role": "system", "content": "System policy."},
    {"role": "user", "content": "User scenario."}
  ],
  "chosen": [
    {"role": "assistant", "content": "Better answer."}
  ],
  "rejected": [
    {"role": "assistant", "content": "Worse answer."}
  ],
  "label_source": "public_synthetic_author",
  "preference_reason": "Why chosen beats rejected.",
  "rubric_tags": ["anti_pseudo_depth", "specificity"]
}
```

Training scripts may drop metadata columns and keep only `prompt`, `chosen`, and `rejected`.

Audit preference labels before reranker or preference-training work:

```bash
uv run --no-sync python scripts/data/audit_preference_labels.py \
  data/processed/public_synthetic/contextual_discernment_preference_sample.jsonl \
  --report-file /tmp/contextual-discernment-preference-label-audit.json
```

Check whether audited preference data is large and balanced enough for a reranker pilot:

```bash
uv run --no-sync python scripts/data/check_preference_dataset_readiness.py \
  --audit-report /tmp/contextual-discernment-preference-label-audit.json \
  --decontamination-report /tmp/contextual-discernment-preference-decontamination.json \
  --output-file /tmp/contextual-discernment-preference-readiness.json
```

The default pilot gate requires 300 rows, including 60 `anti_pseudo_depth`, 60 `counterframe_anti_sycophancy`, and 60 `retention_mode_routing` rows. The committed public sample should fail this readiness gate because it is only a five-row schema example.

To create a safe authoring queue for that dataset, materialize the public-synthetic workplan:

```bash
uv run --no-sync python scripts/data/materialize_preference_workplan.py \
  --config configs/preference_dataset_v0/public_synthetic_reranker_pilot_workplan.json \
  --output-file /tmp/contextual-discernment-preference-workplan.jsonl \
  --report-file /tmp/contextual-discernment-preference-workplan-report.json
```

The workplan defines 300 row assignments and target quotas. It is not training data; each work item still needs to be authored as a real preference row and pass the full data gates.

Authored rows from that workplan should include `work_item_id`, `domain`, and `failure_type`. Check that they match the workplan before running training-data gates:

```bash
uv run --no-sync python scripts/data/check_preference_workplan_coverage.py \
  --workplan-file /tmp/contextual-discernment-preference-workplan.jsonl \
  --preference-file /tmp/contextual-discernment-authored-preferences.jsonl \
  --output-file /tmp/contextual-discernment-preference-workplan-coverage.json
```

Eval-derived candidate pools are a separate selection-only scaffold, not preference training rows. Use `scripts/data/build_reranker_candidate_pool.py` to create `answer_1` / `answer_2` pools for offline scoring, and keep the generated audit's `training_allowed: false` boundary intact.

## Metadata Conventions

Recommended metadata:

| Field | Purpose |
|-------|---------|
| `id` | Stable row id |
| `task_family` | Primary training/eval bucket |
| `privacy_level` | `public_synthetic`, `public_adapted`, `private_seeded`, or `private_holdout` |
| `split` | `train_sample`, `train`, `validation`, `hidden_holdout`, etc. |
| `work_item_id` | Source work item id for workplan-authored preference rows |
| `domain` | Synthetic domain assigned by the workplan or curation pass |
| `failure_type` | Target rejected-answer failure mode |
| `rubric_tags` | Scoring dimensions and intended behavior |
| `source_notes` | Provenance and generation notes |
| `label_source` | Preference-label source, such as `public_synthetic_author`, `public_synthetic_model`, `private_human`, or `private_model` |
| `label_model` | Required when `label_source` is model-based; use the exact model label used for the draft or review, such as `gpt-5.5` |
| `preference_reason` | Why the chosen answer should win |

Use model provenance as metadata, not as authority. A row drafted or reviewed by GPT-5.5 can use `label_source: "public_synthetic_model"` and `label_model: "gpt-5.5"`, but it still needs normal audit, decontamination, and manual review before supporting a training decision. Do not retroactively mark old rows as GPT-5.5-labeled unless the provenance is clear.

Do not commit private raw traces, private generated outputs, or private holdout items.

The schema validator enforces the public/private boundary at the row level, but it is not a substitute for reviewing the text itself. Before committing public rows, inspect the prompt and answer fields for names, account details, unreleased company context, or private decision traces.

## Initial Task Families

Use these task families first:

- `anti_pseudo_depth`
- `brain_insight`
- `counterframe_anti_sycophancy`
- `grounding_source_discipline`
- `personal_drift_safety`
- `retention_mode_routing`

The first committed samples are public synthetic examples. They intentionally avoid personal details.

## Source References

- TRL dataset formats: <https://huggingface.co/docs/trl/dataset_formats>
- TRL SFTTrainer expected dataset formats: <https://huggingface.co/docs/trl/main/sft_trainer>
- TRL DPOTrainer expected preference format: <https://huggingface.co/docs/trl/main/dpo_trainer>
- Hugging Face chat templates: <https://huggingface.co/docs/transformers/main/chat_templating>

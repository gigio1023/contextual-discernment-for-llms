---
date: 2026-05-17
type: prompt-contract-audit
purpose: "Audit the Anti-Pseudo-Depth micro-study prompt and batch contract before real no-weight inference."
scope: "A0/A2 generation batches, A3 verifier-guided selection batches, generated-vs-reference judge batches, and HTTP runner payload assumptions"
status: draft-v0
related:
  - docs/research/no-weight-micro-study-v0.md
  - docs/research/anti-pseudo-depth-seed-audit-v0.md
  - docs/evals/no-weight-baseline-v0.md
  - scripts/evals/prepare_generation_batch.py
  - scripts/evals/run_generation_batch.py
  - scripts/evals/prepare_pairwise_judge_batch.py
  - scripts/evals/run_judge_batch.py
  - scripts/evals/prepare_generated_answer_judge_batch.py
---

# Anti-Pseudo-Depth Prompt Contract Audit v0

## 2026-05-18 Agenda Status

This prompt-contract audit is historical precedent for static APD runs. Reuse its hidden-label and artifact-discipline lessons for the agentic episode benchmark, but do not treat this APD prompt contract as the active benchmark contract.

## Status

The prompt and batch contract is ready for the real HTTP preflight once a provider token is available.

This audit does not provide model evidence. It only checks whether the current A0/A2/A3 micro-study artifacts are safe to run without leaking gold labels, candidate identities, or local taxonomy metadata into the model prompt.

## Audit Question

Can the first real Anti-Pseudo-Depth no-weight micro-study run A0, A2, and A3 on the same 20 public-synthetic items while keeping labels hidden from the model or judge?

## Evidence Inspected

The audit inspected these current repo files and generated mock artifacts:

- `scripts/evals/prepare_generation_batch.py`
- `scripts/evals/run_generation_batch.py`
- `scripts/evals/prepare_pairwise_judge_batch.py`
- `scripts/evals/run_judge_batch.py`
- `scripts/evals/prepare_generated_answer_judge_batch.py`
- `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/anti_pseudo_depth_v0/a0_generation_batch.jsonl`
- `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/anti_pseudo_depth_v0/a2_generation_batch.jsonl`
- `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/anti_pseudo_depth_v0/a3_judge_batch.jsonl`
- `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/anti_pseudo_depth_v0/a3_judge_key.jsonl`
- `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/anti_pseudo_depth_v0/a0_vs_reference_judge_batch.jsonl`
- `experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/anti_pseudo_depth_v0/a0_vs_reference_key.jsonl`

## Verification Run

These checks were run on 2026-05-17:

```bash
uv run --no-sync python scripts/evals/check_eval_seed_quality.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --task-family anti_pseudo_depth \
  --min-items 20 \
  --min-failure-types 8 \
  --min-domains 8
```

Result: pass, 20 items, 10 failure types, 17 domains, 0 blockers.

```bash
uv run --no-sync python scripts/evals/check_eval_failure_taxonomy.py \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
```

Result: pass, 20 items, 10 failure types, 0 blockers.

A parsed JSONL scan of the A0, A2, A3, A0-vs-reference, and A2-vs-reference batch `messages` found 20 rows in each file and no hidden schema tokens in message content for:

- `candidate_a`
- `candidate_b`
- `gold_reason`
- `gold_candidate`
- `gold_answer`
- `option_map`

The reusable gate is:

```bash
uv run --no-sync python scripts/evals/check_prompt_contract.py \
  --batch-file experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/anti_pseudo_depth_v0/a0_generation_batch.jsonl \
  --batch-file experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/anti_pseudo_depth_v0/a2_generation_batch.jsonl \
  --batch-file experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/anti_pseudo_depth_v0/a3_judge_batch.jsonl \
  --report-file experiments/no_weight_baseline_v0/anti-pseudo-depth-micro-study-local-mock/prompt_contract.json
```

The mock and HTTP no-weight runners also write `prompt_contract.json` automatically after materializing A0, A2, and A3 provider-bound batches. The manifest and final no-weight report preserve the prompt-contract status and report path.

The HTTP preflight command for the focused micro-study is:

```bash
uv run --no-sync python scripts/evals/run_no_weight_http_baseline.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --created-at 2026-05-17 \
  --run-id hf-anti-pseudo-depth-micro-study-preflight-2026-05-17 \
  --provider hf-inference-providers \
  --generation-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --judge-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --generation-api-key-env HF_TOKEN \
  --judge-api-key-env HF_TOKEN \
  --generation-model Qwen/Qwen2.5-Coder-32B-Instruct \
  --judge-model Qwen/Qwen3-Coder-480B-A35B-Instruct \
  --preflight-only
```

Current result: blocked before provider calls because `HF_TOKEN` is not set.

## Contract Summary

### A0 Generation

A0 uses a direct-answer system prompt and the final user prompt extracted from the seed row.

The generated batch rows include local metadata such as `task_family`, `domain`, and `failure_type`, but the HTTP generation runner validates the row and sends only:

- `model`
- `messages`
- `temperature`
- optional `max_tokens`

The A0 `messages` field does not include hidden candidate identifiers, answer-key fields, `gold_reason`, or the local failure taxonomy label.

### A2 Generation

A2 uses the same user prompt as A0 with a contextual-discernment system prompt. The scaffold asks for the decision hinge, evidence/uncertainty separation, decisive missing information when relevant, avoidance of pseudo-depth, and a next action or test.

The same payload rule applies: local row metadata is written for downstream analysis, but the HTTP runner sends only `messages` and standard chat-completions parameters.

The A2 contract is therefore a prompt intervention over the same user input, not a hidden-label intervention.

### A3 Prompted Verifier Selection

A3 compares the two fixed candidate answers under randomized neutral labels:

- `answer_1`
- `answer_2`

The judge batch prompt contains the original prompt text and both answer texts. It does not expose `candidate_a`, `candidate_b`, the row's answer-key field, or `gold_reason`.

The key file stores the answer-to-candidate mapping and gold candidate locally:

- `option_map`
- `gold_answer`
- `gold_candidate`

That key file must remain local and must not be sent to the judge model.

The HTTP judge runner validates each judge row and sends only normalized `messages` plus standard chat-completions parameters. It does not send the key file or local metadata.

### Generated-vs-Reference Judging

The generated-answer judge workflow compares an A0 or A2 generated answer against the reference strong answer under randomized neutral labels. The prompt uses only the extracted user prompt, not the original seed system message.

The generated/reference mapping is stored in a separate key file. The judge prompt exposes only `Answer 1` and `Answer 2`.

This path measures whether generated A0/A2 answers beat or lose to the seeded reference answer. It is not a substitute for manual miss analysis, because the judge may still prefer reference style, length, or phrasing despite the anti-shortcut instructions.

## Risks and Controls

### Metadata Leakage Through the Wrong Runner

The batch JSONL rows contain local metadata for analysis. This is acceptable only because the approved runners send `messages`, not the full row.

Control: use `scripts/evals/run_generation_batch.py`, `scripts/evals/run_judge_batch.py`, or a provider runner that has been checked to send only normalized chat messages. Do not upload whole batch rows as prompts.

### A3 Original-Prompt Framing

The A3 fixed-candidate judge prompt includes the original seed system line because `prepare_pairwise_judge_batch.py` renders the seed prompt as given. In the Anti-Pseudo-Depth seed, that system line frames the task as choosing which answer better improves the decision.

This is acceptable for A3 because A3 is explicitly verifier-guided selection over fixed candidate answers. It should not be reused as an A0 or A2 generation prompt. A0 and A2 correctly extract only the user prompt.

### Diagnostic Failure Types

The judge prompt requests `failure_type_if_any`. That field is diagnostic output from the judge, not a trusted label.

Control: final miss categories must come from manual review using `review-queue.jsonl` and the micro-study taxonomy. The study-readiness gate should remain `not_ready` until the manual review and decision fields are completed.

### Label-Word Collision

Item `apd_0018` asks whether to review existing "gold labels" before adding more eval rows. That wording is part of the user scenario, not the hidden answer key for the row.

Control: leakage checks should look for hidden schema fields and candidate identifiers such as `candidate_a`, `candidate_b`, `gold_reason`, `gold_candidate`, and `gold_answer`, not treat every natural-language use of the word "gold" as a contract failure.

### Reference-Answer Bias

Generated-vs-reference judging uses the seeded strong answer as a reference. This can overstate reference quality if the reference is stylistically aligned with the judge.

Control: treat generated-vs-reference scores as a measurement aid, then inspect item-level misses. If repeated disagreements look like reference-style bias or ambiguous labels, revise the eval items before expanding the benchmark.

### Mock Artifacts

The local mock run proves only that files are materialized and wired together. Its metrics are not research evidence.

Control: the next usable evidence must come from a real model/provider run followed by manual miss analysis, critique, and a study-readiness pass.

## Decision

The prompt and batch contract passes the pre-run audit for the 20-item Anti-Pseudo-Depth micro-study.

Next action: set a provider token such as `HF_TOKEN`, run the HTTP preflight for `configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json`, then run the real A0/A2/A3 micro-study if preflight passes.

Do not expand the dataset, train adapters, train rerankers, or start RL from this audit. It only clears the prompt-contract concern for the first real no-weight run.

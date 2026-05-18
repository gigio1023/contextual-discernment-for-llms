---
date: 2026-05-16
type: direction-review
status: v0
purpose: "Review the research direction through the ML Intern research operating model."
sources:
  - docs/research/research-goal-prompt-v0.md
  - docs/training/ml-intern-harness-adaptation-v0.md
  - research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md
  - docs/research/hypothesis-registry-v0.md
  - docs/research/no-weight-micro-study-v0.md
  - docs/evals/validation-protocol-v0.md
  - docs/training/model-basis-and-training-targets.md
  - /Users/naem1023/git/ml-intern/agent/prompts/system_prompt_v3.yaml
  - /Users/naem1023/git/ml-intern/agent/tools/research_tool.py
---

# ML Intern Direction Review v0

## 2026-05-18 Status

This review remains useful for its main discipline: optimize for one paper-ready evidence loop before training. Its APD-first next step is now historical.

The active loop is:

```text
Agentic Contextual Judgment Benchmark Design v0
```

Read `docs/research/agentic-contextual-judgment-agenda-v0.md` and `docs/evals/agentic-contextual-judgment-benchmark-v0.md` before using the older APD-specific recommendations below.

## Verdict

The current direction is mostly right, but it needs a sharper shift:

```text
Do not optimize for "building the training dataset."
Optimize for "running small, falsifiable research loops that can become a paper."
```

The canonical project goal is now stated in `docs/research/agentic-contextual-judgment-agenda-v0.md` and `docs/research/research-goal-prompt-v0.md`: measure and improve context-dependent judgment under underspecification in long-horizon agentic workflows, identify where strong models fail by domain, task type, failure mode, and episode phase, and test whether no-weight or targeted interventions reduce those failures without harming retained capabilities.

The project already made the most important correction: it no longer starts with RL or adapter training. The next correction is to stop treating eval size, dataset size, and future training scaffolds as milestones by themselves. Under the ML Intern operating model, the milestone is a completed evidence loop:

```text
hypothesis -> literature anchor -> audited data -> smallest baseline -> miss taxonomy -> decision -> paper-ready note
```

Only after that loop repeatedly identifies the same failure should the project expand eval size, write more synthetic data, or build a trained reranker/adapter.

## Findings

### High: Dataset-size goals can still pull the project away from evidence

The integrated memo correctly says the main bottleneck is data curation rather than RL algorithm choice, but it also names large early data targets such as 500 anti-pseudo-depth pairs and a 5K-10K corpus. That creates a gravity well toward dataset production before the project has proven which failure mode matters.

Evidence:

- `research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md` states that the first data targets include 500 anti-pseudo-depth pairs, 300-500 anti-sycophancy pairs, and a 5K-10K SFT v0 target.
- `docs/research/no-weight-micro-study-v0.md` correctly narrows the next step to a 20-item no-weight study and says it is not evidence for training, publication, or model claims.
- ML Intern's system prompt requires a literature-first and dataset-validation-first workflow before ML implementation.

Recommended shift:

Treat 500 pairs and 5K-10K rows as possible later outcomes, not milestones. The next real milestone is a completed 20-item Anti-Pseudo-Depth micro-study with manual miss labels and a passed study-readiness check.

### High: The project needs a paper question before it needs training code

The hypothesis registry is useful, but it is still broad enough to support many unrelated branches. ML Intern's research mode pushes toward a precise claim with recipes, datasets, metrics, and results attributed to prior work. The project should pick one paper-shaped question for v0.

Recommended v0 paper question:

```text
Can no-weight scaffolding and verifier selection reduce preference for fluent but non-operational answers without harming operational task behavior?
```

This question is narrow enough to test with public-synthetic data, does not require private data, and directly tests whether an adapter/reranker is even worth considering.

### High: Reranker training should move later than the current protocol implies

The validation protocol allows A5 before gates if trained only on public toy data. That is too permissive for the current phase. A toy-trained reranker is likely to add implementation noise before the project knows whether selection is the bottleneck.

Recommended shift:

Use selection-only verifier-prompt tests first. A trained reranker should require:

- a completed no-weight micro-study,
- evidence that candidate selection is the repeated failure,
- a fixed candidate pool,
- taxonomy-validated eval rows,
- decontamination checks,
- a manual study record that passes readiness.

### Medium: Current docs have the right ingredients but too many simultaneous branches

The repo now has hypothesis registry, eval gates, public seed files, no-weight runner scripts, candidate-pool scaffolds, Colab diagnostics, and training strategy. That is useful, but under ML Intern the next action should not be more scaffolding. It should be a single experiment loop with artifacts that can be reviewed.

Recommended shift:

For the next project phase, ignore every branch except:

```text
Anti-Pseudo-Depth micro-study
-> real no-weight A0/A2/A3 run
-> study-record.md
-> study-readiness.json
-> direction decision
```

Everything else is supporting infrastructure.

### Medium: The dataset format docs are useful but should stay schema-only

The dataset docs define SFT and preference formats, which is useful for future compatibility. But ML Intern's own warnings make dataset format validation a precondition, not a reason to train. The project should keep these files as schema examples and authoring workplans until a real micro-study proves the needed failure mode.

Recommended shift:

Do not expand authored preference data just to hit a row count. Expand only when a study record names the failure type, target bucket, and decision that the new rows support.

### Medium: The strongest architectural decision is role separation

The model-basis doc is strong because it keeps the coding-capable model frozen and separates generator, scaffold, verifier, reranker, and optional adapter roles. This should remain the main architecture. It matches the ML Intern principle of preserving the user's requested task and avoiding scope-changing fixes.

Recommended shift:

Keep the base model as the default generator. Treat contextual discernment as an audit or selection layer until repeated evidence shows generation itself needs adaptation.

## Revised Execution Order

### Phase A: Research Question Lock

Lock the first v0 question:

```text
Does no-weight scaffolding and verifier selection reduce preference for pseudo-depth on public-synthetic ambiguous decision tasks?
```

Required artifacts:

- `docs/research/hypothesis-registry-v0.md`
- `docs/research/no-weight-micro-study-v0.md`
- `configs/eval_taxonomies/anti_pseudo_depth_v0.json`

### Phase B: Literature Anchor

Before expanding the eval or training data, create a short literature anchor note for the v0 question. It should identify:

- benchmark families related to preference judging, sycophancy, calibration, and instruction retention,
- papers or reports that motivate no-weight scaffolding, reranking, or verifier selection,
- what those sources actually measured,
- what they do not cover for this project.

The point is not a broad survey. The point is to make the micro-study legible as research rather than a private benchmark.

### Phase C: One Real Micro-Study

Run exactly one real no-weight Anti-Pseudo-Depth study before expanding anything:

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

uv run --no-sync python scripts/evals/run_no_weight_http_baseline.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --run-id anti-pseudo-depth-micro-study-preflight \
  --provider hf-inference-providers \
  --generation-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --judge-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --generation-api-key-env HF_TOKEN \
  --judge-api-key-env HF_TOKEN \
  --generation-model Qwen/Qwen2.5-Coder-32B-Instruct \
  --judge-model Qwen/Qwen3-Coder-480B-A35B-Instruct \
  --preflight-only
```

This preflight requires the named token environment variable to be present, but it does not call the provider. If preflight passes and a provider token is available, run the same config once without `--preflight-only`. Then produce:

- `report.json`
- `pilot_readiness.json`
- `study-record.md`
- `study-readiness.json`

The study is not complete until the manual miss labels are filled and the readiness check passes.

### Phase D: Decision Gate

Use the completed study record to choose exactly one next branch:

| Result | Next branch |
|--------|-------------|
| Labels or candidates are weak | Rewrite the 20 items before adding more. |
| A2 improves but A3 adds little | Improve scaffold and run a second micro-study. |
| A3 selection fixes repeated A2 failures | Build a larger fixed candidate-pool study. |
| Mode-routing regressions appear | Pause target optimization and strengthen retention gates. |
| No stable failure pattern appears | Stop the branch and reassess the research question. |

No adapter, trained reranker, or preference dataset expansion should happen before this decision.

### Phase E: Only Then Scale

Scale only the branch that the study justifies:

- Eval expansion if item quality is the bottleneck.
- Scaffold iteration if prompt/process is the bottleneck.
- Candidate-pool selection study if selection is the bottleneck.
- Retention gate work if operational tasks regress.
- Data authoring only when the target failure bucket is known.

## What To Stop Doing For Now

- Do not build the 500-pair anti-pseudo-depth corpus yet.
- Do not train a toy reranker yet.
- Do not write adapter training scripts beyond scaffolds.
- Do not run broad eval suites before the 20-item study has a manual decision.
- Do not treat mock-run metrics as research evidence.

## What To Do Next

1. Create the v0 literature anchor note.
2. Run taxonomy validation on the Anti-Pseudo-Depth seed.
3. Run the real HTTP preflight for `anti_pseudo_depth_micro_study.json`.
4. If credentials and provider behavior are available, run the 20-item real no-weight study once.
5. Fill the study record manually.
6. Let the study-readiness gate decide whether the result can guide the next branch.

This is a large shift in emphasis, not a rejection of the existing work. The existing work is now infrastructure around one evidence loop. The loop, not the infrastructure, should drive the project.

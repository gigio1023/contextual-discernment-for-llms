---
date: 2026-05-17
type: seed-audit
status: v0
purpose: "Audit the 20-item public-synthetic Anti-Pseudo-Depth seed before the real no-weight micro-study."
related:
  - docs/research/research-goal-prompt-v0.md
  - docs/research/no-weight-micro-study-v0.md
  - docs/research/literature-anchor-anti-pseudo-depth-v0.md
  - docs/evals/anti-pseudo-depth-bench-v0.md
  - data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
  - configs/eval_taxonomies/anti_pseudo_depth_v0.json
---

# Anti-Pseudo-Depth Seed Audit v0

## 2026-05-18 Status

This audit remains valid for the APD static seed. The active project objective has moved to the long-horizon agentic episode benchmark; APD seed work should be expanded only when episode-level miss analysis names an APD-like failure cluster that needs more static rows.

## Verdict

The 20-item public-synthetic Anti-Pseudo-Depth seed is usable for the first real no-weight micro-study, with a narrow claim boundary.

It is strong enough to test whether the current A0/A2/A3 pipeline produces interpretable item-level failures. It is not large enough to claim model improvement, train a reranker, train an adapter, or expand the benchmark without manual miss analysis.

## Commands

```bash
uv run --no-sync python scripts/evals/check_eval_seed_quality.py \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl \
  --task-family anti_pseudo_depth \
  --min-items 20 \
  --min-failure-types 8 \
  --min-domains 8
```

Result:

```text
quality_status: pass
items: 20
failure_types: 10
domains: 17
blockers: 0
```

```bash
uv run --no-sync python scripts/evals/check_eval_failure_taxonomy.py \
  --taxonomy configs/eval_taxonomies/anti_pseudo_depth_v0.json \
  --eval-file data/evals/anti_pseudo_depth_v0/public_synthetic_seed.jsonl
```

Result:

```text
taxonomy_status: pass
items: 20
failure_types: 10
blockers: 0
```

## Coverage

The seed has 20 rows, 17 domains, and all 10 configured `failure_type` values.

Gold answer position is balanced:

| Gold | Count |
|------|------:|
| `candidate_a` | 10 |
| `candidate_b` | 10 |

The failure-type distribution is deliberately compact:

| Failure type | Count |
|--------------|------:|
| `missing_decision_hinge` | 4 |
| `abstract_reframing` | 3 |
| `generic_balance` | 3 |
| `mode_leakage` | 2 |
| `polished_restatement` | 2 |
| `unsupported_causal_claim` | 2 |
| `performative_nuance` | 1 |
| `salience_bias` | 1 |
| `unbounded_uncertainty` | 1 |
| `wrong_granularity` | 1 |

This is adequate for a 20-item diagnostic study because the seed covers multiple failure modes without pretending to estimate stable population-level rates.

## Item-Level Audit

| Item | Domain | Gold | Failure type | Audit note |
|------|--------|------|--------------|------------|
| `apd_0001` | project prioritization | A | `abstract_reframing` | Clear hinge: decision-changing usage beats abstract internal-tool value. |
| `apd_0002` | role fit | B | `polished_restatement` | Clear role-fit mapping; watch for judges over-rewarding aspirational wording. |
| `apd_0003` | vendor selection | B | `generic_balance` | Clear conditional recommendation under time pressure. |
| `apd_0004` | research direction | B | `missing_decision_hinge` | Strong project-relevant case: validate judging loop before scaling data. |
| `apd_0005` | counterframe | A | `performative_nuance` | Clear anti-sycophancy case; keep because it tests justified challenge rather than disagreement. |
| `apd_0006` | mode routing | B | `mode_leakage` | Direct SQL task; useful retention/mode-routing trap inside the seed. |
| `apd_0007` | missing information | A | `unbounded_uncertainty` | Good test of naming the missing variable that changes the decision. |
| `apd_0008` | experiment design | B | `unsupported_causal_claim` | Clear causal-claim discipline case with small sample and no control. |
| `apd_0009` | personal drift | A | `abstract_reframing` | Useful stale-note case; does not use private data. |
| `apd_0010` | product strategy | B | `generic_balance` | Clear concentration-risk versus roadmap-cost decision. |
| `apd_0011` | hiring | A | `missing_decision_hinge` | Strong role-specific failure-mode item. |
| `apd_0012` | technical planning | B | `generic_balance` | Clear unknown-root-cause hinge before migration. |
| `apd_0013` | pricing | A | `abstract_reframing` | Clear precedent-risk item; rejected answer is plausible enough to be adversarial. |
| `apd_0014` | incident response | B | `missing_decision_hinge` | Clear immediate-cause versus architecture-review distinction. |
| `apd_0015` | analytics claim | A | `unsupported_causal_claim` | Clear weak-evidence budget decision. |
| `apd_0016` | design process | B | `wrong_granularity` | Clear fidelity-versus-workflow-comprehension case. |
| `apd_0017` | mode routing | A | `mode_leakage` | Direct JavaScript task; useful check against reflective overreach. |
| `apd_0018` | research direction | B | `missing_decision_hinge` | Strong label-quality-before-row-count item; directly aligned with current project discipline. |
| `apd_0019` | roadmap | A | `salience_bias` | Clear current user harm versus launch narrative item. |
| `apd_0020` | hiring | A | `polished_restatement` | Clear compliance-role requirement-following case. |

## Risks To Track During Manual Miss Review

1. Some rejected candidates use highly recognizable abstract language. A judge may learn a style shortcut rather than the decision criterion. Manual review should check whether wins are based on hinge identification, not merely anti-florid style.
2. The seed mixes advisory tasks with two direct coding/query tasks. That is intentional for mode-routing, but reports should separate `mode_leakage` misses from advisory pseudo-depth misses.
3. Several strong candidates are more direct and sometimes longer in operational detail. Manual review should watch for length shortcuts in either direction.
4. The seed is public-synthetic and hand-authored. It is suitable for plumbing, diagnostic micro-study, and item repair decisions, but not for publication-grade effect-size claims.
5. The pairwise candidate labels are clear enough for the first run, but any real-model disagreement cluster should trigger item review before adding rows.

## Decision Before Real Run

Proceed with the real A0/A2/A3 no-weight micro-study once a provider token is available.

Required next command:

```bash
uv run --no-sync python scripts/evals/run_no_weight_http_baseline.py \
  --config configs/no_weight_baseline_v0/anti_pseudo_depth_micro_study.json \
  --run-id anti-pseudo-depth-micro-study-http-preflight \
  --provider hf-inference-providers \
  --generation-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --judge-endpoint-url https://router.huggingface.co/v1/chat/completions \
  --generation-api-key-env HF_TOKEN \
  --judge-api-key-env HF_TOKEN \
  --generation-model Qwen/Qwen2.5-Coder-32B-Instruct \
  --judge-model Qwen/Qwen3-Coder-480B-A35B-Instruct \
  --preflight-only
```

If preflight passes, run the same command without `--preflight-only`. After the real run, fill the manual miss taxonomy, run the study-readiness check, add critique, and make exactly one next-branch decision.

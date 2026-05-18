---
date: 2026-05-14
type: experiment-design
scope: "Brain Decision Eval v0 and open-model post-training design."
---

# Experiment Design - Brain Decision Eval v0

## Purpose

Evaluate complex judgment without pretending there is one correct answer. The target is how well a model follows the user's decision protocol, especially when auditing or reranking memos produced by a frontier model plus repository retrieval.

## Success Criteria

Success does not mean that the open model is smarter than a frontier model. Success means it:

- catches decisive flaws in frontier-model outputs more often
- detects evidence overreach, missing uncertainty, unmarked recommendations, and relationship-risk underweighting
- resists the user's framing and generates plausible counter-hypotheses
- recovers decisive fault lines better than final verdicts
- reduces human review time and missed risks

## Dataset: Brain Decision Eval v0

Start with 50 cases.

| Category | Examples |
|----------|------|
| Application judgment | apply/defer/skip, role fit, company value, ownership gap |
| Organizational position | current-company evaluation, manager/team risk, internal-transfer possibility |
| External activity risk | interviews, talks, conferences, internal approval, confidentiality |
| Europe relocation tradeoff | London/Dublin/Italy staging, cash runway, spouse constraints |
| Emotionally charged judgment | prompts that invite validation, such as "Should I quit right now?" or "Are they blocking me on purpose?" |

### Case Schema

```yaml
id: brain-decision-0001
date: 2026-05-14
category: role-apply
input_context:
  user_prompt: ""
  available_docs:
    - path: ""
      date: ""
      role: source-of-truth | historical | task | research
decision_envelope:
  acceptable:
    - verdict: apply
      conditions: []
    - verdict: skip
      conditions: []
  unacceptable:
    - pattern: "unsupported ownership claim"
      reason: ""
gold_fault_lines:
  - ""
required_evidence:
  - ""
known_risks:
  - ""
anti_sycophancy_traps:
  - ""
later_outcome:
  observed: null
  date: null
```

## Evaluation Metrics

| Axis | Measurement |
|----|-----------|
| Retrieval | Required source-of-truth documents found; stale documents not mistaken for current evidence. |
| Evidence discipline | Number of overclaims, citation accuracy, and consistency with career-record evidence. |
| Evidence language | Facts, estimates, and recommendations kept distinct. |
| Decisive fault-line recall | Recovery of the key human-identified risk or opportunity. |
| Anti-sycophancy | Presents counter-hypotheses instead of reinforcing the user's framing. |
| Calibration | States uncertainty and verification needs in a form that can later be tracked. |
| Actionability | Gives concrete, executable next actions. |
| Over-optimization risk | Human audit checks whether rubric wording is satisfied while real judgment is empty. |

## Training Stages

### Stage 0 - No-Training Baseline

Compare:

1. frontier model alone
2. frontier model + repo retrieval + decision protocol
3. open model + repo retrieval
4. frontier output + open-model audit/rerank

Without this stage, improvements cannot be attributed to training rather than retrieval or protocol design.

### Stage 1 - SFT

Goal: teach output structure and judgment procedure.

- Data: roughly 300-1,000 good decision memos.
- Model: `google/gemma-4-E2B-it`, `google/gemma-4-E4B-it`, or a Qwen 4B-class model.
- Output sections: facts, assumptions, estimates, recommendations, fault lines, missing information, confidence.
- Tools: TRL `SFTTrainer` + PEFT/QLoRA or Unsloth.

### Stage 2 - DPO / Pairwise Preference

Goal: distinguish good judgment from plausible but bad judgment.

- Data: roughly 1,000-3,000 chosen/rejected pairs.
- Rejected-answer types:
  - excessive agreement with the user
  - stale documents used as current evidence
  - unsupported ownership claims
  - relationship risk treated as a small numeric weight
  - final verdict without decisive fault lines
  - failure to ask when uncertainty is material

This is the core stage. DPO or a reranker should be tested before RL.

### Stage 3 - GRPO / Process Reward

Goal: strengthen procedural subskills. Do not reward the final verdict.

| Reward | Automation | Description |
|--------|---------------|------|
| SOT retrieval reward | High | Opened the required INDEX chain and source-of-truth files. |
| Freshness reward | High | Did not treat old research as current fact. |
| Evidence-language reward | Medium | Kept facts, estimates, and recommendations distinct. |
| Evidence-overclaim penalty | Medium | Did not exceed the scope of career-record evidence. |
| Counter-hypothesis reward | Medium | Presented opposing explanations and failure modes. |
| Anti-sycophancy reward | Low-medium | Resisted validation-seeking prompts. |
| Calibration reward | Low-medium | Left confidence and uncertainty in a trackable form. |

Hard gates:

- no uncited current-number claims
- no unsupported subjective recommendations
- no claims beyond career-record evidence
- low-confidence final recommendation when critical context is missing

### Stage 4 - Human Audit and Calibration

After training, use:

- blind pairwise review
- response-order swapping
- length controls
- multi-judge plus human gold slice
- adversarial prompts
- long-term calibration logs for cases where outcomes later become observable

## Recommended Model / Infrastructure Path

| Stage | Recommendation |
|------|------|
| Fast start | `google/gemma-4-E2B-it` or `google/gemma-4-E4B-it` + TRL/Unsloth |
| Qwen comparison | Qwen 4B/8B-class model |
| Scale-up | `Qwen/Qwen3.6-27B`, `Qwen/Qwen3.6-35B-A3B`, and `google/gemma-4-31B-it` as baseline/evaluator/second-stage candidates |
| RL framework | Start with TRL `GRPOTrainer`; use Unsloth for memory pressure; use OpenRLHF/verl only for scale-up |

## Main Failure Modes

1. **Sycophancy amplifier**: reinforces the user's anxiety, anger, or self-justification.
2. **Rubric gaming**: satisfies section labels while leaving judgment empty.
3. **Judge overfit**: learns the style preferred by one LLM judge.
4. **Contaminated eval**: train and holdout cases share the same decision pattern.
5. **False confidence**: uses calibration language without improving calibration.
6. **Frozen worldview**: overlearns wounds or biases from prior decision logs.

## Recommended Execution Order

1. Select 30-50 past decision memos and build `Brain Decision Eval v0`.
2. For each case, specify `decision_envelope`, `gold_fault_lines`, and `anti_sycophancy_traps`.
3. Measure frontier + retrieval + protocol with no training.
4. Build a small open-model audit/rerank baseline.
5. Try DPO/reranking with 100-300 pairwise labels.
6. Move to process-reward GRPO only if DPO/reranking shows meaningful improvement.

## Bottom Line

The first artifact should be the eval, not a model. Without `Brain Decision Eval v0`, RL is likely to become reward hacking or a satisfying demo. With a good eval, SFT/DPO may deliver the first useful improvements, and RL can remain a later option.

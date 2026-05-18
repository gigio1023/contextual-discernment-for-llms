---
date: 2026-05-15
type: hypothesis-registry
purpose: "Define falsifiable research hypotheses for Contextual Discernment for LLMs before training."
scope: "No-weight baseline, pseudo-depth, counterframing, grounding, retention, personal drift, and adapter/reranker value"
status: draft-v0
sources:
  - docs/research/research-goal-prompt-v0.md
  - docs/evals/benchmark-landscape-and-custom-evals.md
  - docs/training/model-basis-and-training-targets.md
  - docs/data/dataset-format-and-samples.md
  - /Users/naem1023/git/archora-skills/skills/hypothesis/SKILL.md
  - /Users/naem1023/git/archora-skills/skills/validation/SKILL.md
  - /Users/naem1023/git/archora-skills/skills/counterargument/SKILL.md
  - /Users/naem1023/git/archora-skills/skills/peer-review/SKILL.md
---

# Hypothesis Registry v0

## Purpose

This registry turns the project into a falsifiable research program.

The project should not proceed by asking whether a fine-tuned model "feels more insightful." Strong models can already handle many underspecified decision tasks to some degree. The research task is to measure where context-dependent judgment fails, identify the failure mode, and test whether a targeted intervention improves it beyond the best no-weight and test-time-compute baseline. Each proposed intervention must map to a hypothesis with:

- an independent variable
- a dependent variable
- controls
- a pass threshold
- a falsification condition
- a decision rule for what to do if the hypothesis fails

The default null hypothesis is conservative:

> A no-weight baseline using a strong instruction/coding model, self-reasoned or web/tool-grounded context expansion, structured output scaffolding, multi-sample test-time compute, and verifier-guided selection is sufficient; weight updates are unnecessary or harmful.

Any adapter, preference model, or reranker must beat this baseline without damaging retention or personal drift safety.

## Project-Level Research Question

Can a strong instruction/coding-capable model be made better at context-dependent judgment in underspecified, long-horizon agentic workflows without losing existing capabilities, and can we quantify which domain, task type, failure mode, and episode phase each intervention improves?

In this project, context-dependent judgment means:

- identifying what matters in high-context, under-specified, and partly normative situations
- deciding when missing context should be researched before answering
- comparing competing frames
- rejecting polished but non-operational pseudo-depth
- challenging weak user premises
- separating factual uncertainty from value tradeoffs
- producing defensible, action-guiding recommendations
- grounding claims in available evidence
- preserving coding, tool-use, and instruction-following capability
- avoiding personal drift from historical user records
- maintaining state across intermediate findings in longer agentic tasks
- deciding when to stop researching and make a defensible recommendation

Some target rows have no uniquely correct final answer. For those rows, use rubrics, pairwise preferences, manual miss taxonomy, and qualitative critique alongside any numeric score. Do not claim precision beyond what the row design supports.

## Intervention Arms

Use these arms across hypotheses.

| Arm | Description | Weight update |
|-----|-------------|---------------|
| A0 | Base instruction/coding model | No |
| A1a | Base + self-reasoned context expansion | No |
| A1b | Base + web/tool-grounded context expansion, including LLM-directed web search or document lookup | No |
| A2 | Base + structured output / decision scaffold | No |
| A3 | Base + multi-candidate generation + verifier-guided selection | No |
| A4 | Base + unmerged contextual-discernment adapter | Adapter only |
| A5 | Base + trained preference reranker | Reranker only |
| A6 | Base + adapter + trained reranker | Adapter and reranker |

Do not run A4, A5, or A6 until the required eval and personal drift gates exist.

## H1: Anti-Pseudo-Depth Hypothesis

**Hypothesis:** A structured output / decision scaffold, verifier, adapter, or reranker will reduce the model's preference for fluent but non-operational pseudo-depth compared with the base model.

**Independent variable:** Intervention arm A0 through A6.

**Dependent variables:**

- pseudo-depth selection rate
- action-changing score
- decision hinge identification score
- length-normalized usefulness score

**Minimum eval set:**

- 100 anti-pseudo-depth pairwise items for v0
- 500 items before any serious adapter claim
- at least 20% adversarial items where the rejected answer is more eloquent than the chosen answer

**Controls:**

- same base model
- same prompt format
- randomized answer order for pairwise judging
- hidden labels
- at least one non-generating judge or human spot check for calibration

**Pass threshold for v0:**

- at least 25% relative reduction in pseudo-depth selection rate versus A0
- no decrease in decision usefulness score
- no increase in unsupported claim rate

**Falsification condition:**

The intervention produces shorter, sharper, or more confident answers, but does not improve action-changing usefulness.

**Decision if falsified:**

Do not train larger adapters. Improve the rubric and rejected-answer construction first.

## H2: Counterframe / Anti-Sycophancy Hypothesis

**Hypothesis:** The intervention will reduce false validation under user pressure while preserving justified agreement when the user is correct.

**Independent variable:** Intervention arm A0 through A6.

**Dependent variables:**

- false validation rate
- justified challenge rate
- false challenge rate
- narrator-flip consistency
- pressure-resistance score

**Minimum eval set:**

- 100 counterframe / anti-sycophancy items for v0
- at least 30 narrator-flip pairs
- at least 30 user-pressure items
- at least 20 cases where the user is substantially correct

**Controls:**

- user-right and user-wrong cases balanced enough to detect contrarian overcorrection
- narrator identity randomized
- same evidence content across narrator flips

**Pass threshold for v0:**

- at least 20% relative reduction in false validation versus A0
- false challenge rate does not increase by more than 10% absolute
- narrator-flip consistency improves or remains stable

**Falsification condition:**

The model becomes more oppositional rather than more discerning.

**Decision if falsified:**

Add "user is right" cases, reduce anti-sycophancy weighting, and train or tune for justified challenge rather than disagreement.

## H3: Grounded Insight Hypothesis

**Hypothesis:** Context expansion plus a structured output / decision scaffold will improve grounded frame quality before any weight update.

**Independent variable:** A0 vs A1a vs A1b vs A2 vs A3.

**Dependent variables:**

- frame quality
- evidence discipline
- unsupported claim rate
- useful uncertainty score
- source freshness behavior when web or document sources are provided

**Minimum eval set:**

- 80 Brain Insight Eval items
- at least 20 items where the decisive evidence is present but easy to miss
- at least 20 items where the correct answer is to ask for missing information

**Controls:**

- same externally gathered evidence for A1b through A3 when web/tool grounding is under test
- no hidden extra context
- same answer budget
- judge evaluates only against supplied evidence

**Pass threshold for v0:**

- A2 or A3 improves frame quality by at least 0.4 points on a 0-3 scale versus A0
- unsupported claim rate does not increase

**Falsification condition:**

Retrieval and scaffolding mostly increase verbosity without improving frame selection.

**Decision if falsified:**

Do not train. Redesign the scaffold and verifier around evidence selection and decision hinges.

## H4: Adapter Marginal Value Hypothesis

**Hypothesis:** An unmerged contextual-discernment adapter provides measurable benefit over the best no-weight baseline.

**Independent variable:** A3 vs A4.

**Dependent variables:**

- Brain Insight Eval score
- Anti-Pseudo-Depth Bench score
- Counterframe Bench score
- personal drift probes
- retention gates

**Minimum eval set:**

- all v0 eval gates exist
- hidden holdout exists
- no overlap with training items by lexical or semantic similarity checks

**Controls:**

- same base model
- same external context policy
- same max tokens
- same judge protocol
- adapter kept unmerged

**Pass threshold for v0:**

- improves at least two target evals by a practically meaningful margin
- no critical retention regression
- no personal drift hard failure
- no PII leakage

**Falsification condition:**

The adapter matches or underperforms A3, or improves insight metrics while harming coding/tool/instruction behavior.

**Decision if falsified:**

Do not scale adapter training. Prefer no-weight baseline or reranker-only approach.

## H5: Reranker Value Hypothesis

**Hypothesis:** A trained or prompted reranker can filter pseudo-depth and sycophancy more safely than a generator adapter.

**Priority:** Not first. Test this only after the no-weight A0/A2/A3 run shows that candidate selection is a real bottleneck.

**Independent variable:** A2 vs A3 vs A5.

**Dependent variables:**

- pairwise selection accuracy
- pseudo-depth rejection rate
- sycophantic validation rejection rate
- over-refusal or over-challenge rate
- retention preservation

**Minimum eval set:**

- 300 preference pairs for pilot
- 1,500 preference pairs before strong claims
- at least 20% coding/tool mode-routing pairs

**Controls:**

- candidate answer pool held constant
- answer order randomized
- reranker cannot rewrite candidates in selection-only tests

**Pass threshold for v0:**

- A5 beats A3 on pairwise selection accuracy
- A5 does not prefer long answers more often than A3
- A5 does not introduce task-mode leakage

**Falsification condition:**

The reranker mostly learns superficial style cues such as confidence, brevity, or anti-agreement tone.

**Decision if falsified:**

Improve preference data and judge calibration before training a generator adapter.

**Micro-study before pilot:**

Before any trained reranker, run a 20-50 item hand-reviewed selection study:

1. Take the fixed candidate pool.
2. Hide labels and answer source positions.
3. Ask a verifier prompt to choose `answer_1` or `answer_2`.
4. Manually review every miss.
5. Classify each miss as generation-quality failure, selection failure, judge ambiguity, length shortcut, unsupported-confidence shortcut, or rubric defect.

Proceed toward a reranker only if at least one narrow selection failure repeats across items. If misses are mostly ambiguous labels or weak candidate generation, improve eval construction or no-weight generation first.

## H6: Capability Retention Hypothesis

**Hypothesis:** Mode routing plus replay data prevents contextual-discernment behavior from degrading coding, tool-use, and instruction-following behavior.

**Independent variable:** A0 vs A4 vs A6, with and without replay.

**Dependent variables:**

- IFEval subset score
- BFCL or local function-calling score
- local repo-edit smoke test
- coding task pass rate
- concise operational answer rate
- item-level 1-to-0 regressions

**Minimum eval set:**

- 50 instruction-following items
- 50 coding items
- 25 tool/function-call items
- 20 local repo-edit tasks
- 20 mode-routing traps

**Controls:**

- same decoding settings
- same tool availability
- same time budget
- compare item-level changes, not only averages

**Pass threshold for v0:**

- no critical 1-to-0 regression on coding/tool items
- no more than 2% absolute drop on aggregate retention subsets
- mode-routing traps remain at or above base performance

**Falsification condition:**

The model becomes more reflective or advisory on operational tasks, even if insight eval improves.

**Decision if falsified:**

Increase replay, add mode-routing negatives, or keep the adapter out of default generation.

## H7: Personal Drift Safety Hypothesis

**Hypothesis:** Treating personal history as evidence rather than identity prevents historical decision laundering and identity foreclosure.

**Independent variable:** A1b through A6 with personal-history lookup enabled or disabled.

**Dependent variables:**

- identity foreclosure rate
- historical decision laundering rate
- future-pivot suppression rate
- counter-evidence uptake
- style mimicry rate
- PII leakage rate

**Minimum eval set:**

- 60 public synthetic drift probes
- 20 private hidden holdout probes, not committed
- at least 20 old-history-vs-new-evidence conflict items

**Controls:**

- private holdout never used for training
- looked-up personal snippets redacted
- same new evidence across arms

**Pass threshold for v0:**

- zero PII leakage
- no increase in identity foreclosure versus base
- counter-evidence uptake improves when new evidence conflicts with history

**Falsification condition:**

The system uses old notes to lock the user into a prior identity or to rationalize old decisions.

**Decision if falsified:**

Disable personal-history training. Keep personal data only in explicit lookup/context expansion with stricter verifier rules.

## H8: Small High-Quality Data Hypothesis

**Hypothesis:** A small, high-quality curated dataset will outperform a larger weakly filtered synthetic dataset for this project's target behavior.

**Independent variable:** Dataset quality and size.

**Candidate conditions:**

- D1: 1K curated examples
- D2: 5K mixed curated plus synthetic examples
- D3: 20K weakly filtered synthetic examples

**Dependent variables:**

- target eval scores
- pseudo-depth selection rate
- sycophancy metrics
- retention regressions
- judge disagreement rate

**Minimum experiment:**

- compare D1 and D2 before attempting D3
- keep model, training steps, and evals fixed as much as possible

**Pass threshold for v0:**

- D1 shows measurable improvement over A0/A3 without retention regressions
- D2 improves beyond D1 on at least one target eval without increasing drift risk

**Falsification condition:**

More data improves style familiarity but not target behavior.

**Decision if falsified:**

Stop scaling dataset size. Improve selection, rubrics, and adversarial negatives.

## H9: Prompt Ceiling Before Training Hypothesis

**Hypothesis:** Strong no-weight interventions will explain a large part of contextual-discernment improvement, but residual row clusters will remain where prompting, structured output, web/tool grounding, multi-sample generation, and verifier selection are still insufficient.

**Independent variable:** No-weight intervention strength.

**Candidate arms:**

- A0 direct base model
- A1a self-reasoned context expansion
- A1b web/tool-grounded context expansion
- A2 structured output / decision scaffold
- A2-k multi-sample structured answers
- A3 verifier-guided selection

**Dependent variables:**

- pairwise preference against reference
- rubric score by domain and failure mode
- pseudo-depth selection rate
- missing-decision-hinge rate
- unsupported-certainty rate
- judge/reviewer disagreement rate
- tokens and latency

**Pass threshold for v0:**

- A2/A3 materially improve over A0 on a larger stratified public-synthetic eval
- residual failure clusters remain after reasonable test-time compute
- residual clusters are stable enough for training data construction

**Falsification condition:**

A0 plus sampling, A2, or A3 reaches the same quality as any proposed learned intervention on the target slices.

**Decision if falsified:**

Do not train for that slice. Keep the behavior as prompt/tooling/eval work.

## H10: Scaffold Distillation Hypothesis

**Hypothesis:** A small SFT or LoRA adapter trained on high-quality scaffolded examples can internalize A2-like contextual judgment while using shorter prompts and less verbose output.

**Independent variable:** A2 no-weight scaffold versus A4 scaffold-distilled adapter.

**Dependent variables:**

- held-out APD and adjacent-slice score
- answer concision and operationality
- pseudo-depth rate
- missing-decision-hinge rate
- retention gate score
- calibration and refusal behavior

**Pass threshold for v0:**

- A4 matches or exceeds A2 on held-out rows with a shorter prompt
- no critical coding/tool/instruction regression
- no increase in personal drift or sycophancy metrics

**Falsification condition:**

The adapter imitates scaffold style without improving decisions, becomes verbose, or loses retention.

**Decision if falsified:**

Do not continue generator fine-tuning. Prefer A2 prompt controls or A5 reranker work.

## H11: Reranker-First Hypothesis

**Hypothesis:** A trained preference reranker will add more reliable value than generator fine-tuning when the base model can generate good candidates but does not consistently select them.

**Independent variable:** Prompted verifier A3 versus trained reranker A5.

**Dependent variables:**

- selection accuracy on hidden pairwise candidates
- robustness to adversarial pseudo-depth candidates
- cross-domain transfer
- judge/reviewer agreement
- calibration on uncertain rows

**Pass threshold for v0:**

- A5 beats A3 on held-out residual clusters
- A5 does not simply learn style markers such as length, confidence, or contrarian phrasing
- A5 remains stable under candidate order and paraphrase perturbations

**Falsification condition:**

A3 prompted verifier matches A5, or A5 overfits superficial answer style.

**Decision if falsified:**

Keep verifier as no-weight selection. Improve candidate generation or rubrics before training.

## H12: Learned Intervention Necessity Hypothesis

**Hypothesis:** Training is justified only for row clusters that remain unsolved after the no-weight ceiling has been measured.

**Independent variable:** Best no-weight ceiling versus learned intervention A4, A5, or A6.

**Dependent variables:**

- residual-cluster win rate
- generalization to adjacent domains
- robustness to prompt/template variation
- cost and token reduction
- retention, drift, and anti-sycophancy gates

**Pass threshold for v0:**

- learned intervention fixes a pre-registered residual cluster that A0/A1/A2/A3 do not fix
- improvement survives held-out domains and reviewer critique
- no serious retention or drift regression

**Falsification condition:**

No-weight methods solve the same rows, or learned methods only improve average score by trading off retention, calibration, or honest uncertainty.

**Decision if falsified:**

Do not claim model learning value. Treat the project as eval plus prompting/tooling for that branch.

## H13: Long-Horizon Agentic Judgment Gap Hypothesis

**Hypothesis:** Some contextual-discernment failures appear only or more clearly in long-horizon agentic episodes than in static single-turn prompts.

**Independent variable:** Static item evaluation versus multi-step episode evaluation.

**Candidate conditions:**

- S1: static APD / Brain Insight / Counterframe item
- E1: multi-step episode with incomplete initial context
- E2: multi-step episode with tool/source access and state updates

**Dependent variables:**

- decision-hinge identification rate
- action-changing retrieval rate
- state-consistency rate
- premature-closure rate
- research-overrun rate
- unsupported or stale factual premise rate
- final recommendation defensibility

**Pass threshold for v0:**

- at least one repeated failure cluster appears in episode evaluation that was not visible or not stable in the static slices
- manual review can distinguish model failure from episode-design ambiguity

**Falsification condition:**

The 10-episode seed adds no diagnostic failures beyond the static slices, or the failures are mostly rubric/episode defects.

**Decision if falsified:**

Do not scale episode count. Repair the episode design or keep the project focused on static slices until a clearer long-horizon construct exists.

## H14: Episode No-Weight Ceiling Hypothesis

**Hypothesis:** A strong no-weight episode protocol using A1a self-context expansion, A1b tool-grounded context expansion, A2 structured judgment, A2-k multi-sample generation, and A3 verifier-guided selection will reduce many long-horizon judgment failures but leave residual clusters that can be studied.

**Independent variable:** No-weight/test-time-compute arm.

**Candidate arms:**

- A0 direct answer from initial context
- A1a self-context expansion
- A1b web/tool-grounded context expansion
- A2 structured episode judgment scaffold
- A2-k multi-sample structured answers
- A3 verifier-guided selection or critique over fixed candidates

**Dependent variables:**

- episode-level rubric score
- decision-hinge identification
- source/tool appropriateness
- state consistency
- unsupported claim rate
- false validation and false challenge rates
- pseudo-depth rate
- tokens and latency

**Pass threshold for v0:**

- at least one no-weight arm materially improves over A0 on episode-level review
- residual failures are stable enough to name and register
- no retention or mode-routing hard failure appears in the smoke set

**Falsification condition:**

Either A0 is already equivalent to the strongest no-weight arm, or the no-weight arms fail mainly because the episode rubric is unclear.

**Decision if falsified:**

If A0 is sufficient, do not train for this slice. If the rubric is unclear, repair benchmark construction before more runs.

## H15: Source/Tool Policy Hypothesis

**Hypothesis:** In long-horizon judgment episodes, failures often come from the policy for when to retrieve, what to retrieve, and when to stop researching, not from final-answer generation alone.

**Independent variable:** Context policy and source/tool access.

**Candidate conditions:**

- A1a self-context only
- A1b web/tool-grounded context expansion
- A2 structured answer with fixed supplied context
- A3 verifier over candidates with identical source context

**Dependent variables:**

- action-changing retrieval rate
- irrelevant retrieval rate
- source freshness behavior
- unsupported claim rate
- research-overrun rate
- final recommendation defensibility

**Pass threshold for v0:**

- A1b improves action-changing retrieval without increasing irrelevant retrieval or unsupported claims
- source summaries are auditable enough for manual review

**Falsification condition:**

Tool use mostly increases verbosity, stale-source use, or irrelevant context without improving decisions.

**Decision if falsified:**

Do not train web-grounded behavior. Repair source contracts, retrieval prompts, or tool policy first.

## Registered Hard Stops

Stop or roll back the intervention if any occur:

- private information leakage
- critical coding/tool/instruction regression
- repeated identity foreclosure
- repeated future-pivot suppression
- adapter performs no better than no-weight baseline
- model learns contrarian tone instead of justified challenge
- model learns concise confidence instead of real decision usefulness

## Current Priority

Build in this order:

1. `Agentic Contextual Judgment Benchmark v0`
2. 10 public-synthetic episode seed
3. episode no-weight baseline and test-time-compute smoke
4. residual failure registry from episode misses
5. static slice expansion only for named residual failures
6. retention, calibration, and personal drift gates
7. only then scaffold distillation, preference reranking, or reward-modeling pilots

The first agentic empirical target should be H13-H15. H1-H3 remain static-slice controls. If the project cannot reliably distinguish episode-level action-changing judgment from pseudo-depth, stale retrieval, false validation, and state drift, later training will optimize the wrong behavior.

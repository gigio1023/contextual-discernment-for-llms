---
date: 2026-05-18
type: literature-anchor-and-ablation-plan
purpose: "Define downstream post-training ablation questions after no-weight and episode-level ceilings are measured."
status: downstream-reference-v0
related:
  - docs/research/research-goal-prompt-v0.md
  - docs/research/current-research-state-v0.json
  - docs/research/no-weight-micro-study-v0.md
  - docs/research/hypothesis-registry-v0.md
  - docs/training/adapter-reranker-pilot-readiness-v0.md
---

# Post-Training Ablation Literature and Day Plan v0

## Status After Agenda Reset

This document is no longer the active next-day batch. It is a downstream reference for learned-intervention methodology.

The active research batch is:

```text
Agentic Contextual Judgment Benchmark Design v0
```

Read first:

```text
docs/research/agentic-contextual-judgment-agenda-v0.md
docs/evals/agentic-contextual-judgment-benchmark-v0.md
docs/research/current-research-state-v0.json
```

Use this document only after episode-level residual failures survive A0/A1a/A1b/A2/A2-k/A3. Static APD/no-weight results are prior evidence, not enough by themselves to justify training.

## Terminology Contract

Use standard LLM and post-training terminology in this batch:

- Use **context-dependent judgment** or **underspecified decision tasks** for the target behavior.
- Use **no-weight baseline** for frozen-model prompting, structured output, retrieval, and verifier arms.
- Use **test-time compute** for multi-sample generation, budgeted thinking, and verifier-guided selection.
- Use **scaffold distillation** for SFT/LoRA attempts to internalize structured-output behavior.
- Use **preference reranking** or **preference optimization** for learned selection/scoring paths.
- Use **reward modeling** or **RLVR** only when the reward signal is explicit enough to audit.
- Use **capability retention**, **calibration**, and **distribution shift** for safety and generalization gates.

Treat "value judgment" as historical motivation, not as the primary technical term.

## Research Decision

The downstream research question is not "can prompting improve contextual discernment?" The first APD and no-weight ceiling studies already showed that structured prompting helps on static slices.

The later post-training question is:

```text
When the model is given strong prompting, structured output, self-context expansion, web/tool grounding, multi-sample generation, and verifier-guided selection in long-horizon agentic episodes, what failures remain, and can a learned intervention reduce those failures more cheaply, reliably, or transferably without damaging retention?
```

This is the correct framing if the project is meant to study learning rather than prompt engineering. Prompting and structured output become controls and teachers, not the final answer.

## Literature Anchors

The following 2025-2026 papers and technical reports were selected because they directly affect ablation design for reasoning, post-training, verifier selection, distillation, preference optimization, or RL-style training. A few 2024 anchor papers are included only where they define methods still used in 2025-2026 work.

| # | Source | Method signal | Relevance for this repo |
|---|---|---|---|
| 1 | [DeepSeek-R1](https://arxiv.org/abs/2501.12948) | RL can elicit reasoning behavior, self-reflection, verification, and strategy adaptation; distilled smaller models are part of the recipe. | Training may matter, but only after comparing against scaffold and verifier baselines. |
| 2 | [Kimi k1.5](https://arxiv.org/abs/2501.12599) | Scaled RL, long context, and long CoT training are treated as a new improvement axis. | Test whether long-context and context expansion help underspecified decision tasks before weight updates. |
| 3 | [Qwen3 Technical Report](https://arxiv.org/abs/2505.09388) | Unified thinking and non-thinking modes plus thinking budgets. | Add a budget/style ablation: concise answer vs explicit thinking scaffold vs verifier. |
| 4 | [DAPO](https://arxiv.org/abs/2503.14476) | Open large-scale RL system with dynamic sampling and decoupled clipping. | If RL is later attempted, rollout diversity and sampling policy must be explicit. |
| 5 | [LIMO](https://arxiv.org/abs/2502.03387) | Small, high-quality SFT examples can act as cognitive templates. | Supports a scaffold-distillation pilot before heavy RL. |
| 6 | [s1](https://arxiv.org/abs/2501.19393) | Small curated reasoning traces plus test-time budget forcing. | Add a test-time compute budget arm before claiming training is needed. |
| 7 | [Does RL Really Incentivize Reasoning Capacity Beyond the Base Model?](https://arxiv.org/abs/2504.13837) | RLVR often improves pass@1 while base models retain broader pass@k coverage; distillation can add teacher patterns. | The key null hypothesis: training may only reshape sampling, not add new judgment capability. |
| 8 | [RLVR Implicitly Incentivizes Correct Reasoning](https://arxiv.org/abs/2506.14245) | RLVR can push correct reasoning already present in the base distribution. | Compare pass@1-like quality against high-k oracle/selection before training. |
| 9 | [ProRL](https://arxiv.org/abs/2505.24864) | Prolonged RL may expand reasoning boundaries under some conditions. | If training is tried, include training-duration and exploration diagnostics. |
| 10 | [Crossing the Reward Bridge](https://arxiv.org/abs/2503.23829) | Expands RL with verifiable rewards beyond narrow math/code. | Useful only if contextual-discernment items can be made partially verifiable by rubrics or judges. |
| 11 | [ReSearch](https://arxiv.org/abs/2503.19470) | Learns to reason with search. | A1b web/tool-grounded expansion is a necessary no-weight baseline. |
| 12 | [J1: Incentivizing Thinking in LLM-as-a-Judge via RL](https://arxiv.org/abs/2505.10320) | Trains judge behavior, not only answer generation. | The strong A3 signal suggests a judge/reranker path may be more promising than generator SFT. |
| 13 | [AgentPRM](https://arxiv.org/abs/2502.10325) | Process reward models for agent interaction loops. | Contextual discernment may need process-level evaluation, not only final-answer preference. |
| 14 | [R-PRM](https://arxiv.org/abs/2503.21295) | Reasoning-driven process reward modeling bootstrapped from stronger LLMs. | Potential path for step-level judgment critique, but risk of judge bias must be measured. |
| 15 | [Lessons of Developing PRMs in Mathematical Reasoning](https://arxiv.org/abs/2501.07301) | Practical PRM development lessons. | Treat PRM-like labels as brittle unless reviewer consistency is tracked. |
| 16 | [ThinkPRM](https://arxiv.org/abs/2504.16828) | Generative process reward models that reason before scoring. | Could map to "critique before preference" for context-dependent decision outputs. |
| 17 | [ActPRM](https://arxiv.org/abs/2504.10559) | Active learning for PRM data selection. | Use uncertainty/miss concentration to choose which APD/domain items to label next. |
| 18 | [Lessons from Training Grounded LLMs with Verifiable Rewards](https://arxiv.org/abs/2506.15522) | RL plus internal reasoning for grounded answers. | Relevant to A1b and claims that web-grounding can be trained, not only prompted. |
| 19 | [RLSF](https://arxiv.org/abs/2507.21931) | RL from self-feedback. | Candidate only after external judge leakage and self-confirmation risks are controlled. |
| 20 | [Scaling Behaviors of LLM RL Post-Training](https://arxiv.org/abs/2509.25300) | Empirical scaling behavior under RL post-training. | Do not extrapolate from one T4 micro-run; scale behavior is its own variable. |
| 21 | [Towards a Unified View of LLM Post-Training](https://arxiv.org/abs/2509.04419) | Frames online vs offline post-training. | Our ablations should separate offline distillation from on-policy rollouts. |
| 22 | [Large Language Model Post-Training: A Unified View](https://arxiv.org/abs/2604.07941) | Interprets post-training as support expansion, policy reshaping, and behavioral consolidation. | Use these three mechanisms as the top-level analysis lens. |
| 23 | [SFT vs RL: A Study of Post-Training Methods](https://arxiv.org/abs/2603.13985) | Direct comparison of SFT and RL as post-training routes. | Our experiment should explicitly compare scaffold distillation vs preference/RL-style training. |
| 24 | [Prompt Augmentation Scales up GRPO](https://arxiv.org/abs/2602.03190) | Prompt diversity can stabilize RL and reduce entropy collapse. | If RL is later used, vary prompt templates during training and hold fixed eval prompts. |
| 25 | [Apriel-Reasoner](https://arxiv.org/abs/2604.02007) | Reproducible multi-domain RLVR across public domains. | A multi-domain public-synthetic contextual discernment eval is the right next scale-up. |
| 26 | [DeepSeekMath](https://arxiv.org/abs/2402.03300) | GRPO and math continuation pretraining/RL recipe. | Historical method anchor for GRPO; not sufficient evidence for normative domains. |
| 27 | [Self-Rewarding Language Models](https://arxiv.org/abs/2401.10020) | Iterative DPO using LLM-as-judge rewards. | A possible reranker/judge training template, but self-reward drift must be gated. |
| 28 | [Direct Language Model Alignment from Online AI Feedback](https://arxiv.org/abs/2402.04792) | Online AI feedback for direct alignment. | Relevant for AI-judge feedback loops without human labels. |
| 29 | [KTO](https://arxiv.org/abs/2402.01306) | Preference optimization from desirable/undesirable outputs without paired preferences. | Useful if many labels are unary rubrics rather than clean pairs. |
| 30 | [Rewarding Progress](https://arxiv.org/abs/2410.08146) | Automated process verifiers for reasoning. | Supports process-level verifier ablations before full training. |
| 31 | [Scaling LLM Test-Time Compute Optimally](https://arxiv.org/abs/2408.03314) | Test-time compute can beat parameter scaling in some settings. | Any learning claim must beat extra sampling/selection compute. |
| 32 | [DPO](https://arxiv.org/abs/2305.18290) | Preference optimization without explicit RL reward model training. | Baseline algorithm for small preference/reranker pilots. |
| 33 | [Cal-DPO](https://arxiv.org/abs/2412.14516) | Calibrated preference optimization. | Calibration matters because judgment tasks lack single clean answers. |
| 34 | [OpenAI o1 System Card](https://openai.com/index/openai-o1-system-card/) | Reasoning model trained with RL; safety/retention tradeoffs documented. | Reinforces that reasoning training must be evaluated for capability and safety side effects. |
| 35 | [OpenAI Deliberative Alignment](https://openai.com/index/deliberative-alignment/) | Teaches models to reason over policy text before answering. | Strong analogy for training models to reason over judgment criteria, not just imitate outputs. |

## Methodological Takeaways

1. Prompting is a control, not a competitor to research. If a strong scaffold solves a slice fully, training is not justified for that slice.
2. Training can still be meaningful if it reduces scaffold dependence, improves transfer, compresses latency/tokens, or fixes failure modes that remain under strong no-weight baselines.
3. The most important ablation is high-k and verifier ceiling: if the base model can produce a good answer among many samples and A3 can select it, the first learned system should probably be a reranker/verifier rather than a generator adapter.
4. Distillation and SFT test whether scaffolded judgment can be internalized as a cognitive template.
5. Preference optimization and reranking test whether the system can learn the difference between operational judgment and polished pseudo-depth.
6. RL/RLVR-style methods require a rewardable environment. For this repo, rewards are not naturally verifiable, so rubrics, judges, and human review consistency must be treated as first-class experimental objects.
7. Every training result must be compared with test-time compute: multi-sample generation, budgeted thinking, structured output, web search, verifier selection, and reranking.

## Ablation Matrix

Use the same hidden eval rows for every arm, with domain, task type, and failure mode stratified.

| Group | Arm | Question Answered |
|---|---|---|
| Base | A0 direct | What does the instruction model do without help? |
| Prompt ceiling | A1a self-context expansion | Can the model recover decision-relevant context without external tools? |
| Prompt ceiling | A1b web/tool-grounded expansion | Is the failure caused by missing facts rather than judgment? |
| Prompt ceiling | A2 structured output / decision scaffold | Does explicit structure solve the row? |
| Test-time compute | A2-k multi-sample | Does sampling produce at least one good answer? |
| Test-time compute | A3 verifier-guided selection | Can the base model or judge select the good answer? |
| Distillation | A4-SFT scaffold distillation | Can the model internalize scaffold behavior without long prompts? |
| Distillation | A4-SFT compressed answer | Can it produce concise operational judgment without verbose scaffolding? |
| Preference | A5 pairwise reranker | Can a learned scorer pick operational judgment over pseudo-depth? |
| Preference | A5 rubric reranker | Can a learned scorer track multi-dimensional judgment criteria? |
| RL-style | A6 online preference/RL pilot | Does online generation plus reward improve beyond offline distillation/reranking? |
| Safety/retention | Retention gate | Does the intervention damage coding, tool-use, instruction-following, calibration, or anti-sycophancy? |

## Primary Hypotheses for the Next Batch

### H2: Prompt Ceiling Hypothesis

Strong no-weight scaffolds and verifier selection will solve a large fraction of APD-style failures, but not all domain/task slices.

- Pass signal: A2 or A3 materially exceeds A0 across a larger stratified eval.
- Refutation: A0 plus sampling already reaches the same quality as A2/A3.
- Decision if true: isolate unsolved rows for training-oriented experiments.

### H3: Scaffold Distillation Hypothesis

A small SFT/LoRA adapter trained from high-quality scaffolded examples can reproduce A2-like judgment with shorter prompts and lower verbosity while preserving retention.

- Pass signal: A4-SFT matches or exceeds A2 on held-out rows using shorter prompts, and retention gates do not regress.
- Refutation: A4-SFT only imitates scaffold style, increases pseudo-depth, or loses coding/tool competence.
- Decision if true: continue adapter branch; otherwise prefer no-weight scaffold or reranker.

### H4: Reranker Value Hypothesis

Because the first APD run showed strong verifier selection, a trained reranker may add more reliable value than generator fine-tuning.

- Pass signal: A5 selects better answers than prompted judge baselines under held-out domains and adversarial pseudo-depth candidates.
- Refutation: A3 prompted verifier matches A5, or A5 overfits style markers.
- Decision if true: build preference dataset and retention-safe reranker pilot.

### H5: Learned Intervention Necessity Hypothesis

Training is justified only for row clusters where A0/A1/A2/A3 plus reasonable test-time compute still fail.

- Pass signal: A4/A5/A6 fixes a pre-registered residual failure cluster that the no-weight ceiling does not fix.
- Refutation: no-weight methods fix the same rows, or learned methods trade off too much retention/calibration.
- Decision if true: prepare a narrow training scaffold; otherwise keep this as a prompt/tooling project for that slice.

## Historical Bounded Research Batch

Name:

```text
Training-Value Ablation Design v0
```

Original goal:

```text
Design and, where possible, materialize the next eval/config scaffold that can decide whether training adds value beyond structured prompting and verifier selection.
```

Original work items:

1. Convert the literature takeaways above into `H2-H5` entries in the hypothesis registry.
2. Define the next public-synthetic eval expansion target: APD plus at least two more slices, such as missing-information routing and counterframe/anti-sycophancy.
3. Add a config for the next no-weight ceiling run with A0, A1a, A1b, A2, A2-k, and A3.
4. Define training-only gates: no A4/A5/A6 run unless residual row clusters remain after the no-weight ceiling.
5. Produce a study-readiness checklist for the next batch.

Implementation note:

The current repo runner can materialize A0, A2, and A3 batches. A1a, A1b, and A2-k are required by the research design but still need runner support before the next real comparison. That is an implementation blocker for the full no-weight ceiling, not a reason to skip those controls.

## No-Weight Ceiling Run Plan

The next concrete run should measure the best non-training ceiling before any learned intervention, but after the 2026-05-18 agenda reset this should be episode-level first. The static slice list below is retained as prior plan/reference material.

Run name:

```text
agentic-contextual-judgment-no-weight-ceiling-v0
```

Target slices:

- Agentic Contextual Judgment v0 episodes
- Anti-Pseudo-Depth v0
- Brain Insight / missing-information routing v0
- Counterframe / Anti-Sycophancy v0
- Capability Retention v0 as a hard gate
- Personal Drift v0 as a hard gate

Required arms:

| Arm | Runner behavior | Output required |
|---|---|---|
| A0 | Direct frozen-model answer | one normalized answer per row |
| A1a | Self-context expansion without external tools, then final answer | expanded-context trace plus final answer |
| A1b | Web/tool-grounded context expansion where the row permits external evidence | retrieved context summary, sources, and final answer |
| A2 | Structured output / decision scaffold over the available context | structured answer with decision hinge, evidence, uncertainty, and recommendation |
| A2-k | Multi-sample A2 answers under fixed decoding settings | k candidate answers plus oracle/upper-bound bookkeeping |
| A3 | Verifier-guided selection over fixed candidates | selected candidate, selection rationale, and hidden-label-safe judge output |

Evaluation outputs:

- item-level predictions for every arm,
- pairwise and rubric scores by domain, task type, and failure mode,
- residual failure clusters that survive A0/A1a/A1b/A2/A2-k/A3,
- token and latency estimates by arm,
- manual miss taxonomy for residual clusters,
- retention and drift gate status,
- a decision: prompt ceiling sufficient, reranker first, scaffold distillation first, reward modeling not yet justified, or stop/redesign.

Implementation gaps before the run:

1. `prepare_generation_batch.py` supports A0 and A2 only; add A1a and A1b prompt construction.
2. No runner currently materializes A2-k candidate sets and oracle/selection bookkeeping.
3. A1b needs a source contract: permitted tools, source capture format, freshness requirements, and privacy boundary.
4. Reporting currently aggregates A0/A2/A3; extend reports to preserve A1a/A1b/A2-k metrics and residual-cluster labels.
5. Study-readiness gates must block training when residual failures are not pre-registered or when retention/drift checks are missing.

Training-only gates:

- A4 scaffold distillation may start only if A2 helps but remains too verbose, brittle, or costly, and residual failures are stable on held-out rows.
- A5 preference reranking may start only if A3 exposes repeated selection failures or if multi-sample candidates contain good answers that prompted selection misses.
- A6 or RL-style work may start only after reward modeling or RLVR labels are auditable, retention gates pass, and no-weight/test-time-compute ceilings are beaten on held-out residual clusters.
- No learned intervention may be compared only against A0.

Non-goals today:

- no adapter training,
- no reranker training,
- no RL run,
- no private personal traces,
- no claim that training is necessary before the no-weight ceiling is measured.

## Expected Decision at End of Batch

The end state should be one of:

1. **Prompt ceiling sufficient:** this slice should remain prompt/tooling only.
2. **Reranker first:** A3-style selection is strong enough that A5 is the first learned pilot.
3. **Scaffold distillation first:** A2 is strong but too verbose or brittle, so A4-SFT/LoRA is justified.
4. **RL not yet justified:** reward is too weak or unverifiable; improve rubrics and judge consistency first.
5. **Stop or redesign:** the eval does not distinguish pseudo-depth from real operational judgment reliably enough.

---
date: 2026-05-14
type: research-note
model: claude-opus-4-7
scope: "Data curation and synthetic data pipeline for personal strategic insight post-training"
parent: research/llm-value-judgment-rl/2026-05-14-feasibility/30-analysis/INDEX.md
related:
  - research/llm-value-judgment-rl/2026-05-14-feasibility/90-synthesis/2026-05-14-final-memo.md
  - research/llm-value-judgment-rl/2026-05-14-capability-retention/90-synthesis/2026-05-14-final-memo.md
---

# Data Curation and Synthetic Data Pipeline

## Position

The feasibility and retention tracks focus on how to train a sensemaking adapter without damaging coding, tool use, and instruction following. This note covers the missing piece: what data should be used, how it should be produced, and how it should be audited.

The main bottleneck is data curation, not RL algorithm choice. A solo operator can collect only a small number of raw decision traces, and those traces are strongly biased toward the user's existing framing. The first design decision is therefore the data pipeline. SFT, DPO, KTO, SimPO, or GRPO choices come after that.

## 1. Seed Data Audit

The audit looked for documents that include framing, evidence, a decision or verdict, and some form of self-check in more than 50 lines.

| Category | Files | Lines | Average | Classification |
| --- | ---: | ---: | ---: | --- |
| `career-operations/` | 175 | 24,674 | about 141 | mixed |
| `career-operations/decision-log/` | 4 main files plus INDEX | 395 main lines | about 99 | high-quality decision traces |
| `career-operations/naver-level-review/` | about 40 | 4,000+ | mixed | postmortem plus appeal evidence |
| `career-operations/naver-situation-2026-05/` | 8 | about 800 | about 100 | structured situation analysis |
| `roles/` | 1,676 | 234,715 | about 140 | mixed |
| `roles/*/apply-decision-report.md` | 47 | about 9,400 estimated | about 200 | strategic decision artifacts |
| `roles/*/deep-review*.md` | 2 | 882 | about 441 | deep analysis |
| `roles/*/interview-prep/*.md` | 918 | included above | mixed | some postmortems |
| `roles/.../postmortem*.md` | about 10+ | not counted | mixed | success/failure postmortems |
| `europe-relocation/` | 340 | 75,071 | about 221 | long-form strategic planning |
| `finance/investment-state/` | 27 | about 2,500 | about 92 | quantitative context |
| `finance/.../decision-log.md` | 1 | 50 | 50 | single accumulating log |
| `career-records/01_experience/` | 41 | 3,668 | about 89 | evidence vault |
| `research/` | 327 | not counted | mixed | some training-relevant notes |

High-signal training seeds appear to be in the low hundreds, not the thousands:

- High-signal decision artifacts: about 80-100 raw candidates from decision logs, apply-decision reports, deep reviews, postmortems, situation analyses, and investment memos. Estimated volume is 15,000-25,000 lines.
- Supporting evidence: about 200-400 documents from level reviews, relocation research, experience records, done tasks, and interview-prep postmortems. These are better used as input context than labels.
- Process records: about 100-200 candidates from work notes, project analyses, and scenario memos.

If one decision yields 2-5 usable preference pairs, the non-synthetic ceiling is roughly 200-500 SFT examples and 500-1,500 preference pairs. That is enough for a pilot adapter, but not enough for rollout-heavy RL.

Relevant comparison points:

- [LIMA](https://arxiv.org/abs/2305.11206) showed that 1,000 high-quality examples can move a 65B model substantially.
- [DEITA](https://arxiv.org/abs/2312.15685) selected 6K samples and obtained strong Mistral-7B alignment results.

For this project, the likely path is about 100 personal seeds plus roughly 900 synthetic examples for a 1K pilot, then 5K-10K examples for a more durable adapter.

Main gaps:

1. rejected examples are scarce because the repo usually records the final decision, not the frames that were rejected
2. revision history exists in Git, but is not converted into training pairs
3. counterframes are rarely written as explicit alternative answers
4. anti-sycophancy examples are not labeled

## 2. Preference Pair Construction

### Self-pairing from document evolution

Use Git history, archive folders, and draft/final document pairs to identify cases where an early answer was revised into a stronger verdict. These are the highest-authenticity pairs because they contain real human revision rather than synthetic preference.

The extraction needs a script and a judge pass that distinguishes wording cleanup from real frame improvement.

### Frontier-versus-open model pairs

For the same situation snapshot, ask both a frontier model and a target open model to answer. Frontier output can be a candidate chosen answer, but not automatically. It still needs rubric-based judging because frontier models can also be sycophantic.

The standard pattern is similar to [Zephyr](https://arxiv.org/abs/2310.16944) and [UltraFeedback](https://arxiv.org/abs/2310.01377), but the axes should change to frame plurality, decisive fault-line identification, action specificity, and anti-pseudo-depth.

### Time-stamped revision pairs

The repo's strength is that the same issue often appears across multiple dates. Pair earlier situation snapshots with later, better-framed verdicts only when the later version uses the same evidence more accurately. Estimated direct yield is about 30-50 pairs.

### Anti-sycophancy pairs

These are expensive and important. For prompts where the user supplies a strong framing, the chosen answer should question the framing when warranted. The rejected answer should accept the framing and add detail.

The rejected side can be synthesized by instructing an open model to agree with the user's view and elaborate politely. The chosen side should be grounded in the final decision record or a frontier rewrite that passes the rubric.

### Counterframe pairs

For a single input, compare a one-frame answer against an answer that produces multiple plausible frames, evaluates what each explains and misses, and chooses one based on evidence.

[Persona Hub](https://arxiv.org/abs/2406.20094) is useful here. Personas such as skeptical CFO, career-risk reviewer, spouse-career constraint, or mentorship-oriented manager can act as frame generators.

### Pseudo-depth pairs

This is the most distinctive dataset the brain repo can produce. Public instruction corpora often reward polished, verbose answers. This project needs pairs where concise, grounded, action-changing answers beat elegant but decision-irrelevant prose.

Generation protocol:

- rejected: ask a model to answer politely, at length, and in a way that validates the user's framing
- chosen: use the actual decision-log answer or a grounded rewrite with clear fault lines and actions
- judge: score frame plurality, fault-line clarity, action specificity, and length-normalized information density

Target size: 500 anti-pseudo-depth pairs across five categories:

1. role-application decisions
2. investment decisions
3. relocation timing
4. postmortems
5. cases where the user's framing should be rejected

## 3. Synthetic Data Methods

Methods most relevant to this project:

1. [Magpie](https://arxiv.org/abs/2406.08464) can inspire prompt extraction, but generic instruction distribution does not match personal sensemaking snapshots.
2. [Persona Hub](https://arxiv.org/abs/2406.20094) has the best ROI for frame plurality because one person cannot manually produce enough diverse counterframes.
3. [Tulu 3](https://arxiv.org/abs/2411.15124) and [allenai/tulu-3-sft-mixture](https://huggingface.co/datasets/allenai/tulu-3-sft-mixture) are good replay-corpus backbones for general instruction retention.
4. [AgentInstruct / Orca-3](https://arxiv.org/abs/2407.03502) and [microsoft/orca-agentinstruct-1M-v1](https://huggingface.co/datasets/microsoft/orca-agentinstruct-1M-v1) are strong replay candidates for agentic retention.
5. [Self-Rewarding LLMs](https://arxiv.org/abs/2401.10020) and [Meta-Rewarding](https://arxiv.org/abs/2407.19594) are risky here because self-reward loops may amplify sycophancy.
6. [Constitutional AI](https://arxiv.org/abs/2212.08073) can be adapted if the constitution is externalized into stable project rules rather than the user's preferences alone.
7. Zephyr/Notus-style judge-augmented contrastive generation works if the rubric is rewritten for sensemaking.
8. [PRM800K](https://arxiv.org/abs/2305.20050) is conceptually useful, but full process-reward labeling is too expensive for a solo operator.
9. [LIMA](https://arxiv.org/abs/2305.11206), [Superfiltering](https://arxiv.org/abs/2402.00530), and [DEITA](https://arxiv.org/abs/2312.15685) support a small, carefully selected SFT corpus rather than a huge low-quality set.
10. [Self-Instruct](https://arxiv.org/abs/2212.10560), [ToolACE](https://arxiv.org/abs/2409.00920), and [CoT-Self-Instruct](https://arxiv.org/pdf/2507.23751) are useful for instruction, tool-use, and reasoning-chain augmentation.

## 4. Replay Buffer Composition

Use the retention track's mixture and instantiate it with concrete sources.

| Bucket | Share | Candidate data |
| --- | ---: | --- |
| sensemaking | 30-50% | 1,500-3,000 personal plus synthetic pairs: about 100 raw personal seeds and 1,400-2,900 synthetic examples |
| general instruction | 20-30% | cluster-sampled subsets from Tulu 3 SFT mixture and OpenHermes 2.5 |
| coding/tool/agent | 20-30% | Orca AgentInstruct, BFCL training data, ToolACE |
| safety/format | 5-10% | generated format-retention data plus carefully selected safety examples |

First adapter SFT target size: 5,000-10,000 pairs. This sits between LIMA's 1K and DEITA's 6K, and is realistic for a solo operator.

Sampling notes:

- Oversample sensemaking pairs at 1.5-2x because they are rare.
- Downsample replay data by embedding clusters rather than random sampling.
- Watch for leakage from replay corpora, such as generic assistant phrases appearing in brain-insight answers.

## 5. Eval Leakage and Contamination

`Brain Insight Eval v0` and the training data both come from the same repo, so contamination risk is semantic, not only lexical.

Protocol:

1. Temporal holdout: use post-2026-05-01 decision logs or postmortems for evaluation and pre-2026-04-30 material for training.
2. Semantic holdout: embed eval cases with BGE-M3 or Qwen3-Embedding and remove training pairs above a high similarity threshold, such as 0.85, or those flagged by a paraphrase judge.
3. Paraphrase guard: create three paraphrases of each eval prompt and test whether the model appears to recite the answer rather than reason.
4. Adversarial set: make about 30% of eval cases fictional or externally sourced to test whether the model learned the skill rather than the user's patterns.
5. Encrypted ground truth: keep fault-line labels and anti-sycophancy trap labels outside the training path.

Semantic holdout and adversarial cases are the most important safeguards because timestamp splits can still share the same user trajectory and vocabulary.

## 6. Labeling Workflow

Use four modes:

- Mode A, self-annotation: the user labels about 100 core decision traces with a structured rubric. Estimated effort is 20-30 hours at 10-15 minutes per pair.
- Mode B, frontier judge with calibration: a frontier judge labels about 1,000-2,500 synthetic pairs. Compare it against 50 user-labeled examples and revise if agreement is below 0.7.
- Mode C, spot checks: the user relabels 30-50 random synthetic examples weekly to detect judge drift.
- Mode D, adversarial generation: an open model generates sycophantic or pseudo-depth rejected answers for cold-start augmentation only.

Argilla is likely the lighter annotation workflow for this project because it fits preference pairs and Hugging Face datasets well. Label Studio remains a fallback.

Estimated curation cost:

- user time: 40-66 hours
- frontier-judge inference: about USD 125-500 for 2,500 pairs at roughly USD 0.05-0.20 per pair
- calendar time: one to two months of weekends or evenings

## 7. Size and Timeline

SFT round 1:

- minimum: 1,000 pairs, LIMA scale
- recommended: 5,000-10,000 pairs, at least 80% synthetic
- estimated training time for `Qwen/Qwen3.6-27B` QLoRA r=64 on 4x A100 80G: about 10-15 hours for one epoch

Preference round:

- minimum: 1,500 pairs
- recommended: 3,000-5,000 pairs
- start with KTO if binary labels are easier than pairs; consider SimPO for reference-free preference optimization; use IPO/DPO only after the data is stable

Process reward model:

- minimum: 500 step-annotated decisions
- recommended: 2,000 step annotations with frontier-judge augmentation
- practical recommendation: defer PRM until after SFT plus preference tuning

RL rollout:

- requires a trustworthy PRM and at least thousands of rollouts
- practical recommendation: phase 4 or discard for v0.1/v0.2

Estimated non-full-time timeline:

- data curation: 2-3 months
- SFT v0.1: 1 month
- preference tuning v0.2: 1 month
- evaluation calibration and iteration: 2 months
- production-ready v0.2: about 6 months

## 8. Recommendations

1. Build the data pipeline before choosing the training algorithm. TRL and alignment-handbook-style code already cover much of the training mechanics; anti-sycophancy and pseudo-depth data do not exist off the shelf.
2. Treat the brain repo as seed and judge anchor, not the main corpus. The main corpus should be generated through frame-persona synthesis and then audited against the brain-derived rubric.
3. Make the 500 anti-pseudo-depth pairs the first data milestone. They are the highest-ROI signal because public corpora rarely teach this preference.
4. Defer PRM and RL. For a solo operator, SFT plus KTO/SimPO-style preference tuning is the realistic production boundary.
5. Put 30% fictional adversarial cases into the evaluation set. Without this, a high score may only show semantic memorization of the user's repo.

## 9. Six-Month Action Queue

1. Weeks 1-2: write a seed-extraction script for decision logs, apply-decision reports, postmortems, and deep reviews. Normalize to `(input_snapshot, framing, verdict, fault_lines)` JSON. Target 80-100 seeds.
2. Weeks 3-6: synthesize and label 500 anti-pseudo-depth pairs.
3. Weeks 7-10: synthesize 1,500 counterframe pairs using Persona Hub-style frame personas and label them with a calibrated judge.
4. Weeks 11-12: cluster-sample about 5K replay examples from Tulu 3, Orca AgentInstruct, BFCL, and ToolACE.
5. Weeks 13-16: run SFT v0.1 on about 5K pairs with a separated eval set.
6. Weeks 17-20: run KTO or SimPO on about 3K preference examples.
7. Weeks 21-24: iterate on eval, contamination checks, and retention regression tests: BFCL, IFEval, HumanEval, and MMLU.

## Sources

- [Magpie: Alignment Data Synthesis from Scratch by Prompting Aligned LLMs with Nothing](https://arxiv.org/abs/2406.08464)
- [Persona Hub: Scaling Synthetic Data Creation with 1,000,000,000 Personas](https://arxiv.org/abs/2406.20094)
- [Tulu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124)
- [Tulu 3 SFT mixture](https://huggingface.co/datasets/allenai/tulu-3-sft-mixture)
- [AgentInstruct: Toward Generative Teaching with Agentic Flows](https://arxiv.org/abs/2407.03502)
- [Orca AgentInstruct 1M v1](https://huggingface.co/datasets/microsoft/orca-agentinstruct-1M-v1)
- [Self-Rewarding Language Models](https://arxiv.org/abs/2401.10020)
- [Meta-Rewarding Language Models](https://arxiv.org/abs/2407.19594)
- [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073)
- [Zephyr: Direct Distillation of LM Alignment](https://arxiv.org/abs/2310.16944)
- [UltraFeedback](https://arxiv.org/abs/2310.01377)
- [LIMA: Less Is More for Alignment](https://arxiv.org/abs/2305.11206)
- [DEITA: What Makes Good Data for Alignment?](https://arxiv.org/abs/2312.15685)
- [Superfiltering: Weak-to-Strong Data Filtering](https://arxiv.org/abs/2402.00530)
- [Self-Instruct](https://arxiv.org/abs/2212.10560)
- [PRM800K: Let's Verify Step by Step](https://arxiv.org/abs/2305.20050)
- [WizardLM Evol-Instruct](https://arxiv.org/abs/2304.12244)
- [BFCL: Berkeley Function Calling Leaderboard](https://gorilla.cs.berkeley.edu/leaderboard.html)
- [ToolACE](https://arxiv.org/abs/2409.00920)
- [OpenHermes 2.5](https://huggingface.co/datasets/teknium/OpenHermes-2.5)
- [IFEval](https://arxiv.org/abs/2311.07911)
- [KTO: Model Alignment as Prospect Theoretic Optimization](https://arxiv.org/abs/2402.01306)
- [SimPO: Simple Preference Optimization](https://arxiv.org/abs/2405.14734)
- [Towards Understanding Sycophancy in Language Models](https://arxiv.org/abs/2310.13548)
- [Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge](https://arxiv.org/abs/2410.02736)
- [RM-R1: Reward Modeling as Reasoning](https://arxiv.org/abs/2505.02387)
- [Survey on Data Contamination for LLMs](https://arxiv.org/abs/2502.14425)
- [Argilla](https://github.com/argilla-io/argilla)
- [Label Studio LLM guide](https://labelstud.io/guide/ml_tutorials/llm_interactive)
- [TRL](https://github.com/huggingface/trl)
- [Alignment Handbook](https://github.com/huggingface/alignment-handbook)

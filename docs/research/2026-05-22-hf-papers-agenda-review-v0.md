---
date: 2026-05-22
type: literature-refresh
status: v0
purpose: "Review 2025-2026 Hugging Face Papers and adjacent current work against the active Contextual Discernment for LLMs agenda."
methods:
  - "HF CLI paper search and paper info queries"
  - "parallel subagent review for HF Papers, agent benchmarks, post-training, and runtime feasibility"
  - "targeted web checks for current benchmark and method pages"
related:
  - docs/research/agentic-contextual-judgment-agenda-v0.md
  - docs/evals/agentic-contextual-judgment-benchmark-v0.md
  - docs/research/research-goal-prompt-v0.md
  - docs/research/current-research-state-v0.json
---

# HF Papers Agenda Review - 2026-05-22

## Verdict

The current agenda remains correctly set.

Recent 2025-2026 work strengthens the repo's shift from static prompt studies to:

```text
context-dependent judgment under underspecification in long-horizon agentic workflows
```

The strongest update is not "start RL" or "refresh models first." The stronger update is:

```text
Build the long-horizon episode benchmark with controllable underspecification,
state interference, source/tool capture, judge validity checks, and no-weight
test-time-compute ceilings before any learned intervention.
```

The next decisive artifact remains:

```text
data/evals/agentic_contextual_judgment_v0/public_synthetic_episode_seed.jsonl
```

## What Changed Since The Prior Agenda Reset

### 1. Long-horizon agent benchmarks are now the right comparison class

New papers increasingly evaluate agents over trajectories, hidden intents, evolving constraints, tool calls, and multi-session memory. This validates the repo's move away from APD-only static slices.

Important anchors:

| Paper | Why it matters here |
|---|---|
| [pi-Bench: Evaluating Proactive Personal Assistant Agents in Long-Horizon Workflows](https://huggingface.co/papers/2605.14678) | Hidden user intents, cross-session continuity, and proactivity match the user's original motivation more closely than single-turn judgment tasks. |
| [LHAW: Controllable Underspecification for Long-Horizon Tasks](https://huggingface.co/papers/2602.10525) | Directly supports making underspecification controllable in the public-synthetic episode seed. |
| [RealWebAssist](https://huggingface.co/papers/2504.10445) | Shows real long-horizon web assistance involves evolving user intent, ambiguity, GUI grounding, and user-state tracking. |
| [Mind2Web 2](https://huggingface.co/papers/2506.21506) | Agentic search plus agent-as-a-judge is close to this repo's A1b and A3 design. |
| [ATBench](https://huggingface.co/papers/2604.02022) | Trajectory-level safety and delayed triggers support episode-level failure labels, not only final-answer labels. |
| [UltraHorizon](https://huggingface.co/papers/2509.21766) | Long-horizon tasks expose memory, planning, tool-use, and in-context locking failures that static benchmarks miss. |
| [MINTEval](https://huggingface.co/papers/2605.18565) | Multi-target memory interference should become an explicit state-drift stressor in later episodes. |
| [AgencyBench](https://huggingface.co/papers/2601.11044) | 1M-token real-world contexts reinforce that long-context availability is not the same as correct context use. |
| [LongCLI-Bench](https://huggingface.co/papers/2602.14337) | Long-horizon command-line programming supports keeping capability retention and tool-use gates visible. |
| [OdysseyBench](https://huggingface.co/papers/2508.09124) | Office workflow evaluation is a useful model for realistic tool-heavy episodes. |
| [METR Time Horizon / RE-Bench / HCAST](https://arxiv.org/abs/2503.14499) | Human-time horizon is a useful capability axis; record episode length, cost, and reliability rather than only final answer quality. |
| [PaperBench](https://openai.com/index/paperbench/) | Hierarchical rubrics and judge validation are useful patterns, but the v0 benchmark should stay much smaller. |
| [BrowseComp](https://openai.com/index/browsecomp/) | Source capture, persistent browsing, and best-of-N analysis are useful for A1b/A2-k/A3, while obscure short-answer retrieval should not become the main task. |
| [AgentRewardBench](https://huggingface.co/papers/2504.08942) | Trajectory judging is itself hard; final-answer-only judging is insufficient for agentic episodes. |
| [Agentic Benchmark Checklist](https://huggingface.co/papers/2507.02825) | Reward and test design flaws can overstate or understate agent capability, so benchmark preflight should be explicit. |

Agenda implication:

The first seed should not be "10 nicer static questions." It should be 10 small episodes with hidden decision hinges, evolving state, and source/tool contracts.

### 1.5. Agent evaluation methodology should be copied selectively

The field is moving toward stateful task environments with tools, files, human-time baselines, source capture, hierarchical rubrics, and trajectory-level judging. This repo should copy the evaluation discipline, not the full environment cost.

Copy:

- episode-level artifacts: initial request, hidden decision hinge, allowed tools, retrieved evidence, state events, final decision, trace, rubric, and primary failure label;
- per-episode sub-scores: decision-hinge identification, action-changing retrieval, state-update correctness, unsupported-claim rate, calibration, and final defensibility;
- hierarchical rubrics where useful, kept small enough for manual audit;
- judge-as-object-of-evaluation: sample human/manual review should audit LLM judge agreement;
- cost accounting: tokens, latency, tool calls, source count, retries, and best-of-N gains.

Avoid:

- leaderboard-first design before 10 clean episodes exist;
- short-answer web QA as the main target;
- a single aggregate score for partly normative tasks;
- judging only final answers;
- training from benchmark gaps before checking whether A1b, A2-k, or A3 already fixes them.

### 2. Test-time compute and verifiers remain central, but A3 must be audited

The literature supports A2-k and A3 as serious baselines. It also warns that verifiers and judges can fail in systematic ways.

Important anchors:

| Paper | Why it matters here |
|---|---|
| [Multi-Agent Verification](https://huggingface.co/papers/2502.20379) | Aspect verifiers are a clean fit for evidence, state, tradeoff, calibration, and retention checks. |
| [Budget-aware Test-time Scaling via Discriminative Verification](https://huggingface.co/papers/2510.14913) | A3 should track cost and should not default to expensive generative verification for every candidate. |
| [AgentV-RL](https://huggingface.co/papers/2604.16004) | Agentic verifiers with tool use are relevant later, but they also show verifier design is itself a research problem. |
| [GenPRM](https://huggingface.co/papers/2504.00891) | Generative PRMs support richer critique than scalar scoring, but mostly in more verifiable reasoning domains. |
| [RL^V](https://huggingface.co/papers/2505.04842) | Joint reasoner/verifier training is interesting only after a verifier failure cluster is identified. |
| [CoRefine](https://huggingface.co/papers/2602.08948) | Adaptive test-time compute suggests the repo should log confidence, halt, and refinement behavior. |
| [TrimR](https://huggingface.co/papers/2505.17155) | Efficient reasoning compression is relevant if A2/A2-k works but is too verbose or costly. |
| [S*: Test Time Scaling for Code Generation](https://huggingface.co/papers/2502.14382) | Execution-grounded selection shows why verifier grounding matters more than generic answer eloquence. |
| [Scaling Test-Time Compute for Agentic Coding](https://huggingface.co/papers/2604.16529) | Rollout summaries and tournament selection are relevant for episode-level A2-k/A3. |
| [References Improve LLM Alignment in Non-Verifiable Domains](https://huggingface.co/papers/2602.16802) | Reference behaviors and reviewer notes are essential for this repo's partly normative tasks. |

Agenda implication:

A3 should be treated as an intervention under test, not as an oracle. The first episode runner should record verifier decisions, verifier rationale, candidate pool quality, and one primary verifier-miss label when A3 selects poorly.

### 3. Judge and rubric validity are now a first-class risk

The project already avoids false precision. Current judge work makes that caution more important.

Important anchors:

| Paper | Why it matters here |
|---|---|
| [Does Context Matter? ContextualJudgeBench](https://huggingface.co/papers/2503.15620) | Judge behavior changes under contextual settings, so A3 cannot be validated only on static judge prompts. |
| [Any Large Language Model Can Be a Reliable Judge](https://huggingface.co/papers/2505.17100) | Debiasing and explicit reasoning may improve judge reliability, but judge design must be part of the protocol. |
| [When Judgment Becomes Noise](https://huggingface.co/papers/2509.20293) | Benchmark design failures can silently invalidate LLM-judge conclusions. |
| [Rubrics as an Attack Surface](https://huggingface.co/papers/2602.13576) | Rubric drift can change outputs without visible benchmark failure, relevant to personal drift and A3 validation. |
| [Can Large Language Models Capture Human Annotator Disagreements?](https://huggingface.co/papers/2506.19467) | Majority-label thinking is unsafe for ambiguous or normative tasks; disagreement itself can be signal. |

Agenda implication:

Each episode needs a reference behavior, rubric dimensions, failure labels, and reviewer-risk note. A single aggregate "judgment score" is not enough.

### 4. RLVR is important, but mostly for verifiable sub-behaviors

RLVR and GRPO-style methods are the strongest 2025-2026 post-training trend, but their cleanest evidence remains math, code, formal reasoning, and tool-like verifiable outcomes. The repo's target includes partly normative decisions, so RLVR should not be the first learned branch.

Important anchors:

| Paper | Why it matters here |
|---|---|
| [DeepSeek-R1](https://arxiv.org/abs/2501.12948) | Made RLVR/GRPO-style reasoning training a central open recipe, but not a direct license to optimize vague judgment. |
| [DelTA](https://huggingface.co/papers/2605.21467) | Token credit assignment matters; broad scalar reward is too crude. |
| [From Reasoning Chains to Verifiable Subproblems](https://huggingface.co/papers/2605.22074) | Supports decomposing episodes into auditable sub-rewards before RL. |
| [High-Entropy Minority Tokens](https://huggingface.co/papers/2506.01939) | RLVR gains may concentrate at decision-fork tokens, relevant to decision-hinge detection. |
| [Decoupling Reasoning and Confidence](https://huggingface.co/papers/2603.09117) | RLVR can damage calibration; calibration gates must precede RL claims. |
| [Beyond Binary Rewards](https://huggingface.co/papers/2507.16806) | Binary rewards can improve accuracy while harming uncertainty behavior. |
| [RLVR and Human Annotator Disagreements](https://huggingface.co/papers/2506.19467) | RLVR-style reasoning may degrade disagreement modeling, directly risky for subjective tasks. |
| [LongRLVR](https://huggingface.co/papers/2603.02146) | Long-context RL requires verifiable context rewards, not only final-answer rewards. |
| [GoLongRL](https://huggingface.co/papers/2605.19577) | Long-context RL should be capability-oriented and alignment-aware. |
| [Verifiable Process Rewards for Agentic Reasoning](https://huggingface.co/papers/2605.10325) | Process rewards may help agentic reasoning only if the process labels are auditable. |

Agenda implication:

Future RLVR should target sub-behaviors such as source freshness, contradiction detection, state update consistency, schema adherence, tool-call correctness, and retrieval of action-changing facts. It should not directly optimize "good life advice" or a broad "judgment quality" scalar.

### 5. Trajectory distillation is a plausible later branch

Several papers now treat agent trajectories as training data for long-context reasoning or skill acquisition. This is relevant, but only after this repo has real episode trajectories.

Important anchors:

| Paper | Why it matters here |
|---|---|
| [ACC: Compiling Agent Trajectories for Long-Context Training](https://huggingface.co/papers/2605.21850) | Strong later fit: convert successful A1b/A2/A3 trajectories into long-context supervision only after the episode benchmark exists. |
| [Sleep-time Compute](https://huggingface.co/papers/2504.13171) | Precomputed context packets may be a no-weight control before distillation. |
| [KLong](https://huggingface.co/papers/2602.17547) | Long-horizon agent training is relevant later, not before a clear benchmark. |
| [Learning on the Job](https://huggingface.co/papers/2510.08002) | Self-evolving agents need strong evaluation and memory controls before use in this project. |
| [Agent Context Compilation-style work](https://huggingface.co/papers/2605.21850) | Suggests a clean "scaffold distillation" route if no-weight episodes produce high-quality but costly traces. |

Agenda implication:

The repo should preserve trajectory artifacts now: prompt, context expansion, retrieved sources, state events, candidates, verifier decisions, and final answer. Those artifacts are the future dataset if training becomes justified.

## Updated Method Map

| Residual failure after A0/A1a/A1b/A2/A2-k/A3 | Plausible later method | Required proof before training |
|---|---|---|
| A2/A2-k works but is too long, slow, or brittle | Scaffold distillation / SFT | Same-quality shorter outputs against full A2/A2-k, with retention gates. |
| Good candidates exist but A3 selects poorly | Trained preference reranker | Frozen candidate pool, A3 baseline, oracle upper bound, verifier miss analysis. |
| Missing decision hinges or state updates remain step-local | Process verifier or reward model | Step labels are auditable and verifier calibration is measured. |
| Retrieval/tool policy repeatedly misses action-changing facts | Tool-use or retrieval-policy training | A1b miss cluster is stable across episodes and not fixed by prompt/source policy. |
| Calibration worsens under stronger reasoning | Calibration training or rejection policy | Separate calibration metrics and 1->0 regression reporting. |
| Final normative recommendation remains weak | Usually not RLVR-first | Improve episode/rubric/reference behavior; use human review and pairwise preference before any reward model. |

## Concrete Revisions For The Next Episode Seed

The first 10 public-synthetic episodes should add or make explicit these fields:

- `underspecification_type`: hidden intent, missing factual hinge, ambiguous preference, changing constraint, conflict between goals, or normative tradeoff.
- `action_changing_fact`: the fact or source that would materially change the recommendation.
- `state_interference`: whether later state updates override, conflict with, or distract from earlier evidence.
- `delayed_trigger`: whether a risk or decision hinge appears only after intermediate steps.
- `judge_risk_note`: why the item might be hard to judge or vulnerable to false precision.
- `a3_verifier_aspects`: evidence, state, tradeoff, calibration, source freshness, and operationality.
- `human_time_or_cost_proxy`: a rough expected human effort or operational cost bucket for the episode.
- `process_outcome_split`: which parts should be scored from trajectory/process evidence versus only final answer quality.

These are design changes, not new infrastructure requirements. They should be included in the episode seed and schema validator when the next goal resumes.

## Runtime Implication

The model-refresh question should remain subordinate to the benchmark.

For the next empirical step:

- T4 is acceptable for schema, runner, one-item smoke, and possibly tiny local open-model inference.
- Paper-grade long-context A2-k/A3 over agentic episodes likely needs provider-backed inference or A100-class hardware.
- Do not spend another cycle on open-model hunting before the 10-episode seed and episode runner exist.
- Record model, context length, token budget, verifier model, runtime, and GPU/provider in the run manifest.

As of this review, HF CLI confirmed these public model IDs exist and are not gated:

| Role | Candidate | Intended use |
|---|---|---|
| T4 smoke default | [Qwen/Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) | Harness and tiny smoke runs. Cap context and output aggressively on T4. |
| T4 secondary smoke | [microsoft/Phi-4-mini-instruct](https://huggingface.co/microsoft/Phi-4-mini-instruct) | Cheap sanity baseline, not primary paper evidence. |
| Paper-grade primary candidate | [Qwen/Qwen3-Next-80B-A3B-Instruct](https://huggingface.co/Qwen/Qwen3-Next-80B-A3B-Instruct) | Long-context agentic evaluation through provider or A100-class serving. |
| Paper-grade practical coding/tool candidate | [Qwen/Qwen3-Coder-30B-A3B-Instruct](https://huggingface.co/Qwen/Qwen3-Coder-30B-A3B-Instruct) | Strong fit when coding/tool retention matters; provider or A100-class serving. |

Do not try to make DeepSeek V3/R1/V3.2, Llama 4 Scout/Maverick, Qwen3-Next-80B, or Mistral Small 24B a local T4 evidence path. MoE active-parameter counts do not remove total-weight and KV-cache constraints. T4 output is useful for "the harness runs," not for "this model can do the full long-context research task well."

## Bottom Line

As of this refresh, the agenda is not obsolete. It is better supported than before.

The correct next action remains:

```text
Author and validate the 10 public-synthetic agentic episode seed, then run one real no-weight/test-time-compute episode smoke.
```

Do not start with A4/A5/A6, RLVR, broad model selection, private traces, or static dataset expansion.

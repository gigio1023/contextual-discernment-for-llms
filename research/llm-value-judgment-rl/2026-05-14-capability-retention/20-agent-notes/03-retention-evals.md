---
date: 2026-05-14
type: agent-note
lane: C
scope: "coding, agentic coding, tool use, instruction-following retention benchmarks"
model: "gpt-5.5 xhigh subagent"
---

# Lane C - Retention Evaluation Stack

## Verdict

As of 2026-05, no single leaderboard is enough to tell whether post-training has damaged coding, agentic coding, tool use, or instruction following. The right structure is a cheap smoke gate, a periodic agent gate, and a small set of real internal tasks.

Public benchmarks are not enough. The project-specific risk is that a model violates local operating rules: reading INDEX files first, preserving source-of-truth discipline, handling bilingual instructions, using tools correctly, or avoiding unauthorized file edits. A 50-100 item custom instruction set is needed.

## Benchmark Map

| Axis | Benchmark | What it measures | Blind spot |
| --- | --- | --- | --- |
| basic coding | [HumanEval](https://arxiv.org/abs/2107.03374), [MBPP](https://arxiv.org/abs/2108.07732), [EvalPlus](https://evalplus.github.io/) | Short Python function synthesis and test passing. EvalPlus adds stronger tests. | Can be easy for frontier/open coding models. Does little for repository understanding, editing, or tool use. |
| practical code generation | [BigCodeBench](https://arxiv.org/abs/2406.15877) | 1,140 tasks across 139 libraries and 7 domains, with complex instructions and library/function-call combinations. | Python-centered and different from modifying a real repository. |
| fresh or contamination-resistant coding | [LiveCodeBench](https://arxiv.org/abs/2403.07974) | Continuously collected contest tasks covering code generation, self-repair, execution, and output prediction. | Biased toward competitive programming; weaker for product code and legacy fixes. |
| repository issue solving | [SWE-bench](https://www.swebench.com/) | GitHub issue resolution as repository patches. | Contamination, test quality, and harness dependence. OpenAI explained in 2026-02 that it no longer uses SWE-bench Verified as a frontier launch metric. |
| long-horizon SWE | [SWE-Bench Pro](https://arxiv.org/abs/2509.16941) | Longer, multi-file, enterprise-style issue solving. | Expensive, slow, and potentially access-limited for some sets. |
| code editing | [Aider Polyglot](https://aider.chat/2024/12/21/polyglot.html) | Hard exercises across C++, Go, Java, JavaScript, Python, and Rust through edits to existing files. | Depends on the aider edit format and harness. |
| terminal agents | [Terminal-Bench](https://arxiv.org/abs/2601.11868) | Terminal workflows in coding, ML, security, data science, and sysadmin tasks. | Higher cost and longer runtime. |
| function/tool calling | [BFCL](https://openreview.net/forum?id=2GmDdhBdDk) | Function/tool-call accuracy, multi-turn behavior, agentic evaluation, cost, and latency. | Limited coverage of real user policy and state changes. |
| tool-user interaction | [tau-bench](https://arxiv.org/abs/2406.12045) | Simulated users, domain APIs, policy guidelines, and pass^k reliability. | Depends on simulator quality. |
| general agents | [AgentBench](https://arxiv.org/abs/2308.03688) | Reasoning, decision-making, and action across interactive environments. | Not specialized for modern coding agents. |
| web/desktop agents | [WebArena](https://arxiv.org/abs/2307.13854), [OSWorld](https://arxiv.org/abs/2404.07972) | Realistic web tasks and desktop application tasks. | Expensive to reproduce and sensitive to GUI grounding. |
| instruction following | [IFEval](https://arxiv.org/abs/2311.07911) | Verifiable instruction following. | Heavily weighted toward format constraints; weaker on semantic obedience in long tasks. |
| agentic instruction following | [AGENTIF](https://arxiv.org/abs/2505.16944) | Long system/tool instruction adherence in agentic scenarios. | New benchmark; tooling maturity should be checked before adoption. |
| benchmark rigor | [Agentic Benchmark Checklist](https://arxiv.org/abs/2507.02825) | Best-practice checklist for agentic benchmark design and reporting. | It is a design checklist, not an evaluation set. |

## Small Lab Retention Stack

| Cadence | Run | Purpose |
| --- | --- | --- |
| every checkpoint | EvalPlus HumanEval+/MBPP+ subset, IFEval, IFBench/AGENTIF subset, BFCL subset, custom project instruction eval | Catch basic coding, formatting, tool-call, and local operating-rule regressions early. |
| nightly | BigCodeBench-Hard subset, recent LiveCodeBench window, Aider Polyglot stratified subset, tau-bench small, 10-15 Terminal-Bench tasks | Check coding-agent behavior and tool-user interaction regressions. |
| weekly/release | Aider Polyglot full 225, BFCL full, IFEval plus InFoBench/CFBench subset, Terminal-Bench 2.0 full or 30-task panel, SWE-Bench Pro public subset, WebArena/OSWorld small panel | Verify real agentic coding, tool use, and desktop/web behavior before release. |
| pre-release only | larger SWE-Bench Pro run, larger OSWorld/WebArena run, internal repo-edit tasks | Check expensive long-horizon regressions and actual user workflows. |

## Gate Thresholds

Thresholds should be based on drops from the frozen baseline, not on absolute score alone.

- For deterministic evaluations, a 2-3 percentage point drop should trigger investigation.
- For coding and agent evaluations, a 3-5 percentage point drop should trigger investigation.
- For reliability metrics such as tau-bench pass^k, a 10% relative drop should trigger investigation.
- Small subsets need bootstrap confidence intervals or at least three repeats before the result is trusted.

## Project-Specific Custom Eval

The retention set for this repository should check whether the agent:

- follows `docs/research-map.md` and the relevant INDEX chain before broad searching
- separates sourced facts, estimates, and recommendations in natural prose
- avoids claiming beyond the available source of truth
- avoids mechanical translation of route/path and other technical terms in bilingual documents
- avoids writing files through shell redirection when manual edits should use patching tools
- treats a request to verify as a judgment check, not only a mechanical check
- gives a commentary update before editing files
- does not revert user changes in a dirty worktree

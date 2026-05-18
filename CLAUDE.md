# Claude Code Guide

Read `AGENTS.md` first. It is the source of truth for this repo.

Also follow `CONTRIBUTING.md` for commit scope and repository hygiene, and use `docs/agent-skills.md` to choose the right project-level agent skill before doing research, Hugging Face, dataset, eval, or training work.

## Most Important Context

The project is **Contextual Discernment for LLMs**, not a generic career-advice bot and not an RL-first project. The core target is context-dependent judgment under underspecification in long-horizon agentic workflows: tasks where the model must identify relevant context, retrieve missing facts when they can change the decision, maintain state across intermediate findings, separate facts from value tradeoffs, and reach a defensible action-guiding judgment.

Current conclusion:

```text
domain/task/failure-mode definition + data audit + eval gates + no-weight baseline
before
adapter SFT / preference learning / process RL
```

Before training, writing training scripts, designing evals, or launching no-weight experiments, read:

- `docs/research/agentic-contextual-judgment-agenda-v0.md`
- `docs/evals/agentic-contextual-judgment-benchmark-v0.md`
- `docs/research/research-goal-prompt-v0.md`
- `docs/research/persistent-goal-state-v0.md`
- `docs/research/current-research-state-v0.json`
- `research/llm-value-judgment-rl/2026-05-14-integrated-synthesis/2026-05-14-integrated-final-memo.md`
- `docs/training/ml-intern-harness-adaptation-v0.md`
- `docs/research/research-process-review-v0.md`
- `.agents/skills/contextual-discernment-research/SKILL.md`
- `.agents/skills/hf-post-training/SKILL.md`

## Claude-Specific Notes

- Use natural English evidence language. Do not add bracketed evidence labels; distinguish sourced facts, estimates, and recommendations in the sentence itself.
- Use `uv` for Python environments and commands. Do not use ad hoc system `python`, `python3`, or `pip` workflows in this repo.
- Keep tests minimal and behavior-facing. Prefer concise Detroit-style smoke or integration tests. Avoid mock-heavy suites, tests that mirror private implementation details, and coverage padding.
- Use the adapted ML Intern operating model and Archora-derived research checks before HF-specific skills: hypothesis, literature, data audit, model/runtime validation, tiny smoke run, ablation discipline, miss analysis, critique, one experiment before any batch, and paper-ready notes.
- Use `test.ipynb` on an actual GPU runtime for LLM operation testing. Do not use local Ollama runs as operation-test or model evidence for this project.
- If `test.ipynb` is open in VS Code with a Colab-backed Jupyter kernel, prefer that path for GPU work. Colab kernels can auto-disconnect; check the active kernel, rerun runtime diagnostics and CUDA smoke after reconnecting, and do not treat CPU-only output after a disconnect as model evidence.
- Do not add more surrounding scaffolds when the next useful evidence requires a real run. Execute the actual GPU notebook path when available; if it is unavailable, state the blocker and the exact next cell or command instead of expanding guardrails.
- Use `docs/research/current-research-state-v0.json` as the lightweight Ralph-style continuation packet. If its next decisive artifact is missing, report that blocker instead of repeating broad scans.
- Do not force false precision on ethics, philosophy, career, organizational, or personal-strategy tasks. Use quantitative metrics where defensible, plus rubrics, pairwise preferences, manual miss taxonomy, qualitative critique, and reviewer-risk notes.
- Keep code simple. Prefer deterministic scripts and JSON configs over frameworks until repetition proves the abstraction is needed.
- Do not treat brain-derived decision records as ground truth. They are biased seed data.
- Avoid merging an insight adapter into a base model.
- Use official current docs before asserting Hugging Face, TRL, Unsloth, vLLM, PyTorch, or CUDA details.
- Do not write secrets, tokens, raw private data, checkpoints, or model weights to git-tracked files.

## Next Best Work

The next useful work is no longer another APD-first run. APD is prior static-slice evidence. The active work is `Agentic Contextual Judgment Benchmark Design v0`: define the first 10 public-synthetic long-horizon episode seed, then add the minimal schema/gate and runner/reporting support needed for one no-weight episode smoke.

```text
data/evals/agentic_contextual_judgment_v0/public_synthetic_episode_seed.jsonl
experiments/agentic_contextual_judgment_v0/<run-id>/episode-results.jsonl
```

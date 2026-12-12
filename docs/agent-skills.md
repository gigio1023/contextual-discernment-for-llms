# Project skills and tools

[AGENTS.md](../AGENTS.md) defines the research process and runtime requirements. The [state file](research/current-research-state-v0.json) identifies the active experiment. Both Codex and Claude Code read the same two project skills through the [skill index](../.agents/skills/INDEX.md).

- For episode design, paired comparisons, failure analysis and the next experiment, use [contextual-discernment-research](../.agents/skills/contextual-discernment-research/SKILL.md).
- To decide whether a weight update is justified or to review a training configuration, use [hf-post-training](../.agents/skills/hf-post-training/SKILL.md). Check research evidence, training authority, spending and external transfers separately.
- For public benchmarks, use the [evaluation guide](../scripts/evals/README.md#public-benchmarks). For public dataset samples, follow the [dataset audit](training/ml-intern-harness-adaptation-v0.md#dataset-audit-rule).

## Hub run records

Use the installed [Hugging Face CLI](https://huggingface.co/docs/huggingface_hub/guides/cli) for Hub metadata and downloads. Check `hf version` and the relevant subcommand's help first. If the CLI is unavailable, identify the missing dependency before attempting a run.

Record the public Hub ID, repository type, resolved commit SHA, selected files, CLI version and reproducible command in the run manifest or command log. Omit local account paths, access tokens and private identifiers. For a repeat run, use the recorded commit and verify the actual files. A branch name alone cannot identify the original inputs.

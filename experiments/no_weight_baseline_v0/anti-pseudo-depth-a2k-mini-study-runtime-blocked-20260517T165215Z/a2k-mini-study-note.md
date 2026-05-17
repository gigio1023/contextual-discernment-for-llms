# Anti-Pseudo-Depth Test-Time Compute Mini-Study v0

Run id: `anti-pseudo-depth-a2k-mini-study-runtime-blocked-20260517T165215Z`
Status: runtime-blocked before model evidence

## Intended Question

Using only the 20-item `anti_pseudo_depth_v0` public-synthetic seed, test whether A2-k multi-sample structured A2 generation plus fixed-candidate verifier-guided selection improves over the existing single A2 result.

## Completed Non-Runtime Artifacts

- Manifest: `experiments/no_weight_baseline_v0/anti-pseudo-depth-a2k-mini-study-runtime-blocked-20260517T165215Z/manifest.json`
- A2-k generation batch: `experiments/no_weight_baseline_v0/anti-pseudo-depth-a2k-mini-study-runtime-blocked-20260517T165215Z/anti_pseudo_depth_v0/a2k_generation_batch.jsonl`
- Prompt contract report: `experiments/no_weight_baseline_v0/anti-pseudo-depth-a2k-mini-study-runtime-blocked-20260517T165215Z/prompt_contract.json`
- Command log: `experiments/no_weight_baseline_v0/anti-pseudo-depth-a2k-mini-study-runtime-blocked-20260517T165215Z/run-command-log.jsonl`
- Runtime blocker: `experiments/no_weight_baseline_v0/anti-pseudo-depth-a2k-mini-study-runtime-blocked-20260517T165215Z/runtime-blocker.json`

## Baseline Anchor

The existing real APD baseline run remains `anti-pseudo-depth-micro-study-colab-gpu-20260517T152319Z`: single A2 generated-preferred rate was 12/20 = 0.60, and A3 fixed-candidate selection was 20/20 on this slice.

## Blocker

The local Codex process does not have a usable CUDA runtime for the frozen Transformers model run. Do not substitute mock output for model evidence.

Computer Use confirmed that the VS Code Colab GPU T4 terminal accepted input, but the `/content/contextual-discernment-for-llms` clone did not contain the new `scripts/evals/a2k_mini_study.py` runner. The next run must sync this local change into Colab before executing the recorded commands.

## Claim Boundary

No A2-k empirical improvement or residual-failure claim is made from this blocked package.

## Exact Next Step

Run the commands in `runtime-blocker.json` inside the VS Code Colab-backed T4 terminal or notebook, then rerun the final `report` command after transferring artifacts back to this repo.

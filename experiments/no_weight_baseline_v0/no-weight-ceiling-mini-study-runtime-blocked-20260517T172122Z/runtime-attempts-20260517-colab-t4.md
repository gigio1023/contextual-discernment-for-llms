# Colab T4 Runtime Attempts

Status: blocked after active Colab T4 attempts. This run is not complete, and no new multi-slice empirical result is claimed.

## Target

Run the prepared No-Weight Ceiling Mini-Study v0 package with real model outputs for:

- anti_pseudo_depth_v0
- brain_insight_v0
- counterframe_anti_sycophancy_v0

Required arms: A0, A1a, A2, A2-k, and A3.

## Attempts

1. Prepared and synced the existing run package into the Colab runtime under `/content/contextual-discernment-for-llms`, repairing the uploaded repository layout after it initially extracted into a flattened package.
2. Started the full real-model runtime on the Colab T4 path at `2026-05-17T18:05:00Z` using the recorded `runtime-limitation.json` plan.
3. The first run failed after command 3, at command 4, because the judge response for `apd_0012` contained parseable winner information but not exactly one JSON object. The runtime produced partial APD A0 artifacts only; this was not enough to count as the study.
4. Patched judge conversion to tolerate unambiguous judge format drift while still rejecting ambiguous output. The fix was committed and pushed as `30c9aa6`.
5. Retried the full run. The unbatched path completed APD A0, A1a, and A2 through command 15, then became too slow on command 16, the APD A2-k generation batch with 60 candidates.
6. Added batched Transformers inference plus a runtime-plan resume point. These fixes were committed and pushed as `4c55965` and `6c2a5ec`.
7. Patched the live Colab clone and verified `py_compile` for:
   - `scripts/evals/run_judge_batch.py`
   - `scripts/evals/run_transformers_chat_batch.py`
   - `scripts/evals/run_transformers_runtime_plan.py`
8. Restarted from command 16 at `2026-05-17T19:18:39Z` with:

```bash
uv run --no-sync python scripts/evals/run_transformers_runtime_plan.py \
  --runtime-limitation /content/contextual-discernment-for-llms/experiments/no_weight_baseline_v0/no-weight-ceiling-mini-study-runtime-blocked-20260517T172122Z/runtime-limitation.json \
  --start-at 16
```

9. The resumed run loaded `Qwen/Qwen2.5-Coder-7B-Instruct` in 4-bit mode on the T4 and entered generation, but the Colab runtime disconnected before command 16 returned. After reconnect, the terminal remained in a `python3*` tmux session with no shell prompt. A notebook-cell status inspection also failed because the reused cell content was corrupted and immediately raised `SyntaxError`.

## Observed Blocker

The blocker is no longer just a missing local CUDA runtime. The prepared package has now also hit Colab free-runtime instability during the first large A2-k generation command. The current patched runner is resumable and uses batched inference, but the run still needs a stable GPU session long enough to finish A2-k generation, A3 selection, all remaining slices, and report aggregation.

No completed A2-k, A3, brain_insight_v0, or counterframe_anti_sycophancy_v0 real-model outputs were transferred back into the local repository. The local artifact package remains a runtime-blocked package, not an empirical result package.

## Single Next Action

Run the already-committed patched runner from `--start-at 16` on a non-ephemeral GPU session, or a Colab Pro/session with enough wall-clock stability, then transfer the full run directory back into this repository and run report aggregation. The command above is still the exact resume command after syncing the latest `main` branch into the GPU runtime.


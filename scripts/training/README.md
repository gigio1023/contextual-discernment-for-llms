# scripts/training/

Deterministic helpers for Colab and post-training readiness checks.

Current scripts:

- `check_colab_runtime_report.py`: classifies a saved `colab_runtime_report_v0` JSON file as diagnostics-only, smoke-capable, limited-pilot-capable, or serious-pilot-capable.
- `colab_t4_cuda_smoke.py`: runs a small fp16 CUDA matrix-multiplication smoke check so a Colab T4-class runtime proves that it can actually use the GPU.

Example:

```bash
uv run --no-sync python scripts/training/check_colab_runtime_report.py \
  --report /content/contextual_discernment_colab_runtime_report.json \
  --output-file /content/contextual_discernment_colab_runtime_check.json
```

This script does not install packages, call model APIs, or start training.

From a Colab checkout, run the GPU smoke check with:

```bash
uv run --no-sync python scripts/training/colab_t4_cuda_smoke.py \
  --output-file /content/contextual_discernment_colab_t4_cuda_smoke.json
```

This writes a small JSON report with GPU name, memory, elapsed time, peak allocated memory, and blockers. It does not download a model or update weights.

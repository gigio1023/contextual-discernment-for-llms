# docs/training/

Training strategy and model-basis design docs.

Start here before designing datasets or training configs:

- `../research/research-goal-prompt-v0.md`
- `../research/agentic-contextual-judgment-agenda-v0.md`
- `../evals/agentic-contextual-judgment-benchmark-v0.md`
- `model-basis-and-training-targets.md`
- `no-weight-pilot-model-selection-v0.md`
- `no-weight-real-inference-candidates-v0.md`
- `colab-runtime-strategy-v0.md`
- `ml-intern-harness-adaptation-v0.md`
- `adapter-reranker-pilot-readiness-v0.md`
- `reranker-candidate-pool-v0.md`

This project should not start from a raw pretrained base model by default. Treat a strong instruction-tuned, coding-capable model as the frozen base, then improve context-dependent judgment in long-horizon agentic workflows through self-reasoned context expansion, web/tool-grounded context expansion, structured judgment scaffolds, multi-sample test-time compute, verifier-guided selection, rerankers, or unmerged adapters.

Use `../research/research-goal-prompt-v0.md` as the canonical objective and `ml-intern-harness-adaptation-v0.md` as the primary research operating model, not just a Hugging Face training note. They define hypothesis-first research, literature checks, data audit, model/runtime validation, tiny smoke runs, ablation discipline, one experiment before any batch, miss analysis, critique, and paper-ready notes. Hugging Face skills are execution tools under that model.

For Colab, run `test.ipynb` on a T4 GPU first. It now writes both the runtime report and a CUDA smoke report, so the project distinguishes "GPU is visible" from "GPU was actually used." LLM operation testing must use that notebook on an actual GPU runtime, not local Ollama. T4 is a smoke/runtime-constrained path; long-context agentic episode runs may need provider-backed inference or A100-class hardware.

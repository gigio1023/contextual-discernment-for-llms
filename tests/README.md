# tests/

Deterministic tests for research and eval infrastructure.

Testing posture:

- Keep tests minimal and behavior-facing.
- Prefer Detroit-style smoke and integration tests that exercise behavior through public inputs and observable outputs.
- Assert CLI results, files, reports, schemas, and gate decisions rather than private helper call order.
- Avoid mock-heavy tests unless an external boundary cannot be exercised locally.
- Use mocks only for paid providers, network APIs, unavailable GPUs, or similarly unavoidable boundaries.
- Do not write tests that mostly prove the mock, duplicate the implementation, or pass even when the real behavior is broken.
- Do not chase broad coverage metrics for documentation-only or research-note changes.

Add or keep a test only when it protects behavior that could silently corrupt data, scores, reports, gates, privacy boundaries, or experiment decisions.

Expected future tests:

- eval result parsing
- retention regression report generation

Current tests:

- `test_audit_preference_labels.py` validates preference-label source auditing and missing-label blocking.
- `test_build_reranker_candidate_pool.py` validates fixed selection-only reranker candidate-pool construction and default private-row rejection.
- `test_check_decontamination.py` validates train-vs-eval lexical decontamination checks and report output.
- `test_check_colab_runtime_report.py` validates Colab runtime report classification without starting training.
- `test_check_micro_study_evidence_package.py` validates the final run-directory gate for command provenance tied to current manifest batch files, no-weight metadata, current A0/A2/A3 arm prompt definitions, hidden-schema-token blocking, A0/A2/A3 comparison metrics, item results, miss analysis, config and taxonomy provenance, config-aware decision policy, and study readiness.
- `test_finalize_micro_study_package.py` validates the one-command finalizer for reviewed micro-study run directories.
- `test_check_prompt_contract.py` validates provider-bound prompt-contract blocking for hidden eval schema tokens.
- `test_check_pilot_promotion_readiness.py` validates the no-weight to reranker/adapter readiness gate.
- `test_check_preference_dataset_readiness.py` validates quota-aware preference dataset readiness checks for reranker pilots.
- `test_check_preference_workplan_coverage.py` validates authored preference row coverage against materialized workplans.
- `test_check_semantic_overlap.py` validates train/eval segment preparation and embedding cosine overlap reports.
- `test_eval_seed_files.py` validates shared pairwise schema and answer-position coverage across public eval seed files.
- `test_evaluate_pairwise_gold.py` validates the local pairwise eval scorer and the Anti-Pseudo-Depth seed schema.
- `test_materialize_preference_workplan.py` validates public-synthetic preference workplan materialization and private-workplan blocking.
- `test_materialize_reranker_candidate_pool_from_config.py` validates config-driven reranker candidate-pool materialization.
- `test_materialize_no_weight_baseline_run.py` validates no-weight run directory materialization.
- `test_materialize_no_weight_from_config.py` validates config-driven no-weight materialization with a lexical data gate.
- `test_micro_study_review_sheet.py` validates writing and applying human-editable review sheets for manual miss review.
- `test_package_micro_study_evidence_bundle.py` validates ready-run evidence bundle packaging for Colab transfer.
- `test_run_no_weight_mock_smoke.py` validates that the focused config-driven mock run writes the micro-study record and readiness report.
- `test_prepare_pairwise_judge_batch.py` validates hidden-label judge batch preparation and conversion back to candidate labels.
- `test_prepare_reranker_candidate_pool_batch.py` validates label-stripped judge batch preparation from fixed reranker candidate pools.
- `test_prepare_generation_batch.py` validates A0/A2 no-weight generation batch rendering.
- `test_prepare_generated_answer_judge_batch.py` validates generated-answer versus reference-answer judge workflow.
- `test_prepare_micro_study_review_queue.py` validates structured manual-review queue extraction from a completed one-eval micro-study report.
- `test_write_micro_study_item_results.py` validates item-level JSONL and markdown audit output from completed no-weight reports.
- `test_write_micro_study_miss_analysis.py` validates strict miss-analysis summaries from manually reviewed queue rows.
- `test_report_no_weight_baseline.py` validates deterministic no-weight run report generation.
- `test_run_generation_batch.py` validates mock and generic HTTP chat-completions generation runners.
- `test_run_judge_batch.py` validates mock and generic HTTP chat-completions judge runners.
- `test_run_no_weight_http_baseline.py` validates that the real HTTP no-weight runner rejects mock model ids, missing provider token env vars, and prompt-contract leaks before network calls or completed-run artifacts.
- `test_run_transformers_chat_batch.py` validates the CUDA-only Transformers runner's batch schema checks without loading a model locally.
- `test_score_reranker_candidate_pool.py` validates selection-only reranker candidate-pool scoring and exact prediction coverage.
- `test_validate_generation_outputs.py` validates provider-neutral A0/A2 generation output schema and normalization.
- `test_validate_training_jsonl.py` validates SFT/preference training-row schemas and default private-row rejection.

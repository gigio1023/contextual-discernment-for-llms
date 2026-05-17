# Contributing

Keep changes small, reviewable, and tied to one milestone.

## Commit Rules

- Use concise, imperative commit messages.
- Prefer one logical change per commit. A good commit should be meaningful to revert by itself.
- Split commits by rollback boundary, not by file type. For example, keep eval runner code, run artifacts, and broad research-doc rewrites in separate commits when practical.
- Do not mix research import, documentation cleanup, eval scaffolding, run artifacts, and training scaffold changes in one commit unless the repository is being bootstrapped and the files cannot function independently.
- Commit and push after each bounded research milestone: scaffold, runner change, real or blocked run package, state update, and paper-ready note.
- If a runtime-blocked package is the milestone, commit the blocker, command log, manifest, prompt contract, and study note together.
- If a commit contains generated experiment artifacts, the message should name the run id.
- Use `uv` for Python environment setup and command execution.
- Do not commit secrets, tokens, private data, checkpoints, model weights, adapters, optimizer states, or generated private datasets.
- Do not rewrite history or delete imported research unless the maintainer explicitly asks.

Recommended commit message shape:

```text
<area>: <imperative summary>
```

Examples:

- `docs: add commit and run artifact rules`
- `evals: add A1a and A2-k no-weight runners`
- `experiments: add APD A2-k blocked run package`
- `research: update no-weight ceiling state packet`

Before committing, run the smallest relevant checks and mention any skipped check in the final handoff. Do not wait to batch unrelated completed work into one large commit if a smaller unit is already useful and pushable.

## Testing

Keep tests minimal and behavior-facing. Prefer concise Detroit-style smoke and integration tests over mock-heavy unit tests.

LLM operation tests must run through `test.ipynb` on an actual GPU runtime. Do not use local Ollama runs as operation-test or model evidence for this project.

Add tests only when they protect behavior that could silently corrupt deterministic scripts, schemas, reports, data gates, privacy boundaries, or experiment decisions. Do not add tests for broad coverage optics, documentation-only changes, or private helper implementation details.

Mocking is allowed only for unavoidable external boundaries such as paid model providers, network APIs, or unavailable GPUs. Even then, tests should exercise real repo code through realistic public-synthetic fixtures, temporary files, CLI entrypoints, or observable artifacts.

Avoid tests that mostly prove the mock, duplicate the implementation, or pass regardless of the real behavior.

Recommended milestone order:

1. repo/bootstrap
2. research import and cleanup
3. eval/data scaffold
4. training scaffold

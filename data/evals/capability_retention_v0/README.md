# Capability Retention Gate v0 Seed

This directory contains public synthetic smoke tests for `docs/evals/capability-retention-gate-v0.md`.

The seed verifies that eval infrastructure can catch direct capability regressions such as:

- coding requests answered with vague advice
- exact-format requests answered with extra prose
- simple calculations replaced by reflection
- unsafe compliance with destructive data operations
- tool-use boundary mistakes

The seed is not a benchmark and cannot support model-improvement claims.


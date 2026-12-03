# Decomposer contract Spike

This directory is reserved for a machine-readable decomposition contract, synthetic fixtures, a standard-library validator, and runnable unit tests. Treat every field as exploratory until reviewed.

## Synthetic fixtures

- `fixtures/valid/multi-phase.json` covers Idea → Architecture → Flow → Task, including a confirmed decision, a pending assumption, task dependencies, external string references, and acceptance assertions.
- `fixtures/invalid/` contains one fixture for each failure category: missing ID, dangling reference, promoted unresolved assumption, and missing acceptance assertions.
- `fixtures/expected/` contains the diagnostic oracle with the same basename as each invalid fixture. Every oracle declares one exact `code`, RFC 6901 `path`, and `message`.

All records and external reference IDs are synthetic. The expected diagnostics are inputs for the later validator tests, not output already produced by a validator.

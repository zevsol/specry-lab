# Decomposer contract Spike

This directory is reserved for a machine-readable decomposition contract, synthetic fixtures, a standard-library validator, and runnable unit tests. Treat every field as exploratory until reviewed.

## Synthetic fixtures

- `fixtures/valid/multi-phase.json` covers Idea → Architecture → Flow → Task, including a confirmed decision, a pending assumption, task dependencies, external string references, and acceptance assertions.
- `fixtures/invalid/` contains one fixture for each failure category: missing ID, dangling reference, promoted unresolved assumption, and missing acceptance assertions.
- `fixtures/expected/` contains the diagnostic oracle with the same basename as each invalid fixture. Every oracle declares one exact `code`, RFC 6901 `path`, and `message`.

All records and external reference IDs are synthetic. The expected diagnostics are exact oracles for the validator unit tests.

## Standard-library validator

`validator.py` exposes `validate_document(document)`, which returns a list of `code`/`path`/`message` diagnostics without modifying the input. It checks the documented structural subset, stage references, task dependencies, acceptance assertions, and the distinction between confirmed decisions and pending assumptions/questions. It is not a general JSON Schema implementation or an approved Specry API.

Run the tests from the repository root:

```sh
python -I -m unittest discover -s spikes/spike-03-decomposer-contract/tests -v
```

The tests compare every invalid fixture with its complete diagnostic oracle, verify that a pending assumption remains pending and unchanged, and cover an absent assertions field plus a valid forward task dependency. No CLI or external service is involved.

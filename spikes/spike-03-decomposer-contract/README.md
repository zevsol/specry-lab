# Decomposer contract Spike

This directory is reserved for a machine-readable decomposition contract, synthetic fixtures, a standard-library validator, and runnable unit tests. Treat every field as exploratory until reviewed.

## Synthetic fixtures

- `fixtures/valid/multi-phase.json` covers Idea → Architecture → Flow → Task, including a confirmed decision, a pending assumption, task dependencies, external string references, and acceptance assertions.
- `fixtures/invalid/` contains one fixture for each failure category: missing ID, dangling reference, promoted unresolved assumption, and missing acceptance assertions.
- `fixtures/expected/` contains the diagnostic oracle with the same basename as each invalid fixture. Every oracle declares one exact `code`, RFC 6901 `path`, and `message`.

All records and external reference IDs are synthetic. The expected diagnostics are exact oracles for the validator unit tests.

## Standard-library validator

`validator.py` exposes `validate_document(document)`, which returns a list of `code`/`path`/`message` diagnostics without modifying the input. It checks the documented structural subset, stage references, task dependencies, acceptance assertions, and the distinction between confirmed decisions and pending assumptions/questions. It is not a general JSON Schema implementation or an approved Specry API.

## Experimental CLI

Run the CLI from the repository root with one JSON file path:

```sh
python spikes/spike-03-decomposer-contract/cli.py spikes/spike-03-decomposer-contract/fixtures/valid/multi-phase.json
```

The CLI writes a two-space-indented `{"diagnostics": [...]}` JSON object to stdout, preserves the validator's diagnostic order, and uses exit code `0` for no diagnostics, `1` for contract diagnostics, and `2` for argument, read, or JSON parse errors. Input failures use the same JSON envelope. These conventions are local to this replaceable Spike.

`fixtures/cli/` contains a synthetic multi-diagnostic fixture with its exact output oracle and a malformed JSON input. They are separate from the four single-fault fixtures above.

Run the tests from the repository root:

```sh
python -m unittest discover -s spikes/spike-03-decomposer-contract/tests -v
```

The tests compare every single-fault invalid fixture with its complete diagnostic oracle, verify that a pending assumption remains pending and unchanged, and cover an absent assertions field plus a valid forward task dependency. CLI subprocess tests cover valid/invalid exit codes, exact JSON output, repeated multi-diagnostic output order, malformed JSON, missing files, and wrong argument counts. No external service is involved.

# Spec Delta

## Purpose

以本地合成 adapter 明确 CLI 与 HTTP runner 的生命周期、一致性、资源限制和失败恢复语义。

## ADDED Requirements

### Requirement: Reproducible synthetic evidence

The prototype MUST use named, local synthetic fixtures and record enough context to reproduce each observation.

#### Scenario: Replaying a valid case

- **WHEN** a reviewer runs the documented command against a valid fixture
- **THEN** the prototype produces the documented deterministic result without contacting an external service

### Requirement: Bounded and diagnosable failure behavior

The prototype MUST classify invalid and boundary inputs with stable, actionable diagnostics instead of silently accepting them or emitting an opaque failure.

#### Scenario: Invalid case is rejected

- **WHEN** a reviewer runs a fixture containing a documented defect
- **THEN** the output identifies the relevant condition and location when that information is available

### Requirement: Evidence boundaries stay visible

Research findings MUST distinguish repository observations, synthetic experiment results, assumptions, and unresolved product decisions.

#### Scenario: Reading a conclusion

- **WHEN** a reviewer inspects a finding or comparison
- **THEN** the supporting fixture or repository path and the limits of the conclusion are stated

### Requirement: Local tests remain runnable

Every prototype behavior MUST have a local unit test using the project-owned spike directory and standard command.

#### Scenario: Running the spike test suite

- **WHEN** a reviewer runs python -m unittest discover -s spikes/spike-09-runner-reliability/tests -v
- **THEN** the spike tests execute locally and report deterministic pass or failure results

### Requirement: No external side effects

The spike MUST NOT send project data to a network service, invoke a paid API, or depend on an unreviewed remote integration.

#### Scenario: Offline execution

- **WHEN** the documented fixture and unit test commands are run
- **THEN** all required inputs are local and no network credential is required

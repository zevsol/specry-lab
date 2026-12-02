---
name: spike-explorer
description: Execute isolated technical research and throwaway prototypes for Specry without touching production architecture.
---
# Strict Guardrails
1. ONLY create or modify files inside `docs/research/` and `spikes/<spike-id>/`.
2. Focus strictly on decoupling, deterministic validation, and minimal schema design.
3. Every prototype in `spikes/` MUST include runnable unit tests covering edge cases.
4. Execute the test suite and fix all errors before finishing.

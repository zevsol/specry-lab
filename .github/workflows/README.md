# Qoder research workers

After these workflow files are merged into the repository's default branch, start the five `Qoder Worker` workflows from **Actions → Run workflow**. They are independent entry points; dispatching one of each allows five Qoder CLI sessions to run at the same time, subject to the repository or organization Actions runner limit.

| Worker | OpenSpec queue | Output branch | Qoder secrets |
| --- | --- | --- | --- |
| 01 | `spike-01-yaml-projector` | `feat/qoder-worker-01-yaml-projector` | `QODER_TOKEN_1`–`QODER_TOKEN_5` |
| 02 | `spike-02-path-linter` | `feat/qoder-worker-02-path-linter` | `QODER_TOKEN_6`–`QODER_TOKEN_10` |
| 03 | `spike-03-decomposer-contract` | `feat/qoder-worker-03-decomposer-contract` | `QODER_TOKEN_11`–`QODER_TOKEN_15` |
| 04 | `spike-04-capability-runners` | `feat/qoder-worker-04-capability-runners` | `QODER_TOKEN_16`–`QODER_TOKEN_20` |
| 05 | `spike-05-integration-map` | `feat/qoder-worker-05-integration-map` | `QODER_TOKEN_21`–`QODER_TOKEN_25` |

Each worker executes only its assigned `tasks.md`, one task at a time. It starts with its first secret and rotates through the remaining four when Qoder reports an authentication, quota, or rate-limit failure. The five pools do not overlap, so an account is never intentionally shared by two concurrent workers. A worker stops with its current task unchecked when all five credentials in its pool are unavailable.

The default `max_tasks=0` processes the assigned queue until it is complete or the worker reaches its soft runtime limit. A timed run dispatches a continuation using the next available pool slot. Set `max_tasks` to a positive number to cap one run. `start_pool_slot` is normally `1`; the continuation sets it automatically.

Every Qoder call pins the specific `Kimi-K3.1-Pro` model, with `max` reasoning effort and a 1,000,000-token context window. Each worker commits only its own research/prototype paths and queue status to its dedicated branch, then creates or updates a pull request against `main`.

# Qoder research workers

These ten independent workflow_dispatch workflows each own one OpenSpec queue, one output branch, and one non-overlapping pool of eight to ten Qoder seats. They can run concurrently, subject to the repository and organization Actions runner limits.

| Worker | Workflow | OpenSpec queue | Output branch | Qoder secrets |
| --- | --- | --- | --- | --- |
| 01 | qoder-spike-06-yaml-hardening.yml | spike-06-yaml-hardening | feat/qoder-worker-01-yaml-hardening | QODER_TOKEN_1–QODER_TOKEN_5 + Q1–Q4 + QQ1 |
| 02 | qoder-spike-07-path-linter-portability.yml | spike-07-path-linter-portability | feat/qoder-worker-02-path-linter-portability | QODER_TOKEN_6–QODER_TOKEN_10 + Q5–Q8 + QQ2 |
| 03 | qoder-spike-08-decomposer-validator.yml | spike-08-decomposer-validator | feat/qoder-worker-03-decomposer-validator | QODER_TOKEN_11–QODER_TOKEN_15 + Q9–Q12 + QQ3 |
| 04 | qoder-spike-09-runner-reliability.yml | spike-09-runner-reliability | feat/qoder-worker-04-runner-reliability | QODER_TOKEN_16–QODER_TOKEN_20 + Q13–Q16 |
| 05 | qoder-spike-10-integration-evidence.yml | spike-10-integration-evidence | feat/qoder-worker-05-integration-evidence | QODER_TOKEN_21–QODER_TOKEN_25 + Q17–Q20 |
| 06 | qoder-spike-11-topology-benchmarks.yml | spike-11-topology-benchmarks | feat/qoder-worker-06-topology-benchmarks | QODER_TOKEN_26–QODER_TOKEN_30 + Q21–Q24 |
| 07 | qoder-spike-12-dataflow-roundtrip.yml | spike-12-dataflow-roundtrip | feat/qoder-worker-07-dataflow-roundtrip | QODER_TOKEN_31–QODER_TOKEN_35 + Q25–Q28 |
| 08 | qoder-spike-13-unit-identity-migration.yml | spike-13-unit-identity-migration | feat/qoder-worker-08-unit-identity-migration | QODER_TOKEN_36–QODER_TOKEN_40 + Q29–Q31 |
| 09 | qoder-spike-14-ux-validation-kit.yml | spike-14-ux-validation-kit | feat/qoder-worker-09-ux-validation-kit | QODER_TOKEN_41–QODER_TOKEN_45 + Q32–Q34 |
| 10 | qoder-spike-15-project-site.yml | spike-15-project-site | feat/qoder-worker-10-project-site | QODER_TOKEN_46–QODER_TOKEN_50 + Q35–Q39 |

## Credential rotation and parallelism

Each workflow uses its first configured token until Qoder reports an authentication, quota, or rate-limit failure, then rotates through the remaining tokens in that worker's pool. The pools do not overlap. This gives up to ten simultaneous Qoder sessions; each pool's eight to ten members are sequential failover, not simultaneous sessions. Empty secrets are skipped. If a task is in progress when a worker reaches its soft runtime limit, it relays the queue to the next non-empty slot.

Every Qoder call remains pinned to Kimi-K3.1-Pro, max reasoning effort, and a 1,000,000-token context window. The workflows use synthetic/local data and must not call external paid APIs.

## Workload estimate

The previous five queues contained about five tasks per worker, and the user observed roughly 400 credits consumed per account. Scaling the task count by 3,000 / 400 gives about 38 tasks per seat. This wave therefore prepares 342 tasks per worker (19 topics × 18 checkable steps), or 3,420 task rows across 89 seats (about 38.4 rows per seat). The ratio-based baseline is about 3,382 rows, so the queue has roughly 1% headroom for usage variation or uneven account consumption. The 50 existing QODER_TOKEN_* references are retained and Q1–Q39 are added. This is an estimate from one observed run, not a promise that every seat will consume exactly 3,000 credits. Actual usage, task duration, and whether a pool reaches every account in its pool will vary. Check Qoder's account usage during the run.

Three supplemental seats, QQ1–QQ3, are assigned to workers 01–03 in pool slot 10. Each currently has 750 credits. Using the same historical ratio, budget roughly nine task rows per seat (about 27 rows total), with actual consumption varying by task. The existing queues have more than enough unfinished work, so no new queue rows are needed. Run these seats with `start_pool_slot=10` and `max_tasks=0` to let each process its queue until the seat reaches its quota or the queue is complete. This only uses QQ1–QQ3; it does not fall back to earlier pool slots.

## Start the workers

1. Keep the existing QODER_TOKEN_1–QODER_TOKEN_50 and Q1–Q39 secrets; confirm QQ1–QQ3 are also present.
2. For the supplemental seats, dispatch workers 01–03 from main with `max_tasks=0` and `start_pool_slot=10`. This starts each run with its assigned QQ secret.
3. To run the original pools, dispatch the desired worker workflows with `max_tasks=0` and `start_pool_slot=1`; quota failover and timeout relay continue through that worker's pool.
4. Review each worker's branch and pull request before merging. Workers are isolated by output directory and branch.

Do not dispatch a queue until all existing and newly assigned secrets for that worker are present.

## GitHub Pages site

Worker 10 is dedicated to the site. It builds a static, Chinese-first project and research experience under spikes/spike-15-project-site/site/, with local data, accessible navigation, search/filtering, responsive layouts, and synthetic demonstrations. It has no build-time server or external runtime dependency.

After reviewing and merging the site worker's pull request:

1. In repository Settings → Pages, select GitHub Actions as the build and deployment source if it is not already enabled.
2. In Actions, manually run Deploy Specry GitHub Pages from main.

The Pages workflow is workflow_dispatch only. It will not publish on merge, push, or pull request. Static assets must use relative paths so the site works from the repository project-page base path.

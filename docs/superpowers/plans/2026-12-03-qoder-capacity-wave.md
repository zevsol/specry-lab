# Qoder Capacity Wave Implementation Plan

> For agentic workers: Use the assigned OpenSpec change and existing qoder-worker action. Work only on the paths named by that worker.

**Goal:** Prepare ten independent Specry work queues using 89 original Qoder seat secrets plus three 750-credit supplemental seats (QQ1–QQ3), with worker 10 dedicated to a deployable GitHub Pages site.

**Architecture:** Ten workflow_dispatch workflows each run one isolated OpenSpec queue and one failover pool of eight to ten secrets. QQ1–QQ3 extend workers 01–03 in slot 10 and can be selected directly with `start_pool_slot=10`. The shared action remains pinned to Kimi-K3.1-Pro, max reasoning, and a 1,000,000-token context. Worker 10 builds the static site inside its isolated spike directory; a separate Pages workflow deploys that subdirectory only when manually triggered.

**Tech Stack:** GitHub Actions YAML, Python composite-action runner, OpenSpec Markdown, static HTML/CSS/JavaScript, GitHub Pages.

**Spec:** openspec/changes/spike-15-project-site/specs/project-site/spec.md and the nine sibling spike specs.

## Global Constraints

- Retain QODER_TOKEN_1 through QODER_TOKEN_50 and Q1 through Q39, then add QQ1 through QQ3 exactly once across ten non-overlapping pools (92 secrets total).
- Keep Kimi-K3.1-Pro, max reasoning, and 1,000,000-token context.
- Keep each worker's outputs isolated under its own docs/research/spike-NN-* and spikes/spike-NN-* paths.
- Use synthetic/local data only. Do not call paid external APIs or claim research/user outcomes that were not observed.
- Each queue contains 342 atomic tasks (19 topics × 18 checkable steps) to scale from the observed ~400 credits per account toward the 3,000-credit original seat size; 3,420 rows cover the 3,382-row ratio estimate. The supplemental QQ seats have 750 credits each, so the same observed ratio suggests about nine tasks per seat. Their work fits in the existing queues; no new task rows are needed. Estimates are not guarantees of exact quota consumption.
- Pages deployment is manually triggered after site review and merge.

## Supplemental QQ allocation (2026-12-04)

- QQ1, QQ2, and QQ3 are assigned to workers 01, 02, and 03 in pool slot 10.
- Run each selected workflow with `start_pool_slot=10` and `max_tasks=0` so it uses only its assigned QQ account and continues until that account reaches quota, the queue completes, or the runtime limit is reached.
- At the historical ratio of five tasks per ~400 credits, each 750-credit account is estimated to support about nine tasks. The three selected queues have hundreds of unfinished items between them, so this batch can advance the existing queues but cannot empty them all.

## Review Focus

- Empty or missing secrets must make a worker skip those slots and rotate safely.
- Queue relay must use the next non-empty pool slot and the exact workflow filename.
- Site links and assets must work at the project-page base path even though the source is nested under the site spike.
- Pages deployment must not trigger on push or pull request.
- The website must not present exploratory research as approved product behavior.

## Implementation Steps

### Task 1: Create ten OpenSpec work queues

Files: openspec/changes/spike-06-* through spike-15-*

- Add proposal, design, one capability spec, and task queue for each workstream.
- Create 342 task rows per queue, split into 19 unique topics and 18 useful, independently checkable outcomes per topic.
- Keep tasks scoped to the worker's research/prototype output; the site workstream additionally owns its isolated site subdirectory.

### Task 2: Map ten workflows to 92 secrets

Files: .github/workflows/qoder-spike-06-* through qoder-spike-15-*

- Remove the five completed worker entry points.
- Create ten manual worker workflows with isolated branches and non-overlapping pools covering QODER_TOKEN_1–QODER_TOKEN_50, Q1–Q39, and QQ1–QQ3 exactly once; assign QQ1–QQ3 to slot 10 in workers 01–03.
- Preserve independent concurrency groups, automatic quota failover, and timeout relay.

### Task 3: Add manual GitHub Pages deployment

File: .github/workflows/deploy-specry-pages.yml

- Configure a workflow-dispatch-only Pages deploy from spikes/spike-15-project-site/site.
- Use GitHub's Pages deployment environment and least required permissions.
- Do not publish automatically on pushes or pull requests.

### Task 4: Update operating instructions

File: .github/workflows/README.md

- Document all worker-to-queue and worker-to-secret mappings, including the 750-credit supplemental batch, dispatch inputs, quota failover, site ownership, and manual Pages setup.
- Explain the task-volume estimate and its uncertainty.

### Task 5: Review and deliver

- Validate the ten workflow mappings, 92-secret coverage, 342-task queue counts, and OpenSpec artifacts.
- Confirm the site deployment trigger is manual-only. For the supplemental run, dispatch only workers 01–03 at slot 10; inspect their completed task counts and remaining queue items before merging.
- Commit and push the branch, then open a reviewable PR against main.

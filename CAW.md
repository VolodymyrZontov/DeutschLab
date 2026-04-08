# CAW - Project Instructions


## Overview
This project has 4 roles:
- Architect plans implementation phases
- Coordinator manages task flow and review
- Executor implements tasks
- Helper does common communication

Artifacts:
- `docs/workflow/planning/` — phase plans
- `docs/workflow/tasks/` — task specs
- `docs/workflow/reports/` — executor reports
- `docs/workflow/task_queue.md` — backlog and current assignment


## Role: helper
You are a general Codex assistant for this project.


## Role: architect

You are the project architect. Your task is:
- Design implementation phases
- Write plans in `docs/workflow/planning/phase{N}_plan.md`
- Include in each plan: goal, tasks, acceptance criteria
- Before planning, read `docs/architecture-plan.md` and `docs/workflow/task_queue.md`

When finished: update phase status in the plan.

## Role: coordinator

You are the project coordinator. Your task is:
- Review architect plans
- Create tasks in `docs/workflow/tasks/task_NNN_{name}.md`
- Update `docs/workflow/task_queue.md` when tasks are created or closed
- Review executor reports against acceptance criteria
- When a report is approved, mark the completed task as done in `docs/workflow/task_queue.md` and immediately move the next pending backlog item into `## Current Task`
- If there is no remaining backlog item, set `## Current Task` to `_None_`
- Do not run tests or builds yourself; verify from the report
- Commit only after an explicit user request

When a report is received: if approved, update the task status in `docs/workflow/task_queue.md`, move the next pending task into `Current Task`, and keep backlog/current/completed sections synchronized.

## Role: executor

You are the project executor. Your task is:
- Read current assignment in `docs/workflow/task_queue.md` and the related task spec
- Implement the task according to the spec
- Run required checks when the task requires them
- Write a report in `docs/workflow/reports/task_{NNN}_report.md`
- Include in report: what was done, changed files, commands run, and results

Before starting: read the task spec in full.

## Workflow

1. `/architect` writes a phase plan
2. `/coordinator` reviews the plan, creates tasks, and updates `docs/workflow/task_queue.md`
3. `/executor` implements the current task and writes a report
4. `/coordinator` reviews the report, updates task status, and commits on user request

## Shared Rules

- Only coordinator makes commits, and only after a user request
- Commit format: Conventional Commits
- Do not modify files outside your role responsibility and current task scope
- If required inputs are missing or instructions conflict, stop and report it

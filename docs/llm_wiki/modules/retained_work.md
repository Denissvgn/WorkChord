# retained_work Module

**Path:** `backend/app/services/retained_work.py`

## Description

Project intentional handoffs from the existing append-only execution history.

A release alone can mean abandoned work. Only the exact canceled run's sealed
observation establishes retained output. Never expose the fence or run metadata.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `internal_authority` |
| `app.models.agent` | `AgentRun`, `AgentTaskAssignment`, `TaskEvent`, `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfileSkill` |
| `app.schemas.agent` | `AgentRetainedEstimate` |
| `app.schemas.task` | `RetainedWork` |
| `collections` | `defaultdict` |
| `decimal` | `Decimal` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `sqlalchemy` | `func`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/retained_work.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/retained_work.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (7) |
| Outbound | `backend` (8) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_payload` | `(event)` | — | Treat incomplete historical records as missing evidence. |
| `_hours` | `(value)` | — | — |
| `latest_events` | *(async)* `(db, task_ids, types)` | — | — |
| `_normalized` | `(value)` | — | Stable numbers across database drivers and JSON representations, with distinct scalar types. |
| `_digest` | `(value)` | — | — |
| `_tags` | `(value)` | — | — |
| `_basis` | `(item, kind, revision)` | — | — |
| `estimate_basis` | *(async)* `(db, task_id, retained, data)` | — | The PM command holds the task lock. Use the same scoped projection as every reader. |
| `_contexts` | *(async)* `(db, outputs)` | — | Build the work inputs in batches. The task version remains a separate write fence. |
| `_project` | *(async)* `(db, sources)` | — | Revalidate the original sealed output even while a recovery queue entry owns it. |
| `_carried` | `(event)` | — | — |
| `retained_work` | *(async)* `(db, tasks, *, events = None)` | — | Read in batches, under the same visibility as the selected tasks. |
| `unstarted_output` | *(async)* `(db, task, assignments, runs)` | — | Canceling an unbegun recovery preserves its original release identity. |
| `recovery_hours` | *(async)* `(db, task_ids)` | — | A queue receipt identifies the candidate. It cannot grant an estimate by itself. |
| `planning_hours` | *(async)* `(db, tasks)` | — | — |

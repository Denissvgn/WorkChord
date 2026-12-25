# owner_acceptance Module

**Path:** `backend/app/services/owner_acceptance.py`

## Description

Whether a workspace owner did a task's work themselves, so that they may accept it as owner.

Where the project does not require a different review publisher, a signed-in owner or operator may
accept work they executed, with a reason, as an owner override. The recorded history has to show it:
signed-in people took every step that began, resumed or ended the work, and no agent ever executed
any of it. One agent attempt, even a failed or rejected one, keeps the independent review for good,
also when a person finished the work later. A history with a gap, or with a step whose author is not
a signed-in person, keeps it too. Planning is not execution, so an agent that filed the task, wrote
its brief, assigned it, noted something on it or reviewed it does not count.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority`, `may_override_as_owner` |
| `app.models.agent` | `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.autonomy` | `AgentWorkPackage` |
| `app.models.identity` | `Principal` |
| `app.models.recovery` | `TaskDeletionFence` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskProgressRecord`, `TaskReviewRecord` |
| `app.services.manual_provenance_service` | `AGENT_EXECUTION_EVENTS`, `recorded_provenances` |
| `app.services.task_replacement_service` | `replacing` |
| `json` | `json` |
| `sqlalchemy` | `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/owner_acceptance.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/owner_acceptance.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `foreign_execution` | *(async)* `(db, task) -> str \| None` | — | Why this is not only the work of signed-in people, or None when the record shows that it is. |
| `_agent_traces` | *(async)* `(db, task) -> str \| None` | — | What shows other execution without any change of status. |
| `_lifecycle` | *(async)* `(db, task) -> str \| None` | — | Whether signed-in people took every step from planned to the present status, with no step missing. |
| `_fields` | `(payload) -> dict` | — | — |
| `is_recorded_executor` | `(db, task) -> bool` | — | Whether the caller is a signed-in owner or operator and the recorded executor of this task. |
| `is_own_manual_work` | *(async)* `(db, task) -> bool` | — | Whether the caller may accept this work as an owner: they are its recorded executor and only people worked on it. |

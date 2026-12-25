# accepted_prerequisites Module

**Path:** `backend/app/services/accepted_prerequisites.py`

## Description

Prerequisites that are accepted and only wait for their merge.

An assigned verifier's pass on Implemented work whose delivery pull request is not
verified as merged is kept as a pending approval of the exact submitted candidate
(see ``merge_approval_service``). While that approval still describes the work, the
prerequisite is *accepted, awaiting merge*:

- on an assigned agent verifier's approval a dependant may start on it, also where a
  delivery prerequisite would otherwise need the prerequisite closed and accepted; a
  person's or operator's approval lets it start only once the merge is verified and
  the prerequisite closed;
- starting records which prerequisites were accepted but not merged, with the
  approval each start relied on;
- no dependant can be accepted until its prerequisites are closed;
- an iteration that requires merged prerequisites keeps refusing the start;
- when the approval a start relied on is withdrawn or superseded, the dependant is
  flagged. Nothing is reverted: the dependant keeps its status and its dates.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `internal_authority` |
| `app.commands` | `current_command` |
| `app.models.agent` | `TaskEvent` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.refusal_next_steps` | `next_step_for` |
| `app.schemas.gantt` | `GanttTask` |
| `app.schemas.task` | `TaskResponse`, `TaskResponse` |
| `app.services` | `task_approval_service`, `delivery_evidence` |
| `app.services.delivery_merge_gate` | `current_submissions` |
| `app.services.merge_approval_service` | `start_eligible`, `stale_reasons` |
| `functools` | `functools` |
| `json` | `json` |
| `pydantic` | `BaseModel` |
| `sqlalchemy` | `func`, `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `typing` | `Any`, `Iterable`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/accepted_prerequisites.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/accepted_prerequisites.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (18) |
| Outbound | `backend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 28 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PrerequisitesNotClosed](../entities/PrerequisitesNotClosed.md) | 187 | `ValueError` | Accepting work refused while prerequisites it links to are still open. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_latest_approvals` | *(async)* `(db, task_ids: Iterable[int]) -> dict[int, TaskMergeApproval]` | — | — |
| `start_eligible` | `(approval: Optional[TaskMergeApproval]) -> bool` | — | — |
| `_current` | *(async)* `(db, task: Task, approval: Optional[TaskMergeApproval], *, submission = None) -> Optional[TaskMergeApproval]` | — | — |
| `awaiting_merge_approval` | *(async)* `(db, task: Task, *, for_start: bool = False) -> Optional[TaskMergeApproval]` | — | The pending approval that keeps this task accepted, awaiting merge; None otherwise. |
| `awaiting_merge_approvals` | *(async)* `(db, tasks: Iterable[Task], *, for_start: bool = False) -> dict[int, TaskMergeApproval]` | — | The current awaiting-merge approval of each given task that has one (``for_start``: as above). |
| `start_prerequisites` | *(async)* `(db, task: Task) -> list[Task]` | — | The open task prerequisites a start of this task relies on: its links and delivery task prerequisites. |
| `accepted_unmerged` | *(async)* `(db, task: Task) -> list[dict[str, Any]]` | — | The prerequisites this task would start on that are accepted but not merged, with their approvals. |
| `record_start` | *(async)* `(db, task_service, task: Task, entries: list[dict[str, Any]]) -> None` | — | Record which prerequisites a start relied on while they were accepted but not merged. |
| `_latest_start_records` | *(async)* `(db, task_ids: list[int]) -> dict[int, list[dict[str, Any]]]` | — | — |
| `acceptance_flags` | *(async)* `(db, tasks: Iterable[Task], *, approvals: Optional[dict[int, Optional[TaskMergeApproval]]] = None) -> dict[int, list[dict[str, Any]]]` | — | Open work started on an accepted prerequisite whose acceptance was later withdrawn or superseded. |
| `require_closed_prerequisites` | *(async)* `(db, task: Task, *, defer: bool = False) -> None` | — | Refuse accepting a task while a prerequisite it links to is still open. |
| `check_pending_prerequisites` | *(async)* `(db) -> None` | — | Run the closed-prerequisite checks a command deferred, against its final state. |
| `_refuse_open_prerequisites` | *(async)* `(db, task_id: int, authority) -> None` | — | — |
| `response_tree` | `(responses: Iterable[Any]) -> list[Any]` | — | Every response of the given trees, once. |
| `annotate` | *(async)* `(db, responses: Iterable[Any]) -> None` | — | Fill the accepted-awaiting-merge state, prerequisite flags and missing owner approvals on response trees. |
| `_collect` | `(value, nodes, depth = 0)` | — | — |
| `annotate_result` | *(async)* `(db, result)` | — | Annotate every task row a route returns; a returned task model becomes its response first. |
| `with_acceptance_state` | `(endpoint)` | — | Route decorator: fill accepted_awaiting_merge, acceptance flags and delivery_evidence on its task rows. |

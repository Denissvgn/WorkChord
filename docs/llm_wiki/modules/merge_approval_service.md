# merge_approval_service Module

**Path:** `backend/app/services/merge_approval_service.py`

## Description

Record, read and redeem an independent approval that waits for the delivery merge.

An independent pass on work whose delivery pull request is not verified as
merged keeps the task in Implemented. Its evidence is kept as a pending approval
of the exact submitted candidate: *accepted, awaiting merge*.

- An assigned agent verifier's approval: after WorkChord observes the merge of
  that candidate into the intended target, the same reviewer closes the task
  from the receipt. Work that depends on it may start before the merge.
- A person's approval (the independent reviewer) or an operator's (an
  accountable review override with its recorded reason): the task closes when
  WorkChord verifies the merge, under the approver's own current authority, and
  the closure is attributed to the approver. Work that depends on it treats it as
  accepted only once the merge is verified and the task closed.

Either closure records one accepted review on the exact delivery. A receipt is
stale once the task's sealed context (brief, evidence, artifact revision,
status, ...) or its latest submission changed after the approval: provider
observations of the pull request change neither. It is stale as well when the
approval or the submission names no single pull request and full commit: such a
delivery can never be confirmed as merged. A stale receipt never closes
anything.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.commands` | `PlanningConflict`, `current_command` |
| `app.models.agent` | `AgentRun`, `TaskEvent` |
| `app.models.identity` | `LOCAL_PROFILE_ISSUER`, `IdentitySubject`, `Principal` |
| `app.models.task` | `Task` |
| `app.models.task_merge_approval` | `TaskMergeApproval` |
| `app.refusal_next_steps` | `next_step_for` |
| `app.schemas.merge_approval` | `AgentMergeApprovalReceipt` |
| `app.services.accepted_prerequisites` | `PrerequisitesNotClosed` |
| `app.services.delivery_merge_gate` | `DELIVERY_UNIDENTIFIED`, `current_submission`, `identified_submission`, `merge_hold` |
| `app.services.execution_planning_window` | `task_context` |
| `app.services.identity_service` | `acting_principal_id`, `acting_principal_id`, `acting_principal_id`, `IdentityService` |
| `app.services.review_provenance` | `digest` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_service` | `TaskService`, `TaskService` |
| `app.utils.github_links` | `full_commit_sha`, `parse_github_url`, `pull_request_key` |
| `app.utils.time` | `utc_now` |
| `copy` | `copy` |
| `dataclasses` | `dataclasses`, `replace` |
| `logging` | `logging` |
| `sqlalchemy` | `select` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/merge_approval_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/merge_approval_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (11) |
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 26 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [MergeApprovalStale](../entities/MergeApprovalStale.md) | 243 | `PlanningConflict` | A close refused because the approval no longer describes the work, with the next step when resubmitting is due. |
| [_CloseRefused](../entities/CloseRefused.md) | 312 | `Exception` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `stale_reasons` | *(async)* `(db, task, approval: TaskMergeApproval, *, submission = None) -> list[str]` | — | Why this approval can no longer close the task; empty while it still describes the current work. |
| `_approved_delivery` | `(approval: TaskMergeApproval) -> tuple[Optional[str], Optional[str]]` | — | — |
| `_identified` | `(approval: TaskMergeApproval) -> bool` | — | Whether the approval names the pull request and the full commit it approved. |
| `_stale_next_step` | `(task_id: int, reasons: list[str]) -> Optional[dict[str, Any]]` | — | — |
| `receipt` | *(async)* `(db, task, approval: TaskMergeApproval) -> AgentMergeApprovalReceipt` | — | — |
| `latest_for_assignment` | *(async)* `(db, assignment_id: int, actor_id: int) -> Optional[TaskMergeApproval]` | — | — |
| `latest_for_task` | *(async)* `(db, task_id: int) -> Optional[TaskMergeApproval]` | — | — |
| `record_approval` | *(async)* `(db, *, task, assignment, actor, data, candidate, submitted_run, hold) -> TaskMergeApproval` | — | Keep a verified pass of the exact candidate without closing the task. |
| `start_eligible` | `(approval: Optional[TaskMergeApproval]) -> bool` | — | Whether work that depends on the approved task may start before its merge: only on an agent verifier's. |
| `record_held_acceptance` | *(async)* `(db, *, task, data, hold, approver_kind: str, override_reason: Optional[str]) -> tuple[TaskMergeApproval, bool]` | — | Keep a person's or operator's accept of the exact submitted delivery without closing the task. |
| `approval_assignment_identity` | `(assignment) -> dict[str, Any]` | — | The assignment facts that identify the authorization at verdict time. |
| `approval_authorization_digest` | `(approval, assignment) -> str` | — | — |
| `approval_event` | `(approval: TaskMergeApproval, hold: dict[str, Any], *, task_version: int, rationale: str) -> dict[str, Any]` | — | — |
| `require_redeemable` | `(approval: Optional[TaskMergeApproval], reasons: list[str]) -> TaskMergeApproval` | — | — |
| `mark_closed_by_review` | *(async)* `(db, task) -> Optional[TaskMergeApproval]` | — | After an accepting review closed the task, mark that reviewer's pending held acceptance as redeemed. |
| `_approver_authority` | *(async)* `(db, approval: TaskMergeApproval)` | — | The approver's current authority, as its own request would carry it; None for a missing or disabled one. |
| `_refusal_event` | *(async)* `(db, task_id: int, task_version: int, approval: dict, code: str, message: str) -> None` | — | — |
| `_command_snapshot` | `(db)` | — | The command's reservations and deferred work, so a rolled-back close gives back what it took. |
| `_restore_command` | `(db, snapshot) -> None` | — | — |
| `close_on_verified_merge` | *(async)* `(db, task_id: int) -> Optional[TaskMergeApproval]` | — | Close Implemented work from a person's or operator's held acceptance once its merge is verified. |

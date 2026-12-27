# change_task_status

**Entry point:** `change_task_status` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [autonomy_canonical](../modules/autonomy_canonical.md), [commands](../modules/commands.md), and 26 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [identity_service](../modules/identity_service.md)
- [iteration_service](../modules/iteration_service.md)
- [language_service](../modules/language_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [models_identity](../modules/models_identity.md)
- [not_found](../modules/not_found.md)
- [owner_acceptance](../modules/owner_acceptance.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_task](../modules/schemas_task.md)
- [schemas_task_brief](../modules/schemas_task_brief.md)
- [snapshot_service](../modules/snapshot_service.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_merge_approval](../modules/task_merge_approval.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [tasks](../modules/tasks.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as change_task_status
    participant p1 as _close_as_review
    participant p2 as invalid_status_transition_message
    participant p3 as IterationService.get_by_id
    participant p4 as IterationService
    participant p5 as TaskStatusChangeResponse
    participant p6 as _raise_task_version_conflict
    participant p7 as _localized_detail
    participant p8 as _not_found_detail
    participant p9 as resolve_runtime_ui_language
    participant p10 as CascadeUpdateInfo
    participant p11 as TaskBriefService.review
    participant p12 as TaskBriefService.review_or_hold
    participant p13 as entity_not_found_message
    participant p14 as backend_error_message
    participant p15 as TaskBriefService._locked
    participant p16 as RuntimeSettingsService.get_app_settings
    participant p17 as localized
    participant p18 as merge_hold
    participant p19 as TaskBriefService.require_held_acceptance
    participant p20 as record_held_acceptance
    participant p21 as get_settings
    participant p22 as mark_closed_by_review
    participant p23 as scoped_entity_not_found_message
    participant p24 as entity_deleted_message
    participant p25 as current_submission
    participant p26 as TaskBriefService.held_acceptance_approver
    participant p27 as RuntimeSettingsService.resolve
    participant p28 as GitHubReconciliationService._pull_links
    participant p29 as any
    participant p30 as service.get_by_id
    p0->>p1: _close_as_review
    p0->>p2: invalid_status_transition_message
    p0->>p3: IterationService.get_by_id
    p0->>p4: IterationService
    p0->>p5: TaskStatusChangeResponse
    p0->>p6: _raise_task_version_conflict
    p0->>p7: _localized_detail
    p0->>p8: _not_found_detail
    p0->>p9: resolve_runtime_ui_language
    p0->>p10: CascadeUpdateInfo
    p1->>p11: TaskBriefService.review
    p11->>p12: TaskBriefService.review_or_hold
    p8->>p13: entity_not_found_message
    p7->>p14: backend_error_message
    p12->>p15: TaskBriefService._locked
    p9->>p16: RuntimeSettingsService.get_app_settings
    p13->>p17: localized
    p12->>p18: merge_hold
    p12->>p19: TaskBriefService.require_held_acceptance
    p12->>p20: record_held_acceptance
    p9->>p21: get_settings
    p12->>p22: mark_closed_by_review
    p14->>p23: scoped_entity_not_found_message
    p14->>p24: entity_deleted_message
    p18->>p25: current_submission
    p19->>p26: TaskBriefService.held_acceptance_approver
    p16->>p27: RuntimeSettingsService.resolve
    p18->>p28: GitHubReconciliationService._pull_links
    p0-->>p29: any(...)
    p0-->>p30: service.get_by_id(task_id)
```

> Call sequence diagram shows 30 of 384 interactions; 354 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 84 (83 omitted); unresolved 1 of 152 (151 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/tasks.py:_close_as_review` | 3 | - | unresolved | 3 |
| `backend/app/routers/tasks.py:_close_as_review` | 3 | - | external | 7 |
| `backend/app/services/task_brief_service.py:TaskBriefService._locked` | 10 | - | unresolved | 4 |
| `backend/app/services/task_brief_service.py:TaskBriefService._locked` | 10 | [backend/app/utils/not_found.py](../modules/not_found.md) | internal | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService._locked` | 10 | [backend/app/services/snapshot_service.py](../modules/snapshot_service.md) | internal | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService.review_or_hold` | 9 | - | unresolved | 5 |
| `backend/app/services/task_brief_service.py:TaskBriefService.review_or_hold` | 9 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService.review_or_hold` | 9 | - | external | 1 |
> Omission summary shows 8 of 114 groups; 106 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 149; effect analysis evaluated: 113, partial: 3, unavailable: 33. Counts include steps omitted from the displayed trace.

Collector observations for 116 source steps with known totals: observed: 569, emitted: 541, omitted: 28. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `change_task_status` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `any` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_close_as_review` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `(…).strip (backend/app/routers/tasks.py:_close_as_review)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr (backend/app/routers/tasks.py:_close_as_review)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `', '.join (backend/app/routers/tasks.py:_close_as_review)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/tasks.py:_close_as_review)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskBriefService.review` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `TaskBriefService.review_or_hold` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `TaskBriefService._locked` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.tasks._lock_task_scope` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.tasks.get_by_id` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. change_task_status"]
    s2["2. any"]
    s3["3. _close_as_review"]
    s4["4. (…).strip (backend/app/routers/tasks.py:_close_as_review)"]
    s5["5. getattr (backend/app/routers/tasks.py:_close_as_review)"]
    s6["6. ', '.join (backend/app/routers/tasks.py:_close_as_review)"]
    s7["7. HTTPException (backend/app/routers/tasks.py:_close_as_review)"]
    s8["8. TaskBriefService.review"]
    s9["9. TaskBriefService.review_or_hold"]
    s10["10. TaskBriefService._locked"]
    s11["11. self.tasks._lock_task_scope"]
    s12["12. self.tasks.get_by_id"]
    s1 -. "any(...)" .-> s2
    s1 -->|"_close_as_review(task_id, data, db)"| s3
    s3 -. "(…).strip (backend/app/routers/tasks.py:_close_as_review)(data not statically known)" .-> s4
    s3 -. "getattr (backend/app/routers/tasks.py:_close_as_review)(data.status, 'value', data.status)" .-> s5
    s3 -. "', '.join (backend/app/routers/tasks.py:_close_as_review)(missing)" .-> s6
    s3 -. "HTTPException (backend/app/routers/tasks.py:_close_as_review)(status_code=422, detail=[...])" .-> s7
    s3 -->|"TaskBriefService.review(task_id, TaskReviewWrite(...))"| s8
    s8 -->|"TaskBriefService.review_or_hold(task_id, data, hold_on_merge=False)"| s9
    s9 -->|"TaskBriefService._locked(task_id, data.expected_version)"| s10
    s10 -. "self.tasks._lock_task_scope(task_id)" .-> s11
    s10 -. "self.tasks.get_by_id(task_id)" .-> s12
    click s1 "../modules/tasks.md"
    click s3 "../modules/tasks.md"
    click s8 "../modules/task_brief_service.md"
    click s9 "../modules/task_brief_service.md"
    click s10 "../modules/task_brief_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `change_task_status` | `task_id: int`, `data: TaskStatusChange`, `service: Annotated[TaskService, Depends(get_task_service)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `TaskVersionConflictError`, `status`, `status`, `status` | - | `TaskStatusChangeResponse(...)`, `TaskStatusChangeResponse(...)` |
| `any` | - | - | - | - |
| `_close_as_review` | `task_id: int`, `data: TaskStatusChange`, `db: AsyncSession` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `status`, `status`, `status` | - | - |
| `(…).strip (backend/app/routers/tasks.py:_close_as_review)` | - | - | - | - |
| `getattr (backend/app/routers/tasks.py:_close_as_review)` | - | - | - | - |
| `', '.join (backend/app/routers/tasks.py:_close_as_review)` | - | - | - | - |
| `HTTPException (backend/app/routers/tasks.py:_close_as_review)` | - | - | - | - |
| `TaskBriefService.review` | `task_id: int`, `data: TaskReviewWrite` | - | - | `task` |
| `TaskBriefService.review_or_hold` | `task_id: int`, `data: TaskReviewWrite`, `hold_on_merge: bool` | `self.db`, `self.db`, `self.db` | - | `(...)`, `(...)` |
| `TaskBriefService._locked` | `task_id`, `version` | - | - | `task` |
| `self.tasks._lock_task_scope` | - | - | - | - |
| `self.tasks.get_by_id` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| change_task_status | any | 977 | `any(...)` |
| change_task_status | _close_as_review | 978 | `_close_as_review(task_id, data, db)` |
| _close_as_review | (…).strip (backend/app/routers/tasks.py:_close_as_review) | 933 | `(value or '').strip(data not statically known)` |
| _close_as_review | getattr (backend/app/routers/tasks.py:_close_as_review) | 934 | `getattr(data.status, 'value', data.status)` |
| _close_as_review | ', '.join (backend/app/routers/tasks.py:_close_as_review) | 937 | `', '.join(missing)` |
| _close_as_review | HTTPException (backend/app/routers/tasks.py:_close_as_review) | 938 | `HTTPException(status_code=422, detail=[...])` |
| _close_as_review | TaskBriefService.review | 940 | `TaskBriefService(db).review(task_id, TaskReviewWrite(...))` |
| TaskBriefService.review | TaskBriefService.review_or_hold | 664 | `self.review_or_hold(task_id, data, hold_on_merge=False)` |
| TaskBriefService.review_or_hold | TaskBriefService._locked | 702 | `self._locked(task_id, data.expected_version)` |
| TaskBriefService._locked | self.tasks._lock_task_scope | 442 | `self.tasks._lock_task_scope(task_id)` |
| TaskBriefService._locked | self.tasks.get_by_id | 443 | `self.tasks.get_by_id(task_id)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `change_task_status` | `any` | 977 |
| unresolved_call | `_close_as_review` | `(value or '').strip` | 933 |
| external_call | `_close_as_review` | `getattr` | 934 |
| unresolved_call | `_close_as_review` | `', '.join` | 937 |
| external_call | `_close_as_review` | `HTTPException` | 938 |
| unresolved_call | `TaskBriefService._locked` | `self.tasks._lock_task_scope` | 442 |
| unresolved_call | `TaskBriefService._locked` | `self.tasks.get_by_id` | 443 |
| step_limit | `change_task_status` | `first 12 steps` | 0 |
| truncated_flow | `change_task_status` | `depth limit` | 0 |

## Behavior

Applies one validated transition with the caller's expected version. Starting planned work moves its forecast to the actual start and keeps its length. When a non-automatic change moves the task's end date later, `TaskStatusService.cascade_update_dependents` moves every planned task reachable through planned dependents later by the same number of days, under internal authority. It walks the dependency graph breadth-first and visits each task once, so a task reached by several paths moves once and appears once in the status log's `affected_task_ids`. Each moved task gets one `dates_cascaded` event naming the predecessor it was first reached through, and its queued assignments are rebound to the new version. Work that is not planned stops the walk. An earlier end date moves no dependents.

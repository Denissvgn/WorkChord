# change_task_status

**Entry point:** `change_task_status` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [config](../modules/config.md), [iteration_service](../modules/iteration_service.md), [language_service](../modules/language_service.md), [schemas_task](../modules/schemas_task.md), and 4 more

**Complete modules touched:**

- [config](../modules/config.md)
- [iteration_service](../modules/iteration_service.md)
- [language_service](../modules/language_service.md)
- [schemas_task](../modules/schemas_task.md)
- [schemas_task_brief](../modules/schemas_task_brief.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [tasks](../modules/tasks.md)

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
    participant p11 as entity_not_found_message
    participant p12 as backend_error_message
    participant p13 as RuntimeSettingsService.get_app_settings
    participant p14 as localized
    participant p15 as get_settings
    participant p16 as scoped_entity_not_found_message
    participant p17 as entity_deleted_message
    participant p18 as RuntimeSettingsService.resolve
    participant p19 as TaskBriefService
    participant p20 as TaskReviewWrite
    participant p21 as normalize_language
    participant p22 as RuntimeSettingsService
    participant p23 as Settings
    participant p24 as RuntimeSettingsService._definition
    participant p25 as RuntimeSettingsService._row
    participant p26 as RuntimeSettingsService._decrypt_secret
    participant p27 as RuntimeSettingsService._coerce
    participant p28 as RuntimeSettingsService._env_value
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
    p8->>p11: entity_not_found_message
    p7->>p12: backend_error_message
    p9->>p13: RuntimeSettingsService.get_app_settings
    p11->>p14: localized
    p9->>p15: get_settings
    p12->>p16: scoped_entity_not_found_message
    p12->>p17: entity_deleted_message
    p13->>p18: RuntimeSettingsService.resolve
    p1->>p19: TaskBriefService
    p1->>p20: TaskReviewWrite
    p9->>p21: normalize_language
    p9->>p22: RuntimeSettingsService
    p15->>p23: Settings
    p18->>p24: RuntimeSettingsService._definition
    p18->>p25: RuntimeSettingsService._row
    p18->>p26: RuntimeSettingsService._decrypt_secret
    p18->>p27: RuntimeSettingsService._coerce
    p18->>p28: RuntimeSettingsService._env_value
    p0-->>p29: any(...)
    p0-->>p30: service.get_by_id(task_id)
```

> Call sequence diagram shows 30 of 172 interactions; 142 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 50 (49 omitted); unresolved 1 of 76 (75 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/tasks.py:_close_as_review` | 3 | - | unresolved | 4 |
| `backend/app/routers/tasks.py:_close_as_review` | 3 | - | external | 7 |
| `backend/app/routers/tasks.py:_close_as_review` | 3 | [backend/app/routers/tasks.py](../modules/tasks.md) | internal | 3 |
| `backend/app/routers/tasks.py:_raise_task_version_conflict` | 11 | - | external | 1 |
| `backend/app/routers/tasks.py:_raise_task_version_conflict` | 11 | - | unresolved | 1 |
| `backend/app/routers/tasks.py:_not_found_detail` | 18 | [backend/app/services/language_service.py](../modules/language_service.md) | internal | 1 |
| `backend/app/services/language_service.py:normalize_language` | 20 | - | unresolved | 2 |
| `backend/app/services/language_service.py:normalize_language` | 20 | - | external | 1 |
> Omission summary shows 8 of 31 groups; 23 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 47; effect analysis evaluated: 37, partial: 1, unavailable: 9. Counts include steps omitted from the displayed trace.

Collector observations for 38 source steps with known totals: observed: 196, emitted: 170, omitted: 26. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `change_task_status` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `any` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_close_as_review` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `(…).strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr (backend/app/routers/tasks.py:_close_as_review)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `', '.join` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/tasks.py:_close_as_review)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskBriefService(…).review` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskBriefService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `TaskReviewWrite` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_raise_task_version_conflict` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `HTTPException (backend/app/routers/tasks…ise_task_version_conflict)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. change_task_status"]
    s2["2. any"]
    s3["3. _close_as_review"]
    s4["4. (…).strip"]
    s5["5. getattr (backend/app/routers/tasks.py:_close_as_review)"]
    s6["6. ', '.join"]
    s7["7. HTTPException (backend/app/routers/tasks.py:_close_as_review)"]
    s8["8. TaskBriefService(…).review"]
    s9["9. TaskBriefService"]
    s10["10. TaskReviewWrite"]
    s11["11. _raise_task_version_conflict"]
    s12["12. HTTPException (backend/app/routers/tasks…ise_task_version_conflict)"]
    s1 -. "any(...)" .-> s2
    s1 -->|"_close_as_review(task_id, data, db)"| s3
    s3 -. "(…).strip(data not statically known)" .-> s4
    s3 -. "getattr (backend/app/routers/tasks.py:_close_as_review)(data.status, 'value', data.status)" .-> s5
    s3 -. "', '.join(missing)" .-> s6
    s3 -. "HTTPException (backend/app/routers/tasks.py:_close_as_review)(status_code=422, detail=[...])" .-> s7
    s3 -. "TaskBriefService(…).review(task_id, TaskReviewWrite(...))" .-> s8
    s3 -->|"TaskBriefService(db)"| s9
    s3 -->|"TaskReviewWrite(…)"| s10
    s3 -->|"_raise_task_version_conflict(exc)"| s11
    s11 -. "HTTPException (backend/app/routers/tasks…ise_task_version_conflict)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s12
    click s1 "../modules/tasks.md"
    click s3 "../modules/tasks.md"
    click s9 "../modules/task_brief_service.md"
    click s10 "../modules/schemas_task_brief.md"
    click s11 "../modules/tasks.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `change_task_status` | `task_id: int`, `data: TaskStatusChange`, `service: Annotated[TaskService, Depends(get_task_service)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `TaskVersionConflictError`, `status`, `status`, `status` | - | `TaskStatusChangeResponse(...)`, `TaskStatusChangeResponse(...)` |
| `any` | - | - | - | - |
| `_close_as_review` | `task_id: int`, `data: TaskStatusChange`, `db: AsyncSession` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `status`, `status`, `status` | - | - |
| `(…).strip` | - | - | - | - |
| `getattr (backend/app/routers/tasks.py:_close_as_review)` | - | - | - | - |
| `', '.join` | - | - | - | - |
| `HTTPException (backend/app/routers/tasks.py:_close_as_review)` | - | - | - | - |
| `TaskBriefService(…).review` | - | - | - | - |
| `TaskBriefService` | - | - | - | - |
| `TaskReviewWrite` | - | - | - | - |
| `_raise_task_version_conflict` | `exc: TaskVersionConflictError` | `status` | - | - |
| `HTTPException (backend/app/routers/tasks…ise_task_version_conflict)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| change_task_status | any | 977 | `any(...)` |
| change_task_status | _close_as_review | 978 | `_close_as_review(task_id, data, db)` |
| _close_as_review | (…).strip | 933 | `(value or '').strip(data not statically known)` |
| _close_as_review | getattr (backend/app/routers/tasks.py:_close_as_review) | 934 | `getattr(data.status, 'value', data.status)` |
| _close_as_review | ', '.join | 937 | `', '.join(missing)` |
| _close_as_review | HTTPException (backend/app/routers/tasks.py:_close_as_review) | 938 | `HTTPException(status_code=422, detail=[...])` |
| _close_as_review | TaskBriefService(…).review | 940 | `TaskBriefService(db).review(task_id, TaskReviewWrite(...))` |
| _close_as_review | TaskBriefService | 940 | `TaskBriefService(db)` |
| _close_as_review | TaskReviewWrite | 940 | `TaskReviewWrite(expected_version=data.expected_version, brief_revision=data.brief_revision, artifact_revision=data.artifact_revision, verdict='accept', reason=data.reason, evidence=data.evidence)` |
| _close_as_review | _raise_task_version_conflict | 944 | `_raise_task_version_conflict(exc)` |
| _raise_task_version_conflict | HTTPException (backend/app/routers/tasks…ise_task_version_conflict) | 61 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |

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
| unresolved_call | `_close_as_review` | `TaskBriefService(db).review` | 940 |
| external_call | `_raise_task_version_conflict` | `HTTPException` | 61 |
| step_limit | `change_task_status` | `first 12 steps` | 0 |
| truncated_flow | `change_task_status` | `depth limit` | 0 |

## Behavior

Applies one validated transition with the caller's expected version. Closing records acceptance, so a plain change to `closed` is refused: a request that carries `brief_revision`, `artifact_revision` and `evidence` (with `expected_version` and `reason`) is routed to the review command and records the same acceptance as `POST /api/tasks/{task_id}/review` with an accept verdict; review fields on a non-closing change are rejected (422). Acceptance also needs a verified merge of the delivery pull request and closed prerequisites, judged when the command finishes (`prerequisites_not_closed`, 409).

Starting planned work moves its forecast to the actual start and keeps its length. A start may rely on a prerequisite that is accepted and awaiting its merge; the start then records which prerequisites and approvals it relied on. When a non-automatic change moves the task's end date later, `TaskStatusService.cascade_update_dependents` moves every planned task reachable through planned dependents later by the same number of days, under internal authority. It walks the dependency graph breadth-first and visits each task once, so a task reached by several paths moves once and appears once in the status log's `affected_task_ids`. Each moved task gets one `dates_cascaded` event naming the predecessor it was first reached through, and its queued assignments are rebound to the new version. Work that is not planned stops the walk. An earlier end date moves no dependents. Responses carry each task's acceptance state.

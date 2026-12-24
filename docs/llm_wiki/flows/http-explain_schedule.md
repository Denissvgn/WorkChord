# explain_schedule

**Entry point:** `explain_schedule` (`http`)
**Source:** [routers_llm](../modules/routers_llm.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), and 4 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_llm](../modules/routers_llm.md)
- [scheduler_service](../modules/scheduler_service.md)
- [schemas_llm](../modules/schemas_llm.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as explain_schedule
    participant p1 as require_project
    participant p2 as _record_authoring_call
    participant p3 as SchedulerService
    participant p4 as ExplainScheduleRequest
    participant p5 as get_settings
    participant p6 as acting_principal_id
    participant p7 as local_work_profile
    participant p8 as require_identity_writes
    participant p9 as AuthorityError
    participant p10 as internal_authority
    participant p11 as CommandAudit
    participant p12 as Settings
    participant p13 as Principal
    participant p14 as IdentitySubject
    participant p15 as MaintenanceModeError
    participant p16 as HTTPException
    participant p17 as db.get (backend/app/routers/llm.py:explain_schedule)
    participant p18 as scheduler_service.schedule_iteration
    participant p19 as llm_service.explain_schedule
    participant p20 as db.info.get (backend/app/authority.py:require_project)
    participant p21 as db.rollback
    participant p22 as db.info.get (backend/app/routers/llm.py:_record_authoring_call)
    participant p23 as authority.allows_project_role
    participant p24 as db.add (backend/app/routers/llm.py:_record_authoring_call)
    participant p25 as authority.pm_ownership.require
    participant p26 as db.commit
    participant p27 as db.info.get (backend/app/services/iden…ice.py:acting_principal_id)
    participant p28 as getattr
    participant p29 as select(…).where
    p0->>p1: require_project
    p0->>p2: _record_authoring_call
    p0->>p3: SchedulerService
    p0->>p4: ExplainScheduleRequest
    p1->>p5: get_settings
    p2->>p6: acting_principal_id
    p6->>p7: local_work_profile
    p6->>p8: require_identity_writes
    p1->>p9: AuthorityError
    p2->>p10: internal_authority
    p2->>p11: CommandAudit
    p5->>p12: Settings
    p6->>p13: Principal
    p6->>p14: IdentitySubject
    p8->>p15: MaintenanceModeError
    p0-->>p16: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p17: db.get (backend/app/routers/llm.py:explain_schedule)(Iteration, iteration_id)
    p0-->>p18: scheduler_service.schedule_iteration(iteration_id, commit=False)
    p0-->>p16: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p19: llm_service.explain_schedule(decisions=schedule_result.decisions, workload_issues=schedule_result.workload_issues, detail_level=request.detail_level)
    p1-->>p20: db.info.get (backend/app/authority.py:require_project)('authority')
    p2-->>p21: db.rollback
    p2-->>p22: db.info.get (backend/app/routers/llm.py:_record_authoring_call)('authority')
    p1-->>p23: authority.allows_project_role(project_id, action)
    p2-->>p24: db.add (backend/app/routers/llm.py:_record_authoring_call)(CommandAudit(...))
    p1-->>p25: authority.pm_ownership.require(authority.actor_id, project_id)
    p2-->>p26: db.commit
    p6-->>p27: db.info.get (backend/app/services/iden…ice.py:acting_principal_id)('authority')
    p6-->>p28: getattr(authority, 'principal_id', None)
    p6-->>p29: select(…).where(..., ...)
```

> Call sequence diagram shows 30 of 48 interactions; 18 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 6 (3 omitted); unresolved 12 of 22 (10 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:require_project` | 4 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/identity_service.py:local_work_profile` | 22 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 23 | - | unresolved | 1 |
| `backend/app/services/identity_service.py:local_work_profile` | 22 | - | unresolved | 1 |
| `backend/app/services/identity_service.py:acting_principal_id` | 19 | - | external | 3 |
| `backend/app/services/identity_service.py:acting_principal_id` | 19 | - | unresolved | 8 |
| `backend/app/services/identity_service.py:acting_principal_id` | 19 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/identity_service.py:require_identity_writes` | 32 | [backend/app/config.py](../modules/config.md) | internal | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 21; effect analysis evaluated: 13, partial: 0, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 13 source steps with known totals: observed: 55, emitted: 55, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `explain_schedule` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `db.get (backend/app/routers/llm.py:explain_schedule)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_project` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `db.info.get (backend/app/authority.py:require_project)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `authority.allows_project_role` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `authority.pm_ownership.require` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SchedulerService` | `available` | `evaluated` | `available` | `6` | `6` | `0` |

```mermaid
flowchart LR
    s1["1. explain_schedule"]
    s2["2. db.get (backend/app/routers/llm.py:explain_schedule)"]
    s3["3. HTTPException"]
    s4["4. require_project"]
    s5["5. db.info.get (backend/app/authority.py:require_project)"]
    s6["6. get_settings"]
    s7["7. Settings"]
    s8["8. AuthorityError"]
    s9["9. authority.allows_project_role"]
    s10["10. AuthorityError"]
    s11["11. authority.pm_ownership.require"]
    s12["12. SchedulerService"]
    s1 -. "db.get (backend/app/routers/llm.py:explain_schedule)(Iteration, iteration_id)" .-> s2
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s3
    s1 -->|"require_project(db, project_id, 'edit')"| s4
    s4 -. "db.info.get (backend/app/authority.py:require_project)('authority')" .-> s5
    s4 -->|"get_settings(data not statically known)"| s6
    s6 -->|"Settings(data not statically known)"| s7
    s4 -->|"AuthorityError('authentication_required', 'Sign in to continue.', 401)"| s8
    s4 -. "authority.allows_project_role(project_id, action)" .-> s9
    s4 -->|"AuthorityError(data not statically known)"| s10
    s4 -. "authority.pm_ownership.require(authority.actor_id, project_id)" .-> s11
    s1 -->|"SchedulerService(db)"| s12
    click s1 "../modules/routers_llm.md"
    click s4 "../modules/app_authority.md"
    click s6 "../modules/config.md"
    click s7 "../modules/config.md"
    click s8 "../modules/app_authority.md"
    click s10 "../modules/app_authority.md"
    click s12 "../modules/scheduler_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `explain_schedule` | `iteration_id: int`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `llm_service: Annotated[LLMService, Depends(get_llm_service)]`, `data: Annotated[ExplainScheduleRequest \| None, Body()]` | `Iteration`, `status`, `status` | - | `...` |
| `db.get (backend/app/routers/llm.py:explain_schedule)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `require_project` | `db`, `project_id`, `action` | - | - | `none` |
| `db.info.get (backend/app/authority.py:require_project)` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `authority.allows_project_role` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `authority.pm_ownership.require` | - | - | - | - |
| `SchedulerService` | `db: AsyncSession` | - | `self.db`, `self.calendar_service`, `self.task_service`, `self.team_service`, `self.rules_service` | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| explain_schedule | db.get (backend/app/routers/llm.py:explain_schedule) | 301 | `db.get(Iteration, iteration_id)` |
| explain_schedule | HTTPException | 303 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |
| explain_schedule | require_project | 308 | `require_project(db, project_id, 'edit')` |
| require_project | db.info.get (backend/app/authority.py:require_project) | 134 | `db.info.get('authority')` |
| require_project | get_settings | 136 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| require_project | AuthorityError | 138 | `AuthorityError('authentication_required', 'Sign in to continue.', 401)` |
| require_project | authority.allows_project_role | 139 | `authority.allows_project_role(project_id, action)` |
| require_project | AuthorityError | 140 | `AuthorityError(data not statically known)` |
| require_project | authority.pm_ownership.require | 142 | `authority.pm_ownership.require(authority.actor_id, project_id)` |
| explain_schedule | SchedulerService | 312 | `SchedulerService(db)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `explain_schedule` | `db.get` | 301 |
| external_call | `explain_schedule` | `HTTPException` | 303 |
| unresolved_call | `require_project` | `db.info.get` | 134 |
| unresolved_call | `require_project` | `authority.allows_project_role` | 139 |
| unresolved_call | `require_project` | `authority.pm_ownership.require` | 142 |
| step_limit | `explain_schedule` | `first 12 steps` | 0 |

## Behavior

This flow starts at `explain_schedule` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

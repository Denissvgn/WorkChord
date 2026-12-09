# suggest_task_draft

**Entry point:** `suggest_task_draft` (`http`)
**Source:** [routers_llm](../modules/routers_llm.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), and 2 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_llm](../modules/routers_llm.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as suggest_task_draft
    participant p1 as require_project
    participant p2 as _record_authoring_call
    participant p3 as _task_ai_context_pack
    participant p4 as get_settings
    participant p5 as acting_principal_id
    participant p6 as local_work_profile
    participant p7 as require_identity_writes
    participant p8 as AuthorityError
    participant p9 as internal_authority
    participant p10 as CommandAudit
    participant p11 as Settings
    participant p12 as Principal
    participant p13 as IdentitySubject
    participant p14 as MaintenanceModeError
    participant p15 as HTTPException
    participant p16 as data.title.strip
    participant p17 as (…).strip
    participant p18 as llm_service.suggest_task
    participant p19 as db.info.get (backend/app/authority.py:require_project)
    participant p20 as data.model_dump
    participant p21 as db.rollback
    participant p22 as context.update
    participant p23 as db.info.get (backend/app/routers/llm.py:_record_authoring_call)
    participant p24 as db.get (backend/app/routers/llm.py:_task_ai_context_pack)
    participant p25 as authority.allows
    participant p26 as db.add (backend/app/routers/llm.py:_record_authoring_call)
    participant p27 as db.execute
    participant p28 as select(…).where (backend/app/routers/llm.py:_task_ai_context_pack)
    p0->>p1: require_project
    p0->>p2: _record_authoring_call
    p0->>p3: _task_ai_context_pack
    p1->>p4: get_settings
    p2->>p5: acting_principal_id
    p5->>p6: local_work_profile
    p5->>p7: require_identity_writes
    p1->>p8: AuthorityError
    p2->>p9: internal_authority
    p2->>p10: CommandAudit
    p4->>p11: Settings
    p5->>p12: Principal
    p5->>p13: IdentitySubject
    p7->>p14: MaintenanceModeError
    p0-->>p15: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Task title or description is required')
    p0-->>p16: data.title.strip
    p0-->>p17: (…).strip
    p0-->>p18: llm_service.suggest_task(context_pack)
    p1-->>p19: db.info.get (backend/app/authority.py:require_project)('authority')
    p3-->>p20: data.model_dump
    p2-->>p21: db.rollback
    p3-->>p22: context.update({...})
    p2-->>p23: db.info.get (backend/app/routers/llm.py:_record_authoring_call)('authority')
    p3-->>p24: db.get (backend/app/routers/llm.py:_task_ai_context_pack)(Project, project_id)
    p1-->>p25: authority.allows(project_id, action)
    p3-->>p24: db.get (backend/app/routers/llm.py:_task_ai_context_pack)(ProjectMilestone, milestone_id)
    p3-->>p24: db.get (backend/app/routers/llm.py:_task_ai_context_pack)(WorkTemplate, data.template_id)
    p2-->>p26: db.add (backend/app/routers/llm.py:_record_authoring_call)(CommandAudit(...))
    p3-->>p27: db.execute(...)
    p3-->>p28: select(…).where (backend/app/routers/llm.py:_task_ai_context_pack)(Task.id.in_(...))
```

> Call sequence diagram shows 30 of 56 interactions; 26 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 6 (5 omitted); unresolved 15 of 31 (16 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:require_project` | 5 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/routers/llm.py:_task_ai_context_pack` | 12 | - | external | 1 |
| `backend/app/routers/llm.py:_task_ai_context_pack` | 12 | - | unresolved | 3 |
| `backend/app/services/identity_service.py:acting_principal_id` | 27 | - | unresolved | 10 |
| `backend/app/services/identity_service.py:acting_principal_id` | 27 | - | external | 4 |
| `backend/app/services/identity_service.py:local_work_profile` | 30 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 31 | - | unresolved | 1 |
| `backend/app/services/identity_service.py:local_work_profile` | 30 | - | unresolved | 1 |
> Omission summary shows 8 of 11 groups; 3 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 20; effect analysis evaluated: 13, partial: 0, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 13 source steps with known totals: observed: 58, emitted: 58, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `suggest_task_draft` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `data.title.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_project` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `db.info.get (backend/app/authority.py:require_project)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `authority.allows` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_task_ai_context_pack` | `available` | `evaluated` | `available` | `12` | `12` | `0` |

```mermaid
flowchart LR
    s1["1. suggest_task_draft"]
    s2["2. data.title.strip"]
    s3["3. (…).strip"]
    s4["4. HTTPException"]
    s5["5. require_project"]
    s6["6. db.info.get (backend/app/authority.py:require_project)"]
    s7["7. get_settings"]
    s8["8. Settings"]
    s9["9. AuthorityError"]
    s10["10. authority.allows"]
    s11["11. AuthorityError"]
    s12["12. _task_ai_context_pack"]
    s1 -. "data.title.strip(data not statically known)" .-> s2
    s1 -. "(…).strip(…)" .-> s3
    s1 -. "HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Task title or description is required')" .-> s4
    s1 -->|"require_project(db, data.project_id, 'edit')"| s5
    s5 -. "db.info.get (backend/app/authority.py:require_project)('authority')" .-> s6
    s5 -->|"get_settings(data not statically known)"| s7
    s7 -->|"Settings(data not statically known)"| s8
    s5 -->|"AuthorityError('authentication_required', 'Sign in to continue.', 401)"| s9
    s5 -. "authority.allows(project_id, action)" .-> s10
    s5 -->|"AuthorityError(data not statically known)"| s11
    s1 -->|"_task_ai_context_pack(db, data)"| s12
    b0["mutation context.update"]
    s12 -. "mutation context.update" .-> b0
    click s1 "../modules/routers_llm.md"
    click s5 "../modules/app_authority.md"
    click s7 "../modules/config.md"
    click s8 "../modules/config.md"
    click s9 "../modules/app_authority.md"
    click s11 "../modules/app_authority.md"
    click s12 "../modules/routers_llm.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `suggest_task_draft` | `data: TaskAISuggestRequest`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `llm_service: Annotated[LLMService, Depends(get_llm_service)]` | `status` | - | `...` |
| `data.title.strip` | - | - | - | - |
| `(…).strip` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `require_project` | `db`, `project_id`, `action` | - | - | `none` |
| `db.info.get (backend/app/authority.py:require_project)` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `authority.allows` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `_task_ai_context_pack` | `db: AsyncSession`, `data: TaskAISuggestRequest`, `task: Task \| None` | `Project`, `ProjectMilestone`, `WorkTemplate` | `context[...]`, `context[...]`, `context[...]`, `context[...]` | `context` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| suggest_task_draft | data.title.strip | 209 | `data.title.strip(data not statically known)` |
| suggest_task_draft | (…).strip | 209 | `data.title.strip(data not statically known)` |
| suggest_task_draft | HTTPException | 210 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Task title or description is required')` |
| suggest_task_draft | require_project | 215 | `require_project(db, data.project_id, 'edit')` |
| require_project | db.info.get (backend/app/authority.py:require_project) | 124 | `db.info.get('authority')` |
| require_project | get_settings | 126 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| require_project | AuthorityError | 128 | `AuthorityError('authentication_required', 'Sign in to continue.', 401)` |
| require_project | authority.allows | 129 | `authority.allows(project_id, action)` |
| require_project | AuthorityError | 130 | `AuthorityError(data not statically known)` |
| suggest_task_draft | _task_ai_context_pack | 216 | `_task_ai_context_pack(db, data)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `context.update` | `_task_ai_context_pack` | 94 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `suggest_task_draft` | `data.title.strip` | 209 |
| unresolved_call | `suggest_task_draft` | `(data.description or '').strip` | 209 |
| external_call | `suggest_task_draft` | `HTTPException` | 210 |
| unresolved_call | `require_project` | `db.info.get` | 124 |
| unresolved_call | `require_project` | `authority.allows` | 129 |
| step_limit | `suggest_task_draft` | `first 12 steps` | 0 |

## Behavior

This flow starts at `suggest_task_draft` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# formalize_task_draft

**Entry point:** `formalize_task_draft` (`http`)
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
    participant p0 as formalize_task_draft
    participant p1 as _record_authoring_call
    participant p2 as acting_principal_id
    participant p3 as local_work_profile
    participant p4 as require_identity_writes
    participant p5 as get_settings
    participant p6 as internal_authority
    participant p7 as CommandAudit
    participant p8 as Principal
    participant p9 as IdentitySubject
    participant p10 as MaintenanceModeError
    participant p11 as Settings
    participant p12 as HTTPException
    participant p13 as data.title.strip
    participant p14 as llm_service.formalize_task
    participant p15 as db.rollback
    participant p16 as db.info.get (backend/app/routers/llm.py:_record_authoring_call)
    participant p17 as db.add (backend/app/routers/llm.py:_record_authoring_call)
    participant p18 as db.commit
    participant p19 as db.info.get (backend/app/services/iden…ice.py:acting_principal_id)
    participant p20 as getattr
    participant p21 as select(…).where
    participant p22 as select
    participant p23 as str
    participant p24 as db.flush
    participant p25 as db.scalar
    participant p26 as db.begin_nested
    participant p27 as db.add (backend/app/services/iden…ice.py:acting_principal_id)
    p0->>p1: _record_authoring_call
    p1->>p2: acting_principal_id
    p2->>p3: local_work_profile
    p2->>p4: require_identity_writes
    p4->>p5: get_settings
    p1->>p6: internal_authority
    p1->>p7: CommandAudit
    p2->>p8: Principal
    p2->>p9: IdentitySubject
    p4->>p10: MaintenanceModeError
    p5->>p11: Settings
    p0-->>p12: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Task title is required')
    p0-->>p13: data.title.strip
    p0-->>p14: llm_service.formalize_task(title=title, description=data.description, context=data.context)
    p1-->>p15: db.rollback
    p1-->>p16: db.info.get (backend/app/routers/llm.py:_record_authoring_call)('authority')
    p1-->>p17: db.add (backend/app/routers/llm.py:_record_authoring_call)(CommandAudit(...))
    p1-->>p18: db.commit
    p2-->>p19: db.info.get (backend/app/services/iden…ice.py:acting_principal_id)('authority')
    p2-->>p20: getattr(authority, 'principal_id', None)
    p2-->>p21: select(…).where(..., ...)
    p2-->>p22: select(IdentitySubject.principal_id)
    p2-->>p23: str(profile.id)
    p2-->>p24: db.flush
    p2-->>p25: db.scalar(lookup)
    p2-->>p26: db.begin_nested
    p2-->>p27: db.add (backend/app/services/iden…ice.py:acting_principal_id)(principal)
    p2-->>p24: db.flush
    p2-->>p27: db.add (backend/app/services/iden…ice.py:acting_principal_id)(IdentitySubject(...))
    p2-->>p23: str(profile.id)
```

> Call sequence diagram shows 30 of 37 interactions; 7 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 5 (0 omitted); unresolved 14 of 18 (4 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/identity_service.py:local_work_profile` | 10 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 11 | - | unresolved | 1 |
| `backend/app/services/identity_service.py:local_work_profile` | 10 | - | unresolved | 1 |
| `backend/app/services/identity_service.py:acting_principal_id` | 7 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/identity_service.py:require_identity_writes` | 20 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/services/identity_service.py:acting_principal_id` | 7 | - | unresolved | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 15; effect analysis evaluated: 10, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 41, emitted: 41, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `formalize_task_draft` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `data.title.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_record_authoring_call` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `db.rollback` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.info.get (backend/app/routers/llm.py:_record_authoring_call)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `acting_principal_id` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `db.info.get (backend/app/services/iden…ice.py:acting_principal_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `local_work_profile` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get (backend/app/authority.py:internal_authority)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. formalize_task_draft"]
    s2["2. data.title.strip"]
    s3["3. HTTPException"]
    s4["4. _record_authoring_call"]
    s5["5. db.rollback"]
    s6["6. db.info.get (backend/app/routers/llm.py:_record_authoring_call)"]
    s7["7. acting_principal_id"]
    s8["8. db.info.get (backend/app/services/iden…ice.py:acting_principal_id)"]
    s9["9. getattr"]
    s10["10. local_work_profile"]
    s11["11. internal_authority"]
    s12["12. db.info.get (backend/app/authority.py:internal_authority)"]
    s1 -. "data.title.strip(data not statically known)" .-> s2
    s1 -. "HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Task title is required')" .-> s3
    s1 -->|"_record_authoring_call(db, 'formalize_draft')"| s4
    s4 -. "db.rollback(data not statically known)" .-> s5
    s4 -. "db.info.get (backend/app/routers/llm.py:_record_authoring_call)('authority')" .-> s6
    s4 -->|"acting_principal_id(db)"| s7
    s7 -. "db.info.get (backend/app/services/iden…ice.py:acting_principal_id)('authority')" .-> s8
    s7 -. "getattr(authority, 'principal_id', None)" .-> s9
    s7 -->|"local_work_profile(db, authority.profile_id)"| s10
    s10 -->|"internal_authority(db)"| s11
    s11 -. "db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)" .-> s12
    b0["mutation db.add"]
    s4 -. "mutation db.add" .-> b0
    b1["mutation db.add"]
    s7 -. "mutation db.add" .-> b1
    b2["mutation db.add"]
    s7 -. "mutation db.add" .-> b2
    click s1 "../modules/routers_llm.md"
    click s4 "../modules/routers_llm.md"
    click s7 "../modules/identity_service.md"
    click s10 "../modules/identity_service.md"
    click s11 "../modules/app_authority.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `formalize_task_draft` | `data: FormalizeDraftRequest`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `llm_service: Annotated[LLMService, Depends(get_llm_service)]` | `status` | - | `...` |
| `data.title.strip` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `_record_authoring_call` | `db: AsyncSession`, `operation: str`, `project_id`, `task_id`, `iteration_id` | - | - | - |
| `db.rollback` | - | - | - | - |
| `db.info.get (backend/app/routers/llm.py:_record_authoring_call)` | - | - | - | - |
| `acting_principal_id` | `db`, `create` | `IdentitySubject`, `LOCAL_PROFILE_ISSUER`, `IdentitySubject`, `LOCAL_PROFILE_ISSUER`, `IntegrityError` | - | `getattr(...)`, `None`, `None`, `principal_id`, `principal.id`, `...` |
| `db.info.get (backend/app/services/iden…ice.py:acting_principal_id)` | - | - | - | - |
| `getattr` | - | - | - | - |
| `local_work_profile` | `db`, `profile_id` | - | - | `None`, `...` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get (backend/app/authority.py:internal_authority)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| formalize_task_draft | data.title.strip | 173 | `data.title.strip(data not statically known)` |
| formalize_task_draft | HTTPException | 175 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Task title is required')` |
| formalize_task_draft | _record_authoring_call | 180 | `_record_authoring_call(db, 'formalize_draft')` |
| _record_authoring_call | db.rollback | 55 | `db.rollback(data not statically known)` |
| _record_authoring_call | db.info.get (backend/app/routers/llm.py:_record_authoring_call) | 56 | `db.info.get('authority')` |
| _record_authoring_call | acting_principal_id | 57 | `acting_principal_id(db)` |
| acting_principal_id | db.info.get (backend/app/services/iden…ice.py:acting_principal_id) | 78 | `db.info.get('authority')` |
| acting_principal_id | getattr | 80 | `getattr(authority, 'principal_id', None)` |
| acting_principal_id | local_work_profile | 83 | `local_work_profile(db, authority.profile_id)` |
| local_work_profile | internal_authority | 63 | `internal_authority(db)` |
| internal_authority | db.info.get (backend/app/authority.py:internal_authority) | 160 | `db.info.get('authority_internal', False)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `_record_authoring_call` | 59 |
| mutation | `db.add` | `acting_principal_id` | 99 |
| mutation | `db.add` | `acting_principal_id` | 101 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `formalize_task_draft` | `data.title.strip` | 173 |
| external_call | `formalize_task_draft` | `HTTPException` | 175 |
| unresolved_call | `_record_authoring_call` | `db.rollback` | 55 |
| unresolved_call | `_record_authoring_call` | `db.info.get` | 56 |
| unresolved_call | `acting_principal_id` | `db.info.get` | 78 |
| external_call | `acting_principal_id` | `getattr` | 80 |
| unresolved_call | `internal_authority` | `db.info.get` | 160 |
| step_limit | `formalize_task_draft` | `first 12 steps` | 0 |

## Behavior

This flow starts at `formalize_task_draft` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

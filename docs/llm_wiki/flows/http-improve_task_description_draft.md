# improve_task_description_draft

**Entry point:** `improve_task_description_draft` (`http`)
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
    participant p0 as improve_task_description_draft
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
    participant p12 as getattr
    participant p13 as llm_service.improve_description
    participant p14 as db.rollback
    participant p15 as db.info.get (backend/app/routers/llm.py:_record_authoring_call)
    participant p16 as db.add (backend/app/routers/llm.py:_record_authoring_call)
    participant p17 as db.commit
    participant p18 as db.info.get (backend/app/services/iden…ice.py:acting_principal_id)
    participant p19 as select(…).where
    participant p20 as select
    participant p21 as str
    participant p22 as db.flush
    participant p23 as db.scalar
    participant p24 as db.begin_nested
    participant p25 as db.add (backend/app/services/iden…ice.py:acting_principal_id)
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
    p2-->>p12: getattr(authority, 'principal_id', None)
    p0-->>p13: llm_service.improve_description(current_description=data.current_description, context=data.context)
    p1-->>p14: db.rollback
    p1-->>p15: db.info.get (backend/app/routers/llm.py:_record_authoring_call)('authority')
    p1-->>p16: db.add (backend/app/routers/llm.py:_record_authoring_call)(CommandAudit(...))
    p1-->>p17: db.commit
    p2-->>p18: db.info.get (backend/app/services/iden…ice.py:acting_principal_id)('authority')
    p2-->>p19: select(…).where(..., ...)
    p2-->>p20: select(IdentitySubject.principal_id)
    p2-->>p21: str(profile.id)
    p2-->>p22: db.flush
    p2-->>p23: db.scalar(lookup)
    p2-->>p24: db.begin_nested
    p2-->>p25: db.add (backend/app/services/iden…ice.py:acting_principal_id)(principal)
    p2-->>p22: db.flush
    p2-->>p25: db.add (backend/app/services/iden…ice.py:acting_principal_id)(IdentitySubject(...))
    p2-->>p21: str(profile.id)
    p2-->>p22: db.flush
    p2-->>p23: db.scalar(lookup)
```

> Call sequence diagram shows 30 of 35 interactions; 5 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 15 of 17 (2 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/identity_service.py:local_work_profile` | 8 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 9 | - | unresolved | 1 |
| `backend/app/services/identity_service.py:local_work_profile` | 8 | - | unresolved | 1 |
| `backend/app/services/identity_service.py:acting_principal_id` | 5 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/identity_service.py:require_identity_writes` | 18 | [backend/app/config.py](../modules/config.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 15; effect analysis evaluated: 10, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 40, emitted: 40, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `improve_task_description_draft` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_record_authoring_call` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `db.rollback` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.info.get (backend/app/routers/llm.py:_record_authoring_call)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `acting_principal_id` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `db.info.get (backend/app/services/iden…ice.py:acting_principal_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `local_work_profile` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get (backend/app/authority.py:internal_authority)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. improve_task_description_draft"]
    s2["2. _record_authoring_call"]
    s3["3. db.rollback"]
    s4["4. db.info.get (backend/app/routers/llm.py:_record_authoring_call)"]
    s5["5. acting_principal_id"]
    s6["6. db.info.get (backend/app/services/iden…ice.py:acting_principal_id)"]
    s7["7. getattr"]
    s8["8. local_work_profile"]
    s9["9. internal_authority"]
    s10["10. db.info.get (backend/app/authority.py:internal_authority)"]
    s11["11. db.get"]
    s12["12. select(…).where"]
    s1 -->|"_record_authoring_call(db, 'improve_description_draft')"| s2
    s2 -. "db.rollback(data not statically known)" .-> s3
    s2 -. "db.info.get (backend/app/routers/llm.py:_record_authoring_call)('authority')" .-> s4
    s2 -->|"acting_principal_id(db)"| s5
    s5 -. "db.info.get (backend/app/services/iden…ice.py:acting_principal_id)('authority')" .-> s6
    s5 -. "getattr(authority, 'principal_id', None)" .-> s7
    s5 -->|"local_work_profile(db, authority.profile_id)"| s8
    s8 -->|"internal_authority(db)"| s9
    s9 -. "db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)" .-> s10
    s8 -. "db.get(TeamMemberProfile, profile_id)" .-> s11
    s5 -. "select(…).where(..., ...)" .-> s12
    b0["mutation db.add"]
    s2 -. "mutation db.add" .-> b0
    b1["mutation db.add"]
    s5 -. "mutation db.add" .-> b1
    b2["mutation db.add"]
    s5 -. "mutation db.add" .-> b2
    click s1 "../modules/routers_llm.md"
    click s2 "../modules/routers_llm.md"
    click s5 "../modules/identity_service.md"
    click s8 "../modules/identity_service.md"
    click s9 "../modules/app_authority.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `improve_task_description_draft` | `data: ImproveDescriptionRequest`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `llm_service: Annotated[LLMService, Depends(get_llm_service)]` | - | - | `...` |
| `_record_authoring_call` | `db: AsyncSession`, `operation: str`, `project_id`, `task_id`, `iteration_id` | - | - | - |
| `db.rollback` | - | - | - | - |
| `db.info.get (backend/app/routers/llm.py:_record_authoring_call)` | - | - | - | - |
| `acting_principal_id` | `db`, `create` | `IdentitySubject`, `LOCAL_PROFILE_ISSUER`, `IdentitySubject`, `LOCAL_PROFILE_ISSUER`, `IntegrityError` | - | `getattr(...)`, `None`, `None`, `principal_id`, `principal.id`, `...` |
| `db.info.get (backend/app/services/iden…ice.py:acting_principal_id)` | - | - | - | - |
| `getattr` | - | - | - | - |
| `local_work_profile` | `db`, `profile_id` | - | - | `None`, `...` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get (backend/app/authority.py:internal_authority)` | - | - | - | - |
| `db.get` | - | - | - | - |
| `select(…).where` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| improve_task_description_draft | _record_authoring_call | 195 | `_record_authoring_call(db, 'improve_description_draft')` |
| _record_authoring_call | db.rollback | 55 | `db.rollback(data not statically known)` |
| _record_authoring_call | db.info.get (backend/app/routers/llm.py:_record_authoring_call) | 56 | `db.info.get('authority')` |
| _record_authoring_call | acting_principal_id | 57 | `acting_principal_id(db)` |
| acting_principal_id | db.info.get (backend/app/services/iden…ice.py:acting_principal_id) | 78 | `db.info.get('authority')` |
| acting_principal_id | getattr | 80 | `getattr(authority, 'principal_id', None)` |
| acting_principal_id | local_work_profile | 83 | `local_work_profile(db, authority.profile_id)` |
| local_work_profile | internal_authority | 63 | `internal_authority(db)` |
| internal_authority | db.info.get (backend/app/authority.py:internal_authority) | 160 | `db.info.get('authority_internal', False)` |
| local_work_profile | db.get | 64 | `db.get(TeamMemberProfile, profile_id)` |
| acting_principal_id | select(…).where | 86 | `select(IdentitySubject.principal_id).where(..., ...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `_record_authoring_call` | 59 |
| mutation | `db.add` | `acting_principal_id` | 99 |
| mutation | `db.add` | `acting_principal_id` | 101 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_record_authoring_call` | `db.rollback` | 55 |
| unresolved_call | `_record_authoring_call` | `db.info.get` | 56 |
| unresolved_call | `acting_principal_id` | `db.info.get` | 78 |
| external_call | `acting_principal_id` | `getattr` | 80 |
| unresolved_call | `internal_authority` | `db.info.get` | 160 |
| unresolved_call | `local_work_profile` | `db.get` | 64 |
| unresolved_call | `acting_principal_id` | `select(IdentitySubject.principal_id).where` | 86 |
| step_limit | `improve_task_description_draft` | `first 12 steps` | 0 |

## Behavior

This flow starts at `improve_task_description_draft` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

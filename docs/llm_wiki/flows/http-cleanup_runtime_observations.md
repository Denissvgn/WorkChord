# cleanup_runtime_observations

**Entry point:** `cleanup_runtime_observations` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [routers_agent](../modules/routers_agent.md), and 2 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [routers_agent](../modules/routers_agent.md)
- [runtime_observation_service](../modules/runtime_observation_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as cleanup_runtime_observations
    participant p1 as RuntimeObservationService.cleanup
    participant p2 as RuntimeObservationService
    participant p3 as require_operator
    participant p4 as get_settings
    participant p5 as require_workspace_admin_authority
    participant p6 as local_integrity_refusal
    participant p7 as request_integrity_refusal
    participant p8 as utc_now
    participant p9 as internal_authority
    participant p10 as Settings
    participant p11 as is_workspace_admin
    participant p12 as AuthorityError
    participant p13 as timedelta
    participant p14 as select(…).where(…).order_by(…).limit
    participant p15 as select(…).where(…).order_by
    participant p16 as select(…).where
    participant p17 as select
    participant p18 as list
    participant p19 as (…).scalars().all
    participant p20 as (…).scalars
    participant p21 as self.db.execute
    participant p22 as delete(…).where
    participant p23 as delete
    participant p24 as AgentRuntimeObservation.id.in_
    participant p25 as len
    participant p26 as datetime.now
    participant p27 as db.info.get (backend/app/authority.py:internal_authority)
    participant p28 as db.info.get (backend/app/authority.py:require_operator)
    p0->>p1: RuntimeObservationService.cleanup
    p0->>p2: RuntimeObservationService
    p1->>p3: require_operator
    p1->>p4: get_settings
    p3->>p5: require_workspace_admin_authority
    p5->>p6: local_integrity_refusal
    p6->>p7: request_integrity_refusal
    p1->>p8: utc_now
    p1->>p9: internal_authority
    p4->>p10: Settings
    p5->>p11: is_workspace_admin
    p5->>p12: AuthorityError
    p1-->>p13: timedelta(days=retention)
    p1-->>p14: select(…).where(…).order_by(…).limit(limit)
    p1-->>p15: select(…).where(…).order_by(AgentRuntimeObservation.id)
    p1-->>p16: select(…).where(...)
    p1-->>p17: select(AgentRuntimeObservation.id)
    p1-->>p18: list(...)
    p1-->>p19: (…).scalars().all
    p1-->>p20: (…).scalars
    p1-->>p21: self.db.execute(expired)
    p1-->>p21: self.db.execute(...)
    p1-->>p22: delete(…).where(AgentRuntimeObservation.id.in_(...))
    p1-->>p23: delete(AgentRuntimeObservation)
    p1-->>p24: AgentRuntimeObservation.id.in_(ids)
    p1-->>p25: len(ids)
    p8-->>p26: datetime.now(UTC)
    p9-->>p27: db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)
    p3-->>p28: db.info.get (backend/app/authority.py:require_operator)('authority')
    p7->>p12: AuthorityError
```

> Call sequence diagram shows 30 of 31 interactions; 1 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 6 (0 omitted); unresolved 11 of 11 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:request_integrity_refusal` | 7 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 15; effect analysis evaluated: 10, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 36, emitted: 36, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `cleanup_runtime_observations` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `RuntimeObservationService.cleanup` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `require_operator` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/authority.py:require_operator)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |

```mermaid
flowchart LR
    s1["1. cleanup_runtime_observations"]
    s2["2. RuntimeObservationService.cleanup"]
    s3["3. require_operator"]
    s4["4. require_workspace_admin_authority"]
    s5["5. is_workspace_admin"]
    s6["6. local_integrity_refusal"]
    s7["7. request_integrity_refusal"]
    s8["8. AuthorityError"]
    s9["9. AuthorityError"]
    s10["10. AuthorityError"]
    s11["11. db.info.get (backend/app/authority.py:require_operator)"]
    s12["12. get_settings"]
    s1 -->|"RuntimeObservationService.cleanup(limit=limit)"| s2
    s2 -->|"require_operator(self.db)"| s3
    s3 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s4
    s4 -->|"is_workspace_admin(authority, write=write)"| s5
    s4 -->|"local_integrity_refusal(authority)"| s6
    s6 -->|"request_integrity_refusal(reason, origin, own_origin=True)"| s7
    s7 -->|"AuthorityError('request_integrity_required', ..., extra={...})"| s8
    s7 -->|"AuthorityError('request_integrity_required', #34;This change did not carry your session's request token. Reload your session before submitting it.#34;, extra={...})"| s9
    s4 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s10
    s3 -. "db.info.get (backend/app/authority.py:require_operator)('authority')" .-> s11
    s2 -->|"get_settings(data not statically known)"| s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/runtime_observation_service.md"
    click s3 "../modules/app_authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/http_authority.md"
    click s7 "../modules/http_authority.md"
    click s8 "../modules/app_authority.md"
    click s9 "../modules/app_authority.md"
    click s10 "../modules/app_authority.md"
    click s12 "../modules/config.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `cleanup_runtime_observations` | `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `limit: int` | - | - | `...` |
| `RuntimeObservationService.cleanup` | `limit` | `self.db`, `self.db` | - | `{...}` |
| `require_operator` | `db` | - | - | `require_workspace_admin_authority(...)` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/authority.py:require_operator)` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| cleanup_runtime_observations | RuntimeObservationService.cleanup | 2386 | `RuntimeObservationService(db).cleanup(limit=limit)` |
| RuntimeObservationService.cleanup | require_operator | 115 | `require_operator(self.db)` |
| require_operator | require_workspace_admin_authority | 152 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 294 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 281 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 286 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| require_operator | db.info.get (backend/app/authority.py:require_operator) | 152 | `db.info.get('authority')` |
| RuntimeObservationService.cleanup | get_settings | 116 | `get_settings(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `require_operator` | `db.info.get` | 152 |
| step_limit | `cleanup_runtime_observations` | `first 12 steps` | 0 |

## Behavior

Operator-only bounded removal of observations older than `AGENT_OBSERVATION_RETENTION_DAYS`.

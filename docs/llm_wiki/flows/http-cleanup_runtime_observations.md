# cleanup_runtime_observations

**Entry point:** `cleanup_runtime_observations` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [authority](../modules/authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [routers_agent](../modules/routers_agent.md), and 2 more

**Complete modules touched:**

- [authority](../modules/authority.md)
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
    participant p5 as utc_now
    participant p6 as timedelta
    participant p7 as internal_authority
    participant p8 as select(…).where(…).order_by(…).limit
    participant p9 as select(…).where(…).order_by
    participant p10 as select(…).where
    participant p11 as select
    participant p12 as list
    participant p13 as (…).scalars().all
    participant p14 as (…).scalars
    participant p15 as self.db.execute
    participant p16 as delete(…).where
    participant p17 as delete
    participant p18 as AgentRuntimeObservation.id.in_
    participant p19 as len
    participant p20 as require_workspace_admin_authority
    participant p21 as Settings
    participant p22 as datetime.now
    participant p23 as db.info.get (backend/app/authority.py:internal_authority)
    participant p24 as db.info.get (backend/app/authority.py:require_operator)
    participant p25 as is_workspace_admin
    participant p26 as AuthorityError
    p0->>p1: RuntimeObservationService.cleanup
    p0->>p2: RuntimeObservationService
    p1->>p3: require_operator
    p1->>p4: get_settings
    p1->>p5: utc_now
    p1-->>p6: timedelta(days=retention)
    p1->>p7: internal_authority
    p1-->>p8: select(…).where(…).order_by(…).limit(limit)
    p1-->>p9: select(…).where(…).order_by(AgentRuntimeObservation.id)
    p1-->>p10: select(…).where(...)
    p1-->>p11: select(AgentRuntimeObservation.id)
    p1-->>p12: list(...)
    p1-->>p13: (…).scalars().all
    p1-->>p14: (…).scalars
    p1-->>p15: self.db.execute(expired)
    p1-->>p15: self.db.execute(...)
    p1-->>p16: delete(…).where(AgentRuntimeObservation.id.in_(...))
    p1-->>p17: delete(AgentRuntimeObservation)
    p1-->>p18: AgentRuntimeObservation.id.in_(ids)
    p1-->>p19: len(ids)
    p3->>p20: require_workspace_admin_authority
    p4->>p21: Settings
    p5-->>p22: datetime.now(UTC)
    p7-->>p23: db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)
    p3-->>p24: db.info.get (backend/app/authority.py:require_operator)('authority')
    p20->>p25: is_workspace_admin
    p20->>p26: AuthorityError
    p20->>p26: AuthorityError
```

> Call sequence diagram shows 28 of 28 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 6 (0 omitted); unresolved 11 of 11 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 12; effect analysis evaluated: 8, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 24, emitted: 24, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `cleanup_runtime_observations` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `RuntimeObservationService.cleanup` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `require_operator` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/authority.py:require_operator)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `utc_now` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `datetime.now` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. cleanup_runtime_observations"]
    s2["2. RuntimeObservationService.cleanup"]
    s3["3. require_operator"]
    s4["4. require_workspace_admin_authority"]
    s5["5. is_workspace_admin"]
    s6["6. AuthorityError"]
    s7["7. AuthorityError"]
    s8["8. db.info.get (backend/app/authority.py:require_operator)"]
    s9["9. get_settings"]
    s10["10. Settings"]
    s11["11. utc_now"]
    s12["12. datetime.now"]
    s1 -->|"RuntimeObservationService.cleanup(limit=limit)"| s2
    s2 -->|"require_operator(self.db)"| s3
    s3 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s4
    s4 -->|"is_workspace_admin(authority, write=write)"| s5
    s4 -->|"AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')"| s6
    s4 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s7
    s3 -. "db.info.get (backend/app/authority.py:require_operator)('authority')" .-> s8
    s2 -->|"get_settings(data not statically known)"| s9
    s9 -->|"Settings(data not statically known)"| s10
    s2 -->|"utc_now(data not statically known)"| s11
    s11 -. "datetime.now(UTC)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/runtime_observation_service.md"
    click s3 "../modules/authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/authority.md"
    click s7 "../modules/authority.md"
    click s9 "../modules/config.md"
    click s10 "../modules/config.md"
    click s11 "../modules/time.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `cleanup_runtime_observations` | `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `limit: int` | - | - | `...` |
| `RuntimeObservationService.cleanup` | `limit` | `self.db`, `self.db` | - | `{...}` |
| `require_operator` | `db` | - | - | `require_workspace_admin_authority(...)` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/authority.py:require_operator)` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `utc_now` | - | `UTC` | - | `datetime.now(...)` |
| `datetime.now` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| cleanup_runtime_observations | RuntimeObservationService.cleanup | 1881 | `RuntimeObservationService(db).cleanup(limit=limit)` |
| RuntimeObservationService.cleanup | require_operator | 115 | `require_operator(self.db)` |
| require_operator | require_workspace_admin_authority | 114 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 124 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | AuthorityError | 127 | `AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')` |
| require_workspace_admin_authority | AuthorityError | 128 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| require_operator | db.info.get (backend/app/authority.py:require_operator) | 114 | `db.info.get('authority')` |
| RuntimeObservationService.cleanup | get_settings | 116 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| RuntimeObservationService.cleanup | utc_now | 117 | `utc_now(data not statically known)` |
| utc_now | datetime.now | 13 | `datetime.now(UTC)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `require_operator` | `db.info.get` | 114 |
| external_call | `utc_now` | `datetime.now` | 13 |
| step_limit | `cleanup_runtime_observations` | `first 12 steps` | 0 |

## Behavior

Operator-only bounded removal of observations older than `AGENT_OBSERVATION_RETENTION_DAYS`.

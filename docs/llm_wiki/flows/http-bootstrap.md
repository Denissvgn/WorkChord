# bootstrap

**Entry point:** `bootstrap` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_key_usage](../modules/admin_key_usage.md), [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), [config](../modules/config.md), and 4 more

**Complete modules touched:**

- [admin_key_usage](../modules/admin_key_usage.md)
- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_identity](../modules/routers_identity.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as bootstrap
    participant p1 as record_admin_key_use
    participant p2 as require_identity_writes
    participant p3 as internal_authority
    participant p4 as AuthorityError
    participant p5 as _enabled_human_admins
    participant p6 as WorkspaceMembership
    participant p7 as utc_now
    participant p8 as CommandAudit
    participant p9 as get_settings
    participant p10 as admin_key_use_due
    participant p11 as admin_key_client_kind
    participant p12 as MaintenanceModeError
    participant p13 as Settings
    participant p14 as as_utc
    participant p15 as update
    participant p16 as request.headers.get
    participant p17 as db.get (backend/app/routers/identity.py:bootstrap)
    participant p18 as db.execute
    participant p19 as update(…).where(…).values
    participant p20 as update(…).where
    participant p21 as WorkspaceAuthorityState.bootstrap_principal_id.is_
    participant p22 as db.add
    participant p23 as secrets.token_hex
    participant p24 as db.scalar
    participant p25 as select(…).select_from(…).join(…).where
    participant p26 as select(…).select_from(…).join
    participant p27 as select(…).select_from
    participant p28 as db.get (backend/app/services/admi…ge.py:record_admin_key_use)
    p0->>p1: record_admin_key_use
    p0->>p2: require_identity_writes
    p0->>p3: internal_authority
    p0->>p4: AuthorityError
    p0->>p5: _enabled_human_admins
    p0->>p6: WorkspaceMembership
    p0->>p7: utc_now
    p0->>p8: CommandAudit
    p1->>p9: get_settings
    p1->>p10: admin_key_use_due
    p1->>p11: admin_key_client_kind
    p2->>p12: MaintenanceModeError
    p9->>p13: Settings
    p10->>p14: as_utc
    p0-->>p15: update(WorkspaceAuthorityState)
    p0-->>p16: request.headers.get('User-Agent')
    p0-->>p17: db.get (backend/app/routers/identity.py:bootstrap)(Principal, data.principal_id)
    p0-->>p17: db.get (backend/app/routers/identity.py:bootstrap)(WorkspaceAuthorityState, 1)
    p0-->>p18: db.execute(...)
    p0-->>p19: update(…).where(…).values(bootstrap_principal_id=principal.id)
    p0-->>p20: update(…).where(..., WorkspaceAuthorityState.bootstrap_principal_id.is_(...))
    p0-->>p21: WorkspaceAuthorityState.bootstrap_principal_id.is_(None)
    p0-->>p22: db.add(WorkspaceMembership(...))
    p0-->>p22: db.add(CommandAudit(...))
    p0-->>p23: secrets.token_hex(16)
    p5-->>p24: db.scalar(...)
    p5-->>p25: select(…).select_from(…).join(…).where(WorkspaceMembership.role.in_(...), ..., Principal.enabled.is_(...))
    p5-->>p26: select(…).select_from(…).join(Principal, ...)
    p5-->>p27: select(…).select_from(WorkspaceMembership)
    p1-->>p28: db.get (backend/app/services/admi…ge.py:record_admin_key_use)(WorkspaceAuthorityState, 1)
```

> Call sequence diagram shows 30 of 51 interactions; 21 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 5 (3 omitted); unresolved 14 of 25 (11 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/admin_key_usage.py:admin_key_client_kind` | 5 | - | unresolved | 5 |
| `backend/app/services/admin_key_usage.py:record_admin_key_use` | 2 | [backend/app/utils/time.py](../modules/time.md) | internal | 1 |
| `backend/app/utils/time.py:utc_now` | 11 | - | external | 1 |
| `backend/app/services/admin_key_usage.py:record_admin_key_use` | 2 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 13 | - | unresolved | 1 |
| `backend/app/utils/time.py:as_utc` | 17 | - | unresolved | 2 |
| `backend/app/services/admin_key_usage.py:record_admin_key_use` | 2 | - | unresolved | 1 |
| `backend/app/services/identity_service.py:require_identity_writes` | 22 | [backend/app/config.py](../modules/config.md) | internal | 2 |
> Omission summary shows 8 of 11 groups; 3 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 22; effect analysis evaluated: 14, partial: 0, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 14 source steps with known totals: observed: 49, emitted: 49, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `bootstrap` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `record_admin_key_use` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `admin_key_client_kind` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `(…).strip().lower` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `agent.startswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `agent.startswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `agent.startswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `utc_now` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `datetime.now` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. bootstrap"]
    s2["2. record_admin_key_use"]
    s3["3. get_settings"]
    s4["4. Settings"]
    s5["5. admin_key_client_kind"]
    s6["6. (…).strip().lower"]
    s7["7. (…).strip"]
    s8["8. agent.startswith"]
    s9["9. agent.startswith"]
    s10["10. agent.startswith"]
    s11["11. utc_now"]
    s12["12. datetime.now"]
    s1 -->|"record_admin_key_use(db, request.headers.get(...))"| s2
    s2 -->|"get_settings(data not statically known)"| s3
    s3 -->|"Settings(data not statically known)"| s4
    s2 -->|"admin_key_client_kind(user_agent)"| s5
    s5 -. "(…).strip().lower(data not statically known)" .-> s6
    s5 -. "(…).strip(data not statically known)" .-> s7
    s5 -. "agent.startswith('python-httpx')" .-> s8
    s5 -. "agent.startswith((...))" .-> s9
    s5 -. "agent.startswith('mozilla/')" .-> s10
    s2 -->|"utc_now(data not statically known)"| s11
    s11 -. "datetime.now(UTC)" .-> s12
    b0["mutation db.add"]
    s1 -. "mutation db.add" .-> b0
    b1["mutation db.add"]
    s1 -. "mutation db.add" .-> b1
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/admin_key_usage.md"
    click s3 "../modules/config.md"
    click s4 "../modules/config.md"
    click s5 "../modules/admin_key_usage.md"
    click s11 "../modules/time.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `bootstrap` | `data: BootstrapOwner`, `request: Request`, `db: Database`, `_operator: Annotated[None, Depends(require_admin_api_key)]` | `Principal`, `WorkspaceAuthorityState`, `ADMIN_ALREADY_PRESENT` | - | `{...}`, `{...}` |
| `record_admin_key_use` | `db`, `user_agent` | `WorkspaceAuthorityState` | `state.admin_key_last_used_at`, `state.admin_key_last_client` | `none`, `none` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `admin_key_client_kind` | `user_agent` | - | - | `'cli'`, `'script'`, `'browser'`, `'other'` |
| `(…).strip().lower` | - | - | - | - |
| `(…).strip` | - | - | - | - |
| `agent.startswith` | - | - | - | - |
| `agent.startswith` | - | - | - | - |
| `agent.startswith` | - | - | - | - |
| `utc_now` | - | `UTC` | - | `datetime.now(...)` |
| `datetime.now` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| bootstrap | record_admin_key_use | 324 | `record_admin_key_use(db, request.headers.get(...))` |
| record_admin_key_use | get_settings | 48 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| record_admin_key_use | admin_key_client_kind | 50 | `admin_key_client_kind(user_agent)` |
| admin_key_client_kind | (…).strip().lower | 24 | `(user_agent or '').strip().lower(data not statically known)` |
| admin_key_client_kind | (…).strip | 24 | `(user_agent or '').strip(data not statically known)` |
| admin_key_client_kind | agent.startswith | 25 | `agent.startswith('python-httpx')` |
| admin_key_client_kind | agent.startswith | 27 | `agent.startswith((...))` |
| admin_key_client_kind | agent.startswith | 29 | `agent.startswith('mozilla/')` |
| record_admin_key_use | utc_now | 50 | `utc_now(data not statically known)` |
| utc_now | datetime.now | 13 | `datetime.now(UTC)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `bootstrap` | 341 |
| mutation | `db.add` | `bootstrap` | 343 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `admin_key_client_kind` | `(user_agent or '').strip().lower` | 24 |
| unresolved_call | `admin_key_client_kind` | `(user_agent or '').strip` | 24 |
| unresolved_call | `admin_key_client_kind` | `agent.startswith` | 25 |
| unresolved_call | `admin_key_client_kind` | `agent.startswith` | 27 |
| unresolved_call | `admin_key_client_kind` | `agent.startswith` | 29 |
| external_call | `utc_now` | `datetime.now` | 13 |
| step_limit | `bootstrap` | `first 12 steps` | 0 |

## Behavior

This flow starts at `bootstrap` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

Uses the configured operator credential to assign the first verified owner through a singleton compare-and-set. Repeating bootstrap cannot replace an established owner.

# confirm_local_admin

**Entry point:** `confirm_local_admin` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_elevation](../modules/admin_elevation.md), [app_maintenance](../modules/app_maintenance.md), [authority](../modules/authority.md), [config](../modules/config.md), and 4 more

**Complete modules touched:**

- [admin_elevation](../modules/admin_elevation.md)
- [app_maintenance](../modules/app_maintenance.md)
- [authority](../modules/authority.md)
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
    participant p0 as confirm_local_admin (backend/app/routers/identity.py)
    participant p1 as get_settings
    participant p2 as require_identity_writes
    participant p3 as confirm_local_admin (backend/app/services/admin_elevation.py)
    participant p4 as AuthorityError
    participant p5 as refuse_if_local_codes_rate_limited
    participant p6 as _count
    participant p7 as _refusals
    participant p8 as _rate_limited
    participant p9 as refuse
    participant p10 as record
    participant p11 as now
    participant p12 as Settings
    participant p13 as MaintenanceModeError
    participant p14 as internal_authority
    participant p15 as code_digest
    participant p16 as _local_workspace
    participant p17 as _local_session
    participant p18 as utc_now
    participant p19 as CommandAudit
    participant p20 as update
    participant p21 as db.info.get (backend/app/routers/identity.py:confirm_local_admin)
    participant p22 as db.execute
    participant p23 as update(…).where(…).values(…).execution_options
    participant p24 as update(…).where(…).values
    participant p25 as update(…).where
    participant p26 as LocalAdminCode.used_at.is_
    participant p27 as timedelta
    participant p28 as secrets.token_urlsafe
    participant p29 as db.flush (backend/app/services/admi…ion.py:confirm_local_admin)
    participant p30 as session.elevated_until.isoformat
    p0->>p1: get_settings
    p0->>p2: require_identity_writes
    p0->>p3: confirm_local_admin (backend/app/services/admin_elevation.py)
    p0->>p4: AuthorityError
    p3->>p5: refuse_if_local_codes_rate_limited
    p5->>p6: _count
    p5->>p7: _refusals
    p5->>p8: _rate_limited
    p5->>p9: refuse
    p9->>p10: record
    p7->>p11: now
    p1->>p12: Settings
    p2->>p13: MaintenanceModeError
    p3->>p14: internal_authority
    p3->>p15: code_digest
    p5->>p16: _local_workspace
    p5->>p17: _local_session
    p11->>p18: utc_now
    p10->>p19: CommandAudit
    p3-->>p20: update(LocalAdminCode)
    p0-->>p21: db.info.get (backend/app/routers/identity.py:confirm_local_admin)('authority')
    p3-->>p22: db.execute(...)
    p3-->>p23: update(…).where(…).values(…).execution_options(synchronize_session=False)
    p3-->>p24: update(…).where(…).values(used_at=issued)
    p3-->>p25: update(…).where(..., LocalAdminCode.used_at.is_(...), ...)
    p3-->>p26: LocalAdminCode.used_at.is_(None)
    p3-->>p27: timedelta(seconds=...)
    p3-->>p28: secrets.token_urlsafe(32)
    p3-->>p29: db.flush (backend/app/services/admi…ion.py:confirm_local_admin)
    p3-->>p30: session.elevated_until.isoformat
```

> Call sequence diagram shows 30 of 70 interactions; 40 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 7 (4 omitted); unresolved 8 of 27 (19 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/identity_service.py:require_identity_writes` | 6 | [backend/app/config.py](../modules/config.md) | internal | 2 |
| `backend/app/services/admin_elevation.py:_local_workspace` | 12 | - | unresolved | 2 |
| `backend/app/services/admin_elevation.py:_local_session` | 15 | - | unresolved | 3 |
| `backend/app/services/admin_elevation.py:_count` | 19 | [backend/app/authority.py](../modules/authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 20 | - | unresolved | 1 |
| `backend/app/services/admin_elevation.py:_count` | 19 | - | unresolved | 1 |
| `backend/app/services/admin_elevation.py:_refusals` | 23 | - | unresolved | 3 |
| `backend/app/services/admin_elevation.py:_refusals` | 23 | - | external | 2 |
> Omission summary shows 8 of 20 groups; 12 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 37; effect analysis evaluated: 31, partial: 0, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 31 source steps with known totals: observed: 105, emitted: 105, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `confirm_local_admin (backend/app/routers/identity.py)` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `db.info.get (backend/app/routers/identity.py:confirm_local_admin)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `require_identity_writes` | `available` | `evaluated` | `available` | `0` | `0` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `MaintenanceModeError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `confirm_local_admin (backend/app/services/admin_elevation.py)` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `refuse_if_local_codes_rate_limited` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `_local_workspace` | `available` | `evaluated` | `available` | `1` | `1` | `0` |

```mermaid
flowchart LR
    s1["1. confirm_local_admin (backend/app/routers/identity.py)"]
    s2["2. db.info.get (backend/app/routers/identity.py:confirm_local_admin)"]
    s3["3. get_settings"]
    s4["4. Settings"]
    s5["5. AuthorityError"]
    s6["6. require_identity_writes"]
    s7["7. get_settings"]
    s8["8. MaintenanceModeError"]
    s9["9. get_settings"]
    s10["10. confirm_local_admin (backend/app/services/admin_elevation.py)"]
    s11["11. refuse_if_local_codes_rate_limited"]
    s12["12. _local_workspace"]
    s1 -. "db.info.get (backend/app/routers/identity.py:confirm_local_admin)('authority')" .-> s2
    s1 -->|"get_settings(data not statically known)"| s3
    s3 -->|"Settings(data not statically known)"| s4
    s1 -->|"AuthorityError('local_admin_unavailable', 'Only a trusted-local browser confirms admin access with a local code.', 409)"| s5
    s1 -->|"require_identity_writes(data not statically known)"| s6
    s6 -->|"get_settings(data not statically known)"| s7
    s6 -->|"MaintenanceModeError(operation='identity lifecycle', mode=...)"| s8
    s6 -->|"get_settings(data not statically known)"| s9
    s1 -->|"confirm_local_admin (backend/app/services/admin_elevation.py)(db, session, data.code, correlation_id=authority.correlation_id)"| s10
    s10 -->|"refuse_if_local_codes_rate_limited(db, session_id=session.id, correlation_id=correlation_id)"| s11
    s11 -->|"_local_workspace(data not statically known)"| s12
    click s1 "../modules/routers_identity.md"
    click s3 "../modules/config.md"
    click s4 "../modules/config.md"
    click s5 "../modules/authority.md"
    click s6 "../modules/identity_service.md"
    click s7 "../modules/config.md"
    click s8 "../modules/app_maintenance.md"
    click s9 "../modules/config.md"
    click s10 "../modules/admin_elevation.md"
    click s11 "../modules/admin_elevation.md"
    click s12 "../modules/admin_elevation.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `confirm_local_admin (backend/app/routers/identity.py)` | `data: LocalAdminConfirmation`, `response: Response`, `db: Database`, `session: Annotated[UserSession, Depends(get_current_session)]` | - | `response.headers[...]` | `{...}` |
| `db.info.get (backend/app/routers/identity.py:confirm_local_admin)` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `require_identity_writes` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `MaintenanceModeError` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `confirm_local_admin (backend/app/services/admin_elevation.py)` | `db`, `session`, `code`, `correlation_id` | `ELEVATION_GRANTED` | `session.local_admin_confirmed_at`, `session.elevated_until`, `session.csrf_token` | `session` |
| `refuse_if_local_codes_rate_limited` | `db`, `session_id`, `correlation_id` | `LOCAL_WORKSPACE_FAILURE_LIMIT`, `FAILURE_LIMIT` | - | - |
| `_local_workspace` | - | - | - | `(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| confirm_local_admin (backend/app/routers/identity.py) | db.info.get (backend/app/routers/identity.py:confirm_local_admin) | 302 | `db.info.get('authority')` |
| confirm_local_admin (backend/app/routers/identity.py) | get_settings | 303 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| confirm_local_admin (backend/app/routers/identity.py) | AuthorityError | 305 | `AuthorityError('local_admin_unavailable', 'Only a trusted-local browser confirms admin access with a local code.', 409)` |
| confirm_local_admin (backend/app/routers/identity.py) | require_identity_writes | 306 | `require_identity_writes(data not statically known)` |
| require_identity_writes | get_settings | 35 | `get_settings(data not statically known)` |
| require_identity_writes | MaintenanceModeError | 36 | `MaintenanceModeError(operation='identity lifecycle', mode=...)` |
| require_identity_writes | get_settings | 36 | `get_settings(data not statically known)` |
| confirm_local_admin (backend/app/routers/identity.py) | confirm_local_admin (backend/app/services/admin_elevation.py) | 307 | `admin_elevation.confirm_local_admin(db, session, data.code, correlation_id=authority.correlation_id)` |
| confirm_local_admin (backend/app/services/admin_elevation.py) | refuse_if_local_codes_rate_limited | 195 | `refuse_if_local_codes_rate_limited(db, session_id=session.id, correlation_id=correlation_id)` |
| refuse_if_local_codes_rate_limited | _local_workspace | 139 | `_local_workspace(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `confirm_local_admin` | `db.info.get` | 302 |
| step_limit | `confirm_local_admin` | `first 12 steps` | 0 |

## Behavior

`POST /api/auth/local-admin/confirm` confirms a trusted-local browser as workspace admin with a single-use code minted on the server machine by `python -m app.cli.local_admin_code`. It is available only in `trusted_local` mode, to a writable local session without a signed-in principal; anything else is refused with `local_admin_unavailable` (409).

Wrong codes are limited to five per browser session and fifty across the workspace in 15 minutes; while a limit holds one rate-limit refusal is audited per scope. The code (normalized, hashed) must be unused and unexpired; it is consumed atomically. A wrong, used or expired code is refused with `local_admin_code_invalid` (403) and the refusal is committed to the audit before the error. On success the session keeps its local-admin confirmation until it ends, is elevated for the step-up lifetime, receives a CSRF token if it had none, and an `admin_elevation_granted` row is written. The response returns `elevated_until` and the CSRF token that admin writes from this session must carry.

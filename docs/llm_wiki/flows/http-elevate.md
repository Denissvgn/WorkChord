# elevate

**Entry point:** `elevate` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_elevation](../modules/admin_elevation.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), and 5 more

**Complete modules touched:**

- [admin_elevation](../modules/admin_elevation.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_identity](../modules/routers_identity.md)
- [session_service](../modules/session_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as elevate
    participant p1 as get_settings
    participant p2 as _get_session_by_token
    participant p3 as require_workspace_admin_authority
    participant p4 as refuse_if_rate_limited
    participant p5 as _cookie_options
    participant p6 as AuthorityError
    participant p7 as IdentityService
    participant p8 as record
    participant p9 as recent_failures
    participant p10 as local_integrity_refusal
    participant p11 as refuse
    participant p12 as _rate_limited
    participant p13 as request_integrity_refusal
    participant p14 as _count
    participant p15 as _refusals
    participant p16 as now
    participant p17 as Settings
    participant p18 as is_workspace_admin
    participant p19 as _token_digest
    participant p20 as as_utc
    participant p21 as utc_now
    participant p22 as _local_session
    participant p23 as internal_authority
    participant p24 as CommandAudit
    participant p25 as RedirectResponse
    participant p26 as db.info.get (backend/app/routers/identity.py:elevate)
    participant p27 as request.cookies.get
    participant p28 as IdentityService(…).begin_login
    participant p29 as response.set_cookie
    participant p30 as _SESSION_TOKEN_PATTERN.fullmatch
    p0->>p1: get_settings
    p0->>p2: _get_session_by_token
    p0->>p3: require_workspace_admin_authority
    p0->>p4: refuse_if_rate_limited
    p0->>p5: _cookie_options
    p0->>p6: AuthorityError
    p0->>p7: IdentityService
    p0->>p8: record
    p4->>p9: recent_failures
    p3->>p10: local_integrity_refusal
    p4->>p11: refuse
    p4->>p12: _rate_limited
    p10->>p13: request_integrity_refusal
    p9->>p14: _count
    p9->>p15: _refusals
    p15->>p16: now
    p1->>p17: Settings
    p3->>p18: is_workspace_admin
    p2->>p19: _token_digest
    p2->>p20: as_utc
    p2->>p21: utc_now
    p9->>p22: _local_session
    p14->>p23: internal_authority
    p8->>p24: CommandAudit
    p0-->>p25: RedirectResponse(url, status_code=303, headers={...})
    p0-->>p26: db.info.get (backend/app/routers/identity.py:elevate)('authority')
    p0-->>p27: request.cookies.get(settings.session_cookie_name)
    p0-->>p28: IdentityService(…).begin_login(return_to, elevate_session_id=authority.session_id)
    p0-->>p29: response.set_cookie('workchord_login', browser, max_age=600, httponly=True, secure=options[...], samesite='lax', path=options[...])
    p2-->>p30: _SESSION_TOKEN_PATTERN.fullmatch(token)
```

> Call sequence diagram shows 30 of 63 interactions; 33 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 6 (5 omitted); unresolved 5 of 23 (18 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/session_service.py:_get_session_by_token` | 6 | - | unresolved | 3 |
| `backend/app/services/session_service.py:_get_session_by_token` | 6 | - | external | 1 |
| `backend/app/services/session_service.py:_token_digest` | 11 | - | unresolved | 2 |
| `backend/app/services/session_service.py:_token_digest` | 11 | - | external | 1 |
| `backend/app/utils/time.py:as_utc` | 16 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 19 | - | external | 1 |
| `backend/app/routers/identity.py:elevate` | 1 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/http_authority.py:request_integrity_refusal` | 26 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
> Omission summary shows 8 of 22 groups; 14 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 35; effect analysis evaluated: 26, partial: 0, unavailable: 9. Counts include steps omitted from the displayed trace.

Collector observations for 26 source steps with known totals: observed: 104, emitted: 104, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `elevate` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `db.info.get (backend/app/routers/identity.py:elevate)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_get_session_by_token` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `_SESSION_TOKEN_PATTERN.fullmatch` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/sess…e.py:_get_session_by_token)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_token_digest` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `hashlib.sha256(…).hexdigest` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. elevate"]
    s2["2. db.info.get (backend/app/routers/identity.py:elevate)"]
    s3["3. get_settings"]
    s4["4. Settings"]
    s5["5. AuthorityError"]
    s6["6. _get_session_by_token"]
    s7["7. _SESSION_TOKEN_PATTERN.fullmatch"]
    s8["8. db.execute"]
    s9["9. select(…).where"]
    s10["10. select (backend/app/services/sess…e.py:_get_session_by_token)"]
    s11["11. _token_digest"]
    s12["12. hashlib.sha256(…).hexdigest"]
    s1 -. "db.info.get (backend/app/routers/identity.py:elevate)('authority')" .-> s2
    s1 -->|"get_settings(data not statically known)"| s3
    s3 -->|"Settings(data not statically known)"| s4
    s1 -->|"AuthorityError('local_admin_code_required', 'Confirm admin access with a code from the local admin code command on the server.', 409)"| s5
    s1 -->|"_get_session_by_token(db, request.cookies.get(...))"| s6
    s6 -. "_SESSION_TOKEN_PATTERN.fullmatch(token)" .-> s7
    s6 -. "db.execute(...)" .-> s8
    s6 -. "select(…).where(...)" .-> s9
    s6 -. "select (backend/app/services/sess…e.py:_get_session_by_token)(UserSession)" .-> s10
    s6 -->|"_token_digest(token)"| s11
    s11 -. "hashlib.sha256(…).hexdigest(data not statically known)" .-> s12
    click s1 "../modules/routers_identity.md"
    click s3 "../modules/config.md"
    click s4 "../modules/config.md"
    click s5 "../modules/app_authority.md"
    click s6 "../modules/session_service.md"
    click s11 "../modules/session_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `elevate` | `request: Request`, `db: Database`, `return_to: str` | - | - | `response` |
| `db.info.get (backend/app/routers/identity.py:elevate)` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `_get_session_by_token` | `db: AsyncSession`, `token: str \| None` | `UserSession` | - | `None`, `None`, `None`, `session` |
| `_SESSION_TOKEN_PATTERN.fullmatch` | - | - | - | - |
| `db.execute` | - | - | - | - |
| `select(…).where` | - | - | - | - |
| `select (backend/app/services/sess…e.py:_get_session_by_token)` | - | - | - | - |
| `_token_digest` | `token: str` | - | - | `...` |
| `hashlib.sha256(…).hexdigest` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| elevate | db.info.get (backend/app/routers/identity.py:elevate) | 283 | `db.info.get('authority')` |
| elevate | get_settings | 284 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| elevate | AuthorityError | 286 | `AuthorityError('local_admin_code_required', 'Confirm admin access with a code from the local admin code command on the server.', 409)` |
| elevate | _get_session_by_token | 288 | `_get_session_by_token(db, request.cookies.get(...))` |
| _get_session_by_token | _SESSION_TOKEN_PATTERN.fullmatch | 143 | `_SESSION_TOKEN_PATTERN.fullmatch(token)` |
| _get_session_by_token | db.execute | 145 | `db.execute(...)` |
| _get_session_by_token | select(…).where | 146 | `select(UserSession).where(...)` |
| _get_session_by_token | select (backend/app/services/sess…e.py:_get_session_by_token) | 146 | `select(UserSession)` |
| _get_session_by_token | _token_digest | 146 | `_token_digest(token)` |
| _token_digest | hashlib.sha256(…).hexdigest | 43 | `hashlib.sha256(token.encode('utf-8')).hexdigest(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `elevate` | `db.info.get` | 283 |
| unresolved_call | `_get_session_by_token` | `_SESSION_TOKEN_PATTERN.fullmatch` | 143 |
| unresolved_call | `_get_session_by_token` | `db.execute` | 145 |
| unresolved_call | `_get_session_by_token` | `select(UserSession).where` | 146 |
| external_call | `_get_session_by_token` | `select` | 146 |
| unresolved_call | `_token_digest` | `hashlib.sha256(token.encode('utf-8')).hexdigest` | 43 |
| step_limit | `elevate` | `first 12 steps` | 0 |

## Behavior

This flow starts at `elevate` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

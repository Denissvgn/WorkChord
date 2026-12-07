# elevate

**Entry point:** `elevate` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_elevation](../modules/admin_elevation.md), [authority](../modules/authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), and 5 more

**Complete modules touched:**

- [admin_elevation](../modules/admin_elevation.md)
- [authority](../modules/authority.md)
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
    participant p10 as refuse
    participant p11 as _rate_limited
    participant p12 as _count
    participant p13 as _refusals
    participant p14 as now
    participant p15 as Settings
    participant p16 as is_workspace_admin
    participant p17 as _token_digest
    participant p18 as as_utc
    participant p19 as utc_now
    participant p20 as _local_session
    participant p21 as internal_authority
    participant p22 as CommandAudit
    participant p23 as RedirectResponse
    participant p24 as db.info.get (backend/app/routers/identity.py:elevate)
    participant p25 as request.cookies.get
    participant p26 as IdentityService(…).begin_login
    participant p27 as response.set_cookie
    participant p28 as _SESSION_TOKEN_PATTERN.fullmatch
    participant p29 as db.execute
    participant p30 as select(…).where
    p0->>p1: get_settings
    p0->>p2: _get_session_by_token
    p0->>p3: require_workspace_admin_authority
    p0->>p4: refuse_if_rate_limited
    p0->>p5: _cookie_options
    p0->>p6: AuthorityError
    p0->>p7: IdentityService
    p0->>p8: record
    p4->>p9: recent_failures
    p4->>p10: refuse
    p4->>p11: _rate_limited
    p9->>p12: _count
    p9->>p13: _refusals
    p13->>p14: now
    p1->>p15: Settings
    p3->>p16: is_workspace_admin
    p2->>p17: _token_digest
    p2->>p18: as_utc
    p2->>p19: utc_now
    p9->>p20: _local_session
    p12->>p21: internal_authority
    p8->>p22: CommandAudit
    p0-->>p23: RedirectResponse(url, status_code=303, headers={...})
    p0-->>p24: db.info.get (backend/app/routers/identity.py:elevate)('authority')
    p0-->>p25: request.cookies.get(settings.session_cookie_name)
    p0-->>p26: IdentityService(…).begin_login(return_to, elevate_session_id=authority.session_id)
    p0-->>p27: response.set_cookie('workchord_login', browser, max_age=600, httponly=True, secure=options[...], samesite='lax', path=options[...])
    p2-->>p28: _SESSION_TOKEN_PATTERN.fullmatch(token)
    p2-->>p29: db.execute(...)
    p2-->>p30: select(…).where(...)
```

> Call sequence diagram shows 30 of 60 interactions; 30 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 6 (5 omitted); unresolved 7 of 23 (16 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/session_service.py:_get_session_by_token` | 6 | - | external | 1 |
| `backend/app/services/session_service.py:_token_digest` | 11 | - | unresolved | 2 |
| `backend/app/services/session_service.py:_token_digest` | 11 | - | external | 1 |
| `backend/app/services/session_service.py:_get_session_by_token` | 6 | - | unresolved | 1 |
| `backend/app/utils/time.py:as_utc` | 16 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 19 | - | external | 1 |
| `backend/app/routers/identity.py:elevate` | 1 | [backend/app/authority.py](../modules/authority.md) | internal | 1 |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 23 | [backend/app/authority.py](../modules/authority.md) | internal | 2 |
> Omission summary shows 8 of 21 groups; 13 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 32; effect analysis evaluated: 24, partial: 0, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 24 source steps with known totals: observed: 92, emitted: 92, omitted: 0. Unavailable totals are excluded.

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
    click s5 "../modules/authority.md"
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
| elevate | db.info.get (backend/app/routers/identity.py:elevate) | 265 | `db.info.get('authority')` |
| elevate | get_settings | 266 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| elevate | AuthorityError | 268 | `AuthorityError('local_admin_code_required', 'Confirm admin access with a code from the local admin code command on the server.', 409)` |
| elevate | _get_session_by_token | 270 | `_get_session_by_token(db, request.cookies.get(...))` |
| _get_session_by_token | _SESSION_TOKEN_PATTERN.fullmatch | 73 | `_SESSION_TOKEN_PATTERN.fullmatch(token)` |
| _get_session_by_token | db.execute | 75 | `db.execute(...)` |
| _get_session_by_token | select(…).where | 76 | `select(UserSession).where(...)` |
| _get_session_by_token | select (backend/app/services/sess…e.py:_get_session_by_token) | 76 | `select(UserSession)` |
| _get_session_by_token | _token_digest | 76 | `_token_digest(token)` |
| _token_digest | hashlib.sha256(…).hexdigest | 29 | `hashlib.sha256(token.encode('utf-8')).hexdigest(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `elevate` | `db.info.get` | 265 |
| unresolved_call | `_get_session_by_token` | `_SESSION_TOKEN_PATTERN.fullmatch` | 73 |
| unresolved_call | `_get_session_by_token` | `db.execute` | 75 |
| unresolved_call | `_get_session_by_token` | `select(UserSession).where` | 76 |
| external_call | `_get_session_by_token` | `select` | 76 |
| unresolved_call | `_token_digest` | `hashlib.sha256(token.encode('utf-8')).hexdigest` | 29 |
| step_limit | `elevate` | `first 12 steps` | 0 |

## Behavior

`GET /api/auth/elevate` starts a step-up for a signed-in workspace admin. It requires the cookie session of this browser (not an observer or bearer) and the owner or operator role; a trusted-local caller is refused with `local_admin_code_required` and must use a local admin code instead. Failed elevations are counted per person: after five refusals in 15 minutes the start is refused with `elevation_rate_limited` (429).

It records an `admin_elevation_started` audit row, stores an OIDC login attempt with purpose `elevate` bound to this session, sets the short-lived `workchord_login` browser cookie and redirects (303) to the identity provider with `prompt=login` and `max_age=0`. The callback then elevates the same session for the configured step-up lifetime (see the `IdentityService._finish_elevation` workflow) and returns to the sanitized `return_to` path. Elevation is never extended by use.

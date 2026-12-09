# native_token

**Entry point:** `native_token` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [identity_service](../modules/identity_service.md), and 3 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [routers_identity](../modules/routers_identity.md)
- [session_service](../modules/session_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as native_token
    participant p1 as _get_session_by_token
    participant p2 as get_client_ip
    participant p3 as session_grant
    participant p4 as is_agent_admin_session
    participant p5 as AuthorityError
    participant p6 as internal_authority
    participant p7 as IdentityService
    participant p8 as renewable_until
    participant p9 as get_settings
    participant p10 as session_lifetimes
    participant p11 as _parse_address
    participant p12 as _token_digest
    participant p13 as as_utc
    participant p14 as _note_untrusted_proxy
    participant p15 as utc_now
    participant p16 as Settings
    participant p17 as ip_network
    participant p18 as request.headers.get (backend/app/routers/identity.py:native_token)
    participant p19 as authorization.partition
    participant p20 as IdentityService(…).renew_session
    participant p21 as db.info.get
    participant p22 as _SESSION_TOKEN_PATTERN.fullmatch
    participant p23 as db.execute
    participant p24 as select(…).where
    participant p25 as select
    participant p26 as trusted
    participant p27 as request.headers.get(…).strip
    participant p28 as result.scalar_one_or_none
    participant p29 as request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)
    p0->>p1: _get_session_by_token
    p0->>p2: get_client_ip
    p0->>p3: session_grant
    p0->>p4: is_agent_admin_session
    p0->>p5: AuthorityError
    p0->>p6: internal_authority
    p0->>p7: IdentityService
    p3->>p8: renewable_until
    p2->>p9: get_settings
    p8->>p10: session_lifetimes
    p2->>p11: _parse_address
    p1->>p12: _token_digest
    p1->>p13: as_utc
    p2->>p14: _note_untrusted_proxy
    p1->>p15: utc_now
    p9->>p16: Settings
    p2-->>p17: ip_network(network, strict=False)
    p0-->>p18: request.headers.get (backend/app/routers/identity.py:native_token)('Authorization')
    p0-->>p19: authorization.partition(' ')
    p0-->>p20: IdentityService(…).renew_session(source_id, ..., request.headers.get(...), rotate=rotate)
    p0-->>p18: request.headers.get (backend/app/routers/identity.py:native_token)('User-Agent')
    p6-->>p21: db.info.get('authority_internal', False)
    p1-->>p22: _SESSION_TOKEN_PATTERN.fullmatch(token)
    p1-->>p23: db.execute(...)
    p1-->>p24: select(…).where(...)
    p1-->>p25: select(UserSession)
    p2-->>p26: trusted(peer)
    p2-->>p27: request.headers.get(…).strip
    p1-->>p28: result.scalar_one_or_none
    p2-->>p29: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Forwarded-For', '')
```

> Call sequence diagram shows 30 of 58 interactions; 28 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 11 (9 omitted); unresolved 12 of 25 (13 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/identity.py:native_token` | 1 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/session_service.py:_token_digest` | 13 | - | unresolved | 2 |
| `backend/app/services/session_service.py:_token_digest` | 13 | - | external | 1 |
| `backend/app/utils/time.py:as_utc` | 18 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 21 | - | external | 1 |
| `backend/app/services/session_service.py:_parse_address` | 31 | - | external | 2 |
| `backend/app/services/session_service.py:_parse_address` | 31 | - | unresolved | 1 |
| `backend/app/services/session_service.py:_note_untrusted_proxy` | 38 | - | unresolved | 4 |
> Omission summary shows 8 of 14 groups; 6 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 23; effect analysis evaluated: 18, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 18 source steps with known totals: observed: 66, emitted: 66, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `native_token` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `is_agent_admin_session` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `request.headers.get (backend/app/routers/identity.py:native_token)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_get_session_by_token` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `_SESSION_TOKEN_PATTERN.fullmatch` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. native_token"]
    s2["2. is_agent_admin_session"]
    s3["3. AuthorityError"]
    s4["4. AuthorityError"]
    s5["5. request.headers.get (backend/app/routers/identity.py:native_token)"]
    s6["6. internal_authority"]
    s7["7. db.info.get"]
    s8["8. _get_session_by_token"]
    s9["9. _SESSION_TOKEN_PATTERN.fullmatch"]
    s10["10. db.execute"]
    s11["11. select(…).where"]
    s12["12. select"]
    s1 -->|"is_agent_admin_session(authority)"| s2
    s1 -->|"AuthorityError('session_renewal_unavailable', 'An agent admin session is never renewed. Ask for a new one.', 401)"| s3
    s1 -->|"AuthorityError(data not statically known)"| s4
    s1 -. "request.headers.get (backend/app/routers/identity.py:native_token)('Authorization')" .-> s5
    s1 -->|"internal_authority(db)"| s6
    s6 -. "db.info.get('authority_internal', False)" .-> s7
    s1 -->|"_get_session_by_token(db, ...)"| s8
    s8 -. "_SESSION_TOKEN_PATTERN.fullmatch(token)" .-> s9
    s8 -. "db.execute(...)" .-> s10
    s8 -. "select(…).where(...)" .-> s11
    s8 -. "select(UserSession)" .-> s12
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/http_authority.md"
    click s3 "../modules/app_authority.md"
    click s4 "../modules/app_authority.md"
    click s6 "../modules/app_authority.md"
    click s8 "../modules/session_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `native_token` | `request: Request`, `response: Response`, `db: Database` | - | `response.headers[...]` | `session_grant(...)` |
| `is_agent_admin_session` | `authority` | - | - | `...` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `request.headers.get (backend/app/routers/identity.py:native_token)` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `_get_session_by_token` | `db: AsyncSession`, `token: str \| None` | `UserSession` | - | `None`, `None`, `None`, `session` |
| `_SESSION_TOKEN_PATTERN.fullmatch` | - | - | - | - |
| `db.execute` | - | - | - | - |
| `select(…).where` | - | - | - | - |
| `select` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| native_token | is_agent_admin_session | 581 | `is_agent_admin_session(authority)` |
| native_token | AuthorityError | 582 | `AuthorityError('session_renewal_unavailable', 'An agent admin session is never renewed. Ask for a new one.', 401)` |
| native_token | AuthorityError | 584 | `AuthorityError(data not statically known)` |
| native_token | request.headers.get (backend/app/routers/identity.py:native_token) | 586 | `request.headers.get('Authorization')` |
| native_token | internal_authority | 588 | `internal_authority(db)` |
| internal_authority | db.info.get | 160 | `db.info.get('authority_internal', False)` |
| native_token | _get_session_by_token | 589 | `_get_session_by_token(db, ...)` |
| _get_session_by_token | _SESSION_TOKEN_PATTERN.fullmatch | 143 | `_SESSION_TOKEN_PATTERN.fullmatch(token)` |
| _get_session_by_token | db.execute | 145 | `db.execute(...)` |
| _get_session_by_token | select(…).where | 146 | `select(UserSession).where(...)` |
| _get_session_by_token | select | 146 | `select(UserSession)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `native_token` | `request.headers.get` | 586 |
| unresolved_call | `internal_authority` | `db.info.get` | 160 |
| unresolved_call | `_get_session_by_token` | `_SESSION_TOKEN_PATTERN.fullmatch` | 143 |
| unresolved_call | `_get_session_by_token` | `db.execute` | 145 |
| unresolved_call | `_get_session_by_token` | `select(UserSession).where` | 146 |
| external_call | `_get_session_by_token` | `select` | 146 |
| step_limit | `native_token` | `first 12 steps` | 0 |

## Behavior

Exchanges a browser session for a native bearer session, or renews a native or observer session. The successor keeps the caller's access level, client label and original sign-in time, so renewal stops at the absolute cap for that access level and an observer never becomes a full session. A bearer caller is rotated: its old token is revoked when the new one is issued, while the documented cookie exchange leaves the browser signed in. The response states `access` and `renewable_until`.

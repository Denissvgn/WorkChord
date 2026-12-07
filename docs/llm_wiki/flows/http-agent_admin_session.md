# agent_admin_session

**Entry point:** `agent_admin_session` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [authority](../modules/authority.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), [routers_identity](../modules/routers_identity.md), and 1 more

**Complete modules touched:**

- [authority](../modules/authority.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [routers_identity](../modules/routers_identity.md)
- [session_service](../modules/session_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as agent_admin_session
    participant p1 as AuthorityError
    participant p2 as IdentityService(…).issue_agent_admin_session
    participant p3 as IdentityService
    participant p4 as get_client_ip
    participant p5 as request.headers.get (backend/app/routers/identity.py:agent_admin_session)
    participant p6 as _cookie_options
    participant p7 as get_settings
    participant p8 as response.set_cookie
    participant p9 as ip_address
    participant p10 as any
    participant p11 as ip_network
    participant p12 as request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)
    participant p13 as forwarded_for.split(…)[…].strip
    participant p14 as forwarded_for.split
    participant p15 as real_ip.strip
    participant p16 as Settings
    p0->>p1: AuthorityError
    p0-->>p2: IdentityService(…).issue_agent_admin_session(authority, ..., request.headers.get(...))
    p0->>p3: IdentityService
    p0->>p4: get_client_ip
    p0-->>p5: request.headers.get (backend/app/routers/identity.py:agent_admin_session)('User-Agent')
    p0->>p6: _cookie_options
    p0->>p7: get_settings
    p0-->>p8: response.set_cookie(value=raw, **=options)
    p0->>p7: get_settings
    p4-->>p9: ip_address(direct_ip)
    p6->>p7: get_settings
    p4-->>p10: any(...)
    p4-->>p11: ip_network(network, strict=False)
    p4->>p7: get_settings
    p4-->>p12: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Forwarded-For')
    p4-->>p13: forwarded_for.split(…)[…].strip
    p4-->>p14: forwarded_for.split(',')
    p4-->>p12: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Real-IP')
    p4-->>p15: real_ip.strip
    p7->>p16: Settings
```

> Call sequence diagram shows 20 of 20 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 3 (0 omitted); unresolved 8 of 8 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 10; effect analysis evaluated: 7, partial: 0, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 7 source steps with known totals: observed: 16, emitted: 16, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `agent_admin_session` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `IdentityService(…).issue_agent_admin_session` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IdentityService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `get_client_ip` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `ip_address` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ip_network` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `forwarded_for.split(…)[…].strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. agent_admin_session"]
    s2["2. AuthorityError"]
    s3["3. IdentityService(…).issue_agent_admin_session"]
    s4["4. IdentityService"]
    s5["5. get_client_ip"]
    s6["6. ip_address"]
    s7["7. any"]
    s8["8. ip_network"]
    s9["9. get_settings"]
    s10["10. Settings"]
    s11["11. request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)"]
    s12["12. forwarded_for.split(…)[…].strip"]
    s1 -->|"AuthorityError('agent_scope_required', 'A read-only admin session needs an agent key that holds admin:read.')"| s2
    s1 -. "IdentityService(…).issue_agent_admin_session(authority, ..., request.headers.get(...))" .-> s3
    s1 -->|"IdentityService(db)"| s4
    s1 -->|"get_client_ip(request)"| s5
    s5 -. "ip_address(direct_ip)" .-> s6
    s5 -. "any(...)" .-> s7
    s5 -. "ip_network(network, strict=False)" .-> s8
    s5 -->|"get_settings(data not statically known)"| s9
    s9 -->|"Settings(data not statically known)"| s10
    s5 -. "request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Forwarded-For')" .-> s11
    s5 -. "forwarded_for.split(…)[…].strip(data not statically known)" .-> s12
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/authority.md"
    click s4 "../modules/identity_service.md"
    click s5 "../modules/session_service.md"
    click s9 "../modules/config.md"
    click s10 "../modules/config.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `agent_admin_session` | `request: Request`, `response: Response`, `db: Database` | `ADMIN_READ_SCOPE` | `options[...]`, `response.headers[...]` | `{...}` |
| `AuthorityError` | - | - | - | - |
| `IdentityService(…).issue_agent_admin_session` | - | - | - | - |
| `IdentityService` | - | - | - | - |
| `get_client_ip` | `request: Request` | - | - | `...`, `real_ip.strip(...)`, `direct_ip` |
| `ip_address` | - | - | - | - |
| `any` | - | - | - | - |
| `ip_network` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)` | - | - | - | - |
| `forwarded_for.split(…)[…].strip` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| agent_admin_session | AuthorityError | 577 | `AuthorityError('agent_scope_required', 'A read-only admin session needs an agent key that holds admin:read.')` |
| agent_admin_session | IdentityService(…).issue_agent_admin_session | 578 | `IdentityService(db).issue_agent_admin_session(authority, ..., request.headers.get(...))` |
| agent_admin_session | IdentityService | 578 | `IdentityService(db)` |
| agent_admin_session | get_client_ip | 579 | `get_client_ip(request)` |
| get_client_ip | ip_address | 52 | `ip_address(direct_ip)` |
| get_client_ip | any | 53 | `any(...)` |
| get_client_ip | ip_network | 54 | `ip_network(network, strict=False)` |
| get_client_ip | get_settings | 55 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| get_client_ip | request.headers.get (backend/app/services/sess…n_service.py:get_client_ip) | 60 | `request.headers.get('X-Forwarded-For')` |
| get_client_ip | forwarded_for.split(…)[…].strip | 62 | `forwarded_for.split(',')[0].strip(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `agent_admin_session` | `IdentityService(db).issue_agent_admin_session` | 578 |
| external_call | `get_client_ip` | `ip_address` | 52 |
| external_call | `get_client_ip` | `any` | 53 |
| external_call | `get_client_ip` | `ip_network` | 54 |
| unresolved_call | `get_client_ip` | `request.headers.get` | 60 |
| unresolved_call | `get_client_ip` | `forwarded_for.split(',')[0].strip` | 62 |
| step_limit | `agent_admin_session` | `first 12 steps` | 0 |

## Behavior

`POST /api/auth/agent-admin-session` exchanges an agent key that holds `admin:read` for a short read-only admin browser session. Only an agent key credential qualifies (not an existing session); otherwise the request is refused with `agent_scope_required`.

The issued session is a cookie with access `observe`, client label `agent admin view` and a CSRF token used only for its own sign-out. It lives for `auth_agent_admin_session_seconds` from now and is never renewed (`POST /api/auth/native-token` refuses it with `session_renewal_unavailable`). Through it the browser reads what the agent key reads, admin screens included, with the same redaction and per-read audit as REST admin reads; every other write is refused as `read_only_credential`. Issuing is audited with the actor, session public id and lifetime; only the token hash is stored.

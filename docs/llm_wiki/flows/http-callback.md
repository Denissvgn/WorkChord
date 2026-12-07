# callback

**Entry point:** `callback` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [config](../modules/config.md), [identity_service](../modules/identity_service.md), [routers_identity](../modules/routers_identity.md), [session_service](../modules/session_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as callback
    participant p1 as get_settings
    participant p2 as IdentityService(…).finish_login
    participant p3 as IdentityService
    participant p4 as request.cookies.get
    participant p5 as get_client_ip
    participant p6 as request.headers.get (backend/app/routers/identity.py:callback)
    participant p7 as RedirectResponse
    participant p8 as _cookie_options
    participant p9 as response.set_cookie
    participant p10 as response.delete_cookie
    participant p11 as Settings
    participant p12 as ip_address
    participant p13 as any
    participant p14 as ip_network
    participant p15 as request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)
    participant p16 as forwarded_for.split(…)[…].strip
    participant p17 as forwarded_for.split
    participant p18 as real_ip.strip
    p0->>p1: get_settings
    p0-->>p2: IdentityService(…).finish_login(…)
    p0->>p3: IdentityService
    p0-->>p4: request.cookies.get('workchord_login')
    p0->>p5: get_client_ip
    p0-->>p6: request.headers.get (backend/app/routers/identity.py:callback)('User-Agent')
    p0-->>p4: request.cookies.get(settings.session_cookie_name)
    p0-->>p7: RedirectResponse(target, status_code=303, headers={...})
    p0->>p8: _cookie_options
    p0-->>p9: response.set_cookie(value=raw, **=options)
    p0-->>p10: response.delete_cookie('workchord_login', path=options[...], secure=options[...], httponly=True, samesite='lax')
    p1->>p11: Settings
    p5-->>p12: ip_address(direct_ip)
    p8->>p1: get_settings
    p5-->>p13: any(...)
    p5-->>p14: ip_network(network, strict=False)
    p5->>p1: get_settings
    p5-->>p15: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Forwarded-For')
    p5-->>p16: forwarded_for.split(…)[…].strip
    p5-->>p17: forwarded_for.split(',')
    p5-->>p15: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Real-IP')
    p5-->>p18: real_ip.strip
```

> Call sequence diagram shows 22 of 22 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 11 of 11 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 6, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 14, emitted: 14, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `callback` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `IdentityService(…).finish_login` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IdentityService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `request.cookies.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_client_ip` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `ip_address` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ip_network` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. callback"]
    s2["2. get_settings"]
    s3["3. Settings"]
    s4["4. IdentityService(…).finish_login"]
    s5["5. IdentityService"]
    s6["6. request.cookies.get"]
    s7["7. get_client_ip"]
    s8["8. ip_address"]
    s9["9. any"]
    s10["10. ip_network"]
    s11["11. get_settings"]
    s12["12. request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)"]
    s1 -->|"get_settings(data not statically known)"| s2
    s2 -->|"Settings(data not statically known)"| s3
    s1 -. "IdentityService(…).finish_login(…)" .-> s4
    s1 -->|"IdentityService(db)"| s5
    s1 -. "request.cookies.get('workchord_login')" .-> s6
    s1 -->|"get_client_ip(request)"| s7
    s7 -. "ip_address(direct_ip)" .-> s8
    s7 -. "any(...)" .-> s9
    s7 -. "ip_network(network, strict=False)" .-> s10
    s7 -->|"get_settings(data not statically known)"| s11
    s7 -. "request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Forwarded-For')" .-> s12
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/config.md"
    click s3 "../modules/config.md"
    click s5 "../modules/identity_service.md"
    click s7 "../modules/session_service.md"
    click s11 "../modules/config.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `callback` | `request: Request`, `db: Database`, `code: str`, `state: str` | - | `options[...]` | `response` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `IdentityService(…).finish_login` | - | - | - | - |
| `IdentityService` | - | - | - | - |
| `request.cookies.get` | - | - | - | - |
| `get_client_ip` | `request: Request` | - | - | `...`, `real_ip.strip(...)`, `direct_ip` |
| `ip_address` | - | - | - | - |
| `any` | - | - | - | - |
| `ip_network` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| callback | get_settings | 243 | `get_settings(data not statically known)` |
| get_settings | Settings | 562 | `Settings(data not statically known)` |
| callback | IdentityService(…).finish_login | 244 | `IdentityService(db).finish_login(code, state, request.cookies.get(...), ip_address=..., user_agent=request.headers.get(...), session_token=request.cookies.get(...))` |
| callback | IdentityService | 244 | `IdentityService(db)` |
| callback | request.cookies.get | 244 | `request.cookies.get('workchord_login')` |
| callback | get_client_ip | 245 | `get_client_ip(request)` |
| get_client_ip | ip_address | 52 | `ip_address(direct_ip)` |
| get_client_ip | any | 53 | `any(...)` |
| get_client_ip | ip_network | 54 | `ip_network(network, strict=False)` |
| get_client_ip | get_settings | 55 | `get_settings(data not statically known)` |
| get_client_ip | request.headers.get (backend/app/services/sess…n_service.py:get_client_ip) | 60 | `request.headers.get('X-Forwarded-For')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `callback` | `IdentityService(db).finish_login` | 244 |
| unresolved_call | `callback` | `request.cookies.get` | 244 |
| external_call | `get_client_ip` | `ip_address` | 52 |
| external_call | `get_client_ip` | `any` | 53 |
| external_call | `get_client_ip` | `ip_network` | 54 |
| unresolved_call | `get_client_ip` | `request.headers.get` | 60 |
| step_limit | `callback` | `first 12 steps` | 0 |

## Behavior

This flow starts at `callback` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

Validates the provider response before issuing an opaque human session. Issuer/subject mapping determines the principal; matching IP, display name or profile ID does not establish identity.

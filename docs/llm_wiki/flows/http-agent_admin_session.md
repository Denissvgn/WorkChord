# agent_admin_session

**Entry point:** `agent_admin_session` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), [routers_identity](../modules/routers_identity.md), and 1 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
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
    participant p9 as ip_network
    participant p10 as _parse_address
    participant p11 as trusted
    participant p12 as request.headers.getlist
    participant p13 as header.split
    participant p14 as request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)
    participant p15 as str
    participant p16 as reversed
    participant p17 as Settings
    participant p18 as ip_address
    participant p19 as value.strip
    participant p20 as isinstance
    p0->>p1: AuthorityError
    p0-->>p2: IdentityService(…).issue_agent_admin_session(authority, ..., request.headers.get(...))
    p0->>p3: IdentityService
    p0->>p4: get_client_ip
    p0-->>p5: request.headers.get (backend/app/routers/identity.py:agent_admin_session)('User-Agent')
    p0->>p6: _cookie_options
    p0->>p7: get_settings
    p0-->>p8: response.set_cookie(value=raw, **=options)
    p0->>p7: get_settings
    p4-->>p9: ip_network(network, strict=False)
    p6->>p7: get_settings
    p4->>p7: get_settings
    p4->>p10: _parse_address
    p4-->>p11: trusted(peer)
    p4-->>p12: request.headers.getlist('X-Forwarded-For')
    p4-->>p13: header.split(',')
    p4->>p10: _parse_address
    p4-->>p14: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Real-IP', '')
    p4-->>p15: str(real_ip)
    p4-->>p16: reversed(entries)
    p4->>p10: _parse_address
    p4-->>p11: trusted(address)
    p4-->>p15: str(address)
    p4-->>p15: str(address)
    p7->>p17: Settings
    p10-->>p18: ip_address(value.strip(...))
    p10-->>p19: value.strip
    p10-->>p20: isinstance(address, IPv6Address)
```

> Call sequence diagram shows 28 of 28 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 7 (0 omitted); unresolved 9 of 9 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 13; effect analysis evaluated: 10, partial: 0, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 33, emitted: 33, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `agent_admin_session` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `IdentityService(…).issue_agent_admin_session` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IdentityService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `get_client_ip` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `ip_network` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_parse_address` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `ip_address` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. agent_admin_session"]
    s2["2. AuthorityError"]
    s3["3. IdentityService(…).issue_agent_admin_session"]
    s4["4. IdentityService"]
    s5["5. get_client_ip"]
    s6["6. ip_network"]
    s7["7. get_settings"]
    s8["8. Settings"]
    s9["9. _parse_address"]
    s10["10. ip_address"]
    s11["11. value.strip"]
    s12["12. isinstance"]
    s1 -->|"AuthorityError('agent_scope_required', 'A read-only admin session needs an agent key that holds admin:read.')"| s2
    s1 -. "IdentityService(…).issue_agent_admin_session(authority, ..., request.headers.get(...))" .-> s3
    s1 -->|"IdentityService(db)"| s4
    s1 -->|"get_client_ip(request)"| s5
    s5 -. "ip_network(network, strict=False)" .-> s6
    s5 -->|"get_settings(data not statically known)"| s7
    s7 -->|"Settings(data not statically known)"| s8
    s5 -->|"_parse_address(direct_ip)"| s9
    s9 -. "ip_address(value.strip(...))" .-> s10
    s9 -. "value.strip(data not statically known)" .-> s11
    s9 -. "isinstance(address, IPv6Address)" .-> s12
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/app_authority.md"
    click s4 "../modules/identity_service.md"
    click s5 "../modules/session_service.md"
    click s7 "../modules/config.md"
    click s8 "../modules/config.md"
    click s9 "../modules/session_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `agent_admin_session` | `request: Request`, `response: Response`, `db: Database` | `ADMIN_READ_SCOPE` | `options[...]`, `response.headers[...]` | `{...}` |
| `AuthorityError` | - | - | - | - |
| `IdentityService(…).issue_agent_admin_session` | - | - | - | - |
| `IdentityService` | - | - | - | - |
| `get_client_ip` | `request: Request` | - | - | `direct_ip`, `...`, `nearest`, `str(...)`, `nearest` |
| `ip_network` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `_parse_address` | `value: str` | `IPv6Address` | - | `None`, `address.ipv4_mapped`, `address` |
| `ip_address` | - | - | - | - |
| `value.strip` | - | - | - | - |
| `isinstance` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| agent_admin_session | AuthorityError | 588 | `AuthorityError('agent_scope_required', 'A read-only admin session needs an agent key that holds admin:read.')` |
| agent_admin_session | IdentityService(…).issue_agent_admin_session | 589 | `IdentityService(db).issue_agent_admin_session(authority, ..., request.headers.get(...))` |
| agent_admin_session | IdentityService | 589 | `IdentityService(db)` |
| agent_admin_session | get_client_ip | 590 | `get_client_ip(request)` |
| get_client_ip | ip_network | 68 | `ip_network(network, strict=False)` |
| get_client_ip | get_settings | 68 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| get_client_ip | _parse_address | 73 | `_parse_address(direct_ip)` |
| _parse_address | ip_address | 50 | `ip_address(value.strip(...))` |
| _parse_address | value.strip | 50 | `value.strip(data not statically known)` |
| _parse_address | isinstance | 53 | `isinstance(address, IPv6Address)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `agent_admin_session` | `IdentityService(db).issue_agent_admin_session` | 589 |
| external_call | `get_client_ip` | `ip_network` | 68 |
| external_call | `_parse_address` | `ip_address` | 50 |
| unresolved_call | `_parse_address` | `value.strip` | 50 |
| external_call | `_parse_address` | `isinstance` | 53 |
| step_limit | `agent_admin_session` | `first 12 steps` | 0 |

## Behavior

This flow starts at `agent_admin_session` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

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
    participant p1 as get_client_ip
    participant p2 as _cookie_options
    participant p3 as AuthorityError
    participant p4 as IdentityService
    participant p5 as get_settings
    participant p6 as _parse_address
    participant p7 as _note_untrusted_proxy
    participant p8 as Settings
    participant p9 as ip_network
    participant p10 as IdentityService(…).issue_agent_admin_session
    participant p11 as request.headers.get (backend/app/routers/identity.py:agent_admin_session)
    participant p12 as response.set_cookie
    participant p13 as trusted
    participant p14 as request.headers.get(…).strip
    participant p15 as request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)
    participant p16 as request.headers.getlist
    participant p17 as header.split
    participant p18 as str
    participant p19 as reversed
    participant p20 as ip_address
    participant p21 as _untrusted_proxy_seen.is_set
    participant p22 as value.strip
    participant p23 as isinstance
    participant p24 as _untrusted_proxy_seen.set
    participant p25 as logger.warning
    p0->>p1: get_client_ip
    p0->>p2: _cookie_options
    p0->>p3: AuthorityError
    p0->>p4: IdentityService
    p0->>p5: get_settings
    p1->>p6: _parse_address
    p1->>p7: _note_untrusted_proxy
    p5->>p8: Settings
    p1-->>p9: ip_network(network, strict=False)
    p0-->>p10: IdentityService(…).issue_agent_admin_session(authority, ..., request.headers.get(...))
    p0-->>p11: request.headers.get (backend/app/routers/identity.py:agent_admin_session)('User-Agent')
    p0-->>p12: response.set_cookie(value=raw, **=options)
    p1-->>p13: trusted(peer)
    p1-->>p14: request.headers.get(…).strip
    p1-->>p15: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Forwarded-For', '')
    p1-->>p16: request.headers.getlist('X-Forwarded-For')
    p1-->>p17: header.split(',')
    p1-->>p15: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Real-IP', '')
    p1-->>p18: str(real_ip)
    p1-->>p19: reversed(entries)
    p1-->>p13: trusted(address)
    p1-->>p18: str(address)
    p1-->>p18: str(address)
    p6-->>p20: ip_address(value.strip(...))
    p7-->>p21: _untrusted_proxy_seen.is_set
    p6-->>p22: value.strip
    p7-->>p21: _untrusted_proxy_seen.is_set
    p6-->>p23: isinstance(address, IPv6Address)
    p7-->>p24: _untrusted_proxy_seen.set
    p7-->>p25: logger.warning(UNTRUSTED_PROXY_WARNING)
```

> Call sequence diagram shows 30 of 35 interactions; 5 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 7 (0 omitted); unresolved 15 of 15 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/session_service.py:get_client_ip` | 5 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/services/session_service.py:get_client_ip` | 5 | [backend/app/services/session_service.py](../modules/session_service.md) | internal | 2 |
| `backend/app/services/session_service.py:_cookie_options` | 32 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/routers/identity.py:agent_admin_session` | 1 | [backend/app/config.py](../modules/config.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 14; effect analysis evaluated: 12, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 12 source steps with known totals: observed: 39, emitted: 39, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `agent_admin_session` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `IdentityService(…).issue_agent_admin_session` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IdentityService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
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
| `IdentityService` | `db` | - | `self.db` | - |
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
| agent_admin_session | AuthorityError | 618 | `AuthorityError('agent_scope_required', 'A read-only admin session needs an agent key that holds admin:read.')` |
| agent_admin_session | IdentityService(…).issue_agent_admin_session | 619 | `IdentityService(db).issue_agent_admin_session(authority, ..., request.headers.get(...))` |
| agent_admin_session | IdentityService | 619 | `IdentityService(db)` |
| agent_admin_session | get_client_ip | 620 | `get_client_ip(request)` |
| get_client_ip | ip_network | 106 | `ip_network(network, strict=False)` |
| get_client_ip | get_settings | 106 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| get_client_ip | _parse_address | 111 | `_parse_address(direct_ip)` |
| _parse_address | ip_address | 64 | `ip_address(value.strip(...))` |
| _parse_address | value.strip | 64 | `value.strip(data not statically known)` |
| _parse_address | isinstance | 67 | `isinstance(address, IPv6Address)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `agent_admin_session` | `IdentityService(db).issue_agent_admin_session` | 619 |
| external_call | `get_client_ip` | `ip_network` | 106 |
| external_call | `_parse_address` | `ip_address` | 64 |
| unresolved_call | `_parse_address` | `value.strip` | 64 |
| external_call | `_parse_address` | `isinstance` | 67 |
| step_limit | `agent_admin_session` | `first 12 steps` | 0 |

## Behavior

This flow starts at `agent_admin_session` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

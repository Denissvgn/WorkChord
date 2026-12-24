# exchange_native_connection

**Entry point:** `exchange_native_connection` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [config](../modules/config.md), [native_session_service](../modules/native_session_service.md), [routers_identity](../modules/routers_identity.md), [session_service](../modules/session_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as exchange_native_connection
    participant p1 as NativeSessionService(…).exchange
    participant p2 as NativeSessionService
    participant p3 as get_client_ip
    participant p4 as request.headers.get (backend/app/routers/ident…exchange_native_connection)
    participant p5 as ip_network
    participant p6 as get_settings
    participant p7 as _parse_address
    participant p8 as trusted
    participant p9 as request.headers.get(…).strip
    participant p10 as request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)
    participant p11 as _note_untrusted_proxy
    participant p12 as request.headers.getlist
    participant p13 as header.split
    participant p14 as str
    participant p15 as reversed
    participant p16 as Settings
    participant p17 as ip_address
    participant p18 as _untrusted_proxy_seen.is_set
    participant p19 as value.strip
    participant p20 as isinstance
    participant p21 as _untrusted_proxy_seen.set
    participant p22 as logger.warning
    p0-->>p1: NativeSessionService(…).exchange(data.request_id, data.code_verifier, ..., request.headers.get(...))
    p0->>p2: NativeSessionService
    p0->>p3: get_client_ip
    p0-->>p4: request.headers.get (backend/app/routers/ident…exchange_native_connection)('User-Agent')
    p3-->>p5: ip_network(network, strict=False)
    p3->>p6: get_settings
    p3->>p7: _parse_address
    p3-->>p8: trusted(peer)
    p3-->>p9: request.headers.get(…).strip
    p3-->>p10: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Forwarded-For', '')
    p3->>p11: _note_untrusted_proxy
    p3-->>p12: request.headers.getlist('X-Forwarded-For')
    p3-->>p13: header.split(',')
    p3->>p7: _parse_address
    p3-->>p10: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Real-IP', '')
    p3-->>p14: str(real_ip)
    p3-->>p15: reversed(entries)
    p3->>p7: _parse_address
    p3-->>p8: trusted(address)
    p3-->>p14: str(address)
    p3-->>p14: str(address)
    p6->>p16: Settings
    p7-->>p17: ip_address(value.strip(...))
    p11-->>p18: _untrusted_proxy_seen.is_set
    p7-->>p19: value.strip
    p11-->>p18: _untrusted_proxy_seen.is_set
    p7-->>p20: isinstance(address, IPv6Address)
    p11-->>p21: _untrusted_proxy_seen.set
    p11-->>p22: logger.warning(UNTRUSTED_PROXY_WARNING)
```

> Call sequence diagram shows 29 of 29 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 7 (0 omitted); unresolved 14 of 14 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 8, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 34, emitted: 34, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `exchange_native_connection` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `NativeSessionService(…).exchange` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `NativeSessionService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `get_client_ip` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `ip_network` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_parse_address` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `ip_address` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `trusted` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. exchange_native_connection"]
    s2["2. NativeSessionService(…).exchange"]
    s3["3. NativeSessionService"]
    s4["4. get_client_ip"]
    s5["5. ip_network"]
    s6["6. get_settings"]
    s7["7. Settings"]
    s8["8. _parse_address"]
    s9["9. ip_address"]
    s10["10. value.strip"]
    s11["11. isinstance"]
    s12["12. trusted"]
    s1 -. "NativeSessionService(…).exchange(data.request_id, data.code_verifier, ..., request.headers.get(...))" .-> s2
    s1 -->|"NativeSessionService(db)"| s3
    s1 -->|"get_client_ip(request)"| s4
    s4 -. "ip_network(network, strict=False)" .-> s5
    s4 -->|"get_settings(data not statically known)"| s6
    s6 -->|"Settings(data not statically known)"| s7
    s4 -->|"_parse_address(direct_ip)"| s8
    s8 -. "ip_address(value.strip(...))" .-> s9
    s8 -. "value.strip(data not statically known)" .-> s10
    s8 -. "isinstance(address, IPv6Address)" .-> s11
    s4 -. "trusted(peer)" .-> s12
    click s1 "../modules/routers_identity.md"
    click s3 "../modules/native_session_service.md"
    click s4 "../modules/session_service.md"
    click s6 "../modules/config.md"
    click s7 "../modules/config.md"
    click s8 "../modules/session_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `exchange_native_connection` | `data: NativeConnectionExchange`, `request: Request`, `response: Response`, `db: Database` | - | `response.headers[...]` | `...` |
| `NativeSessionService(…).exchange` | - | - | - | - |
| `NativeSessionService` | `db` | - | `self.db` | - |
| `get_client_ip` | `request: Request` | - | - | `direct_ip`, `...`, `nearest`, `str(...)`, `nearest` |
| `ip_network` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `_parse_address` | `value: str` | `IPv6Address` | - | `None`, `address.ipv4_mapped`, `address` |
| `ip_address` | - | - | - | - |
| `value.strip` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `trusted` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| exchange_native_connection | NativeSessionService(…).exchange | 116 | `NativeSessionService(db).exchange(data.request_id, data.code_verifier, ..., request.headers.get(...))` |
| exchange_native_connection | NativeSessionService | 116 | `NativeSessionService(db)` |
| exchange_native_connection | get_client_ip | 117 | `get_client_ip(request)` |
| get_client_ip | ip_network | 106 | `ip_network(network, strict=False)` |
| get_client_ip | get_settings | 106 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| get_client_ip | _parse_address | 111 | `_parse_address(direct_ip)` |
| _parse_address | ip_address | 64 | `ip_address(value.strip(...))` |
| _parse_address | value.strip | 64 | `value.strip(data not statically known)` |
| _parse_address | isinstance | 67 | `isinstance(address, IPv6Address)` |
| get_client_ip | trusted | 112 | `trusted(peer)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `exchange_native_connection` | `NativeSessionService(db).exchange` | 116 |
| external_call | `get_client_ip` | `ip_network` | 106 |
| external_call | `_parse_address` | `ip_address` | 64 |
| unresolved_call | `_parse_address` | `value.strip` | 64 |
| external_call | `_parse_address` | `isinstance` | 67 |
| unresolved_call | `get_client_ip` | `trusted` | 112 |
| step_limit | `exchange_native_connection` | `first 12 steps` | 0 |

## Behavior

Checks the device verifier against the S256 challenge before revealing connection state. Pending consent produces a pending response. Approved exchange locks principal then session, rechecks enabled human identity (or, for a trusted-local observer, a live local browser approval) and conditionally consumes the request in the same transaction as session issuance at the requested access level. Replay or expiry fails explicitly.

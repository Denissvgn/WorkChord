# create_web_intake_item

**Entry point:** `create_web_intake_item` (`http`)
**Source:** [routers_intake](../modules/routers_intake.md)
**Modules touched:** [config](../modules/config.md), [routers_intake](../modules/routers_intake.md), [session_service](../modules/session_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_web_intake_item
    participant p1 as get_client_ip
    participant p2 as get_settings
    participant p3 as _parse_address
    participant p4 as _note_untrusted_proxy
    participant p5 as Settings
    participant p6 as HTTPException
    participant p7 as WebIntakeRequest.model_validate
    participant p8 as service.create_triage_item
    participant p9 as request.headers.get (backend/app/routers/intake.py:create_web_intake_item)
    participant p10 as str (backend/app/routers/intake.py:create_web_intake_item)
    participant p11 as e.detail
    participant p12 as ip_network
    participant p13 as trusted
    participant p14 as request.headers.get(…).strip
    participant p15 as request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)
    participant p16 as request.headers.getlist
    participant p17 as header.split
    participant p18 as str (backend/app/services/sess…n_service.py:get_client_ip)
    participant p19 as reversed
    p0->>p1: get_client_ip
    p1->>p2: get_settings
    p1->>p3: _parse_address
    p1->>p4: _note_untrusted_proxy
    p2->>p5: Settings
    p0-->>p6: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))
    p0-->>p7: WebIntakeRequest.model_validate(raw_data)
    p0-->>p8: service.create_triage_item(data, authorization_header=authorization, client_ip=client_ip, user_agent=request.headers.get(...))
    p0-->>p9: request.headers.get (backend/app/routers/intake.py:create_web_intake_item)('User-Agent')
    p0-->>p10: str (backend/app/routers/intake.py:create_web_intake_item)(e)
    p0-->>p6: HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(...))
    p0-->>p10: str (backend/app/routers/intake.py:create_web_intake_item)(e)
    p0-->>p6: HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(...))
    p0-->>p10: str (backend/app/routers/intake.py:create_web_intake_item)(e)
    p0-->>p6: HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=str(...), headers={...})
    p0-->>p10: str (backend/app/routers/intake.py:create_web_intake_item)(e)
    p0-->>p10: str (backend/app/routers/intake.py:create_web_intake_item)(e.retry_after_seconds)
    p0-->>p6: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.detail(...))
    p0-->>p11: e.detail
    p0-->>p6: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))
    p0-->>p10: str (backend/app/routers/intake.py:create_web_intake_item)(e)
    p1-->>p12: ip_network(network, strict=False)
    p1-->>p13: trusted(peer)
    p1-->>p14: request.headers.get(…).strip
    p1-->>p15: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Forwarded-For', '')
    p1-->>p16: request.headers.getlist('X-Forwarded-For')
    p1-->>p17: header.split(',')
    p1-->>p15: request.headers.get (backend/app/services/sess…n_service.py:get_client_ip)('X-Real-IP', '')
    p1-->>p18: str (backend/app/services/sess…n_service.py:get_client_ip)(real_ip)
    p1-->>p19: reversed(entries)
```

> Call sequence diagram shows 30 of 42 interactions; 12 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 15 of 19 (4 omitted); unresolved 10 of 16 (6 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/session_service.py:_parse_address` | 7 | - | external | 2 |
| `backend/app/services/session_service.py:_parse_address` | 7 | - | unresolved | 1 |
| `backend/app/services/session_service.py:_note_untrusted_proxy` | 14 | - | unresolved | 4 |
| `backend/app/services/session_service.py:get_client_ip` | 3 | [backend/app/services/session_service.py](../modules/session_service.md) | internal | 2 |
| `backend/app/services/session_service.py:get_client_ip` | 3 | - | unresolved | 1 |
| `backend/app/services/session_service.py:get_client_ip` | 3 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 6, partial: 1, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 7 source steps with known totals: observed: 42, emitted: 39, omitted: 3. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_web_intake_item` | `available` | `partial` | `available` | `16` | `13` | `3` |
| `WebIntakeRequest.model_validate` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_client_ip` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `ip_network` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_parse_address` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `ip_address` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `trusted` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `request.headers.get(…).strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. create_web_intake_item"]
    s2["2. WebIntakeRequest.model_validate"]
    s3["3. get_client_ip"]
    s4["4. ip_network"]
    s5["5. get_settings"]
    s6["6. Settings"]
    s7["7. _parse_address"]
    s8["8. ip_address"]
    s9["9. value.strip"]
    s10["10. isinstance"]
    s11["11. trusted"]
    s12["12. request.headers.get(…).strip"]
    s1 -. "WebIntakeRequest.model_validate(raw_data)" .-> s2
    s1 -->|"get_client_ip(request)"| s3
    s3 -. "ip_network(network, strict=False)" .-> s4
    s3 -->|"get_settings(data not statically known)"| s5
    s5 -->|"Settings(data not statically known)"| s6
    s3 -->|"_parse_address(direct_ip)"| s7
    s7 -. "ip_address(value.strip(...))" .-> s8
    s7 -. "value.strip(data not statically known)" .-> s9
    s7 -. "isinstance(address, IPv6Address)" .-> s10
    s3 -. "trusted(peer)" .-> s11
    s3 -. "request.headers.get(…).strip(data not statically known)" .-> s12
    click s1 "../modules/routers_intake.md"
    click s3 "../modules/session_service.md"
    click s5 "../modules/config.md"
    click s6 "../modules/config.md"
    click s7 "../modules/session_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `create_web_intake_item` | `request: Request`, `raw_data: Annotated[Any, Body(...)]`, `service: Annotated[WebIntakeService, Depends(get_web_intake_service)]`, `authorization: Annotated[Optional[str], Header(alias='Authorization')]` | `ValidationError`, `status`, `WebIntakeConfigurationError`, `status`, `WebIntakeUnauthorizedError`, `status`, `WebIntakeRateLimitError`, `status` | - | `...` |
| `WebIntakeRequest.model_validate` | - | - | - | - |
| `get_client_ip` | `request: Request` | - | - | `direct_ip`, `...`, `nearest`, `str(...)`, `nearest` |
| `ip_network` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `_parse_address` | `value: str` | `IPv6Address` | - | `None`, `address.ipv4_mapped`, `address` |
| `ip_address` | - | - | - | - |
| `value.strip` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `trusted` | - | - | - | - |
| `request.headers.get(…).strip` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| create_web_intake_item | WebIntakeRequest.model_validate | 49 | `WebIntakeRequest.model_validate(raw_data)` |
| create_web_intake_item | get_client_ip | 50 | `get_client_ip(request)` |
| get_client_ip | ip_network | 106 | `ip_network(network, strict=False)` |
| get_client_ip | get_settings | 106 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| get_client_ip | _parse_address | 111 | `_parse_address(direct_ip)` |
| _parse_address | ip_address | 64 | `ip_address(value.strip(...))` |
| _parse_address | value.strip | 64 | `value.strip(data not statically known)` |
| _parse_address | isinstance | 67 | `isinstance(address, IPv6Address)` |
| get_client_ip | trusted | 112 | `trusted(peer)` |
| get_client_ip | request.headers.get(…).strip | 113 | `request.headers.get('X-Forwarded-For', '').strip(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_web_intake_item` | `WebIntakeRequest.model_validate` | 49 |
| external_call | `get_client_ip` | `ip_network` | 106 |
| external_call | `_parse_address` | `ip_address` | 64 |
| unresolved_call | `_parse_address` | `value.strip` | 64 |
| external_call | `_parse_address` | `isinstance` | 67 |
| unresolved_call | `get_client_ip` | `trusted` | 112 |
| unresolved_call | `get_client_ip` | `request.headers.get('X-Forwarded-For', '').strip` | 113 |
| step_limit | `create_web_intake_item` | `first 12 steps` | 0 |

## Behavior

This flow starts at `create_web_intake_item` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

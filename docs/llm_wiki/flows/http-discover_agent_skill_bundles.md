# discover_agent_skill_bundles

**Entry point:** `discover_agent_skill_bundles` (`http`)
**Source:** [agent_skill_bundles](../modules/agent_skill_bundles.md)
**Modules touched:** [agent_skill_bundles](../modules/agent_skill_bundles.md), [config](../modules/config.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as discover_agent_skill_bundles
    participant p1 as get_settings().api_prefix.rstrip
    participant p2 as get_settings
    participant p3 as _resolve_payload
    participant p4 as service.discovery_payload
    participant p5 as _response
    participant p6 as Settings
    participant p7 as action
    participant p8 as HTTPException
    participant p9 as cache_control.replace
    participant p10 as str
    participant p11 as _etag_matches
    participant p12 as request.headers.get
    participant p13 as Response
    participant p14 as if_none_match.split
    participant p15 as candidate.strip
    participant p16 as value.removeprefix
    p0-->>p1: get_settings().api_prefix.rstrip('/')
    p0->>p2: get_settings
    p0->>p3: _resolve_payload
    p0-->>p4: service.discovery_payload(...)
    p0->>p5: _response
    p2->>p6: Settings
    p3-->>p7: action
    p5->>p2: get_settings
    p3-->>p8: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p5-->>p9: cache_control.replace('public,', 'private,', 1)
    p3-->>p10: str(exc)
    p5->>p11: _etag_matches
    p3-->>p8: HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail={...})
    p5-->>p12: request.headers.get('if-none-match')
    p3-->>p10: str(exc)
    p5-->>p13: Response(status_code=status.HTTP_304_NOT_MODIFIED, headers=headers)
    p5-->>p13: Response(content=payload.content, media_type=payload.media_type, headers=headers)
    p11-->>p14: if_none_match.split(',')
    p11-->>p15: candidate.strip
    p11-->>p16: value.removeprefix('W/')
```

> Call sequence diagram shows 20 of 20 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 6 (0 omitted); unresolved 8 of 8 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 7; effect analysis evaluated: 6, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 23, emitted: 23, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `discover_agent_skill_bundles` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `get_settings().api_prefix.rstrip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_resolve_payload` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `action` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.discovery_payload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_response` | `available` | `evaluated` | `available` | `6` | `6` | `0` |

```mermaid
flowchart LR
    s1["1. discover_agent_skill_bundles"]
    s2["2. get_settings().api_prefix.rstrip"]
    s3["3. get_settings"]
    s4["4. Settings"]
    s5["5. _resolve_payload"]
    s6["6. action"]
    s7["7. HTTPException"]
    s8["8. str"]
    s9["9. HTTPException"]
    s10["10. str"]
    s11["11. service.discovery_payload"]
    s12["12. _response"]
    s1 -. "get_settings().api_prefix.rstrip('/')" .-> s2
    s1 -->|"get_settings(data not statically known)"| s3
    s3 -->|"Settings(data not statically known)"| s4
    s1 -->|"_resolve_payload(...)"| s5
    s5 -. "action(data not statically known)" .-> s6
    s5 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})" .-> s7
    s5 -. "str(exc)" .-> s8
    s5 -. "HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail={...})" .-> s9
    s5 -. "str(exc)" .-> s10
    s1 -. "service.discovery_payload(...)" .-> s11
    s1 -->|"_response(payload, request)"| s12
    click s1 "../modules/agent_skill_bundles.md"
    click s3 "../modules/config.md"
    click s4 "../modules/config.md"
    click s5 "../modules/agent_skill_bundles.md"
    click s12 "../modules/agent_skill_bundles.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `discover_agent_skill_bundles` | `request: Request`, `service: Annotated[AgentSkillBundleService, Depends(get_agent_skill_bundle_service)]`, `_access: Annotated[None, Depends(require_agent_skill_bundle_access)]` | - | - | `_response(...)` |
| `get_settings().api_prefix.rstrip` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `_resolve_payload` | `action: Callable[[], SkillBundlePayload]` | `SkillBundleNotFoundError`, `status`, `SkillBundleArtifactError`, `status` | - | `action(...)` |
| `action` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `service.discovery_payload` | - | - | - | - |
| `_response` | `payload: SkillBundlePayload`, `request: Request` | `status` | `headers[...]` | `Response(...)`, `Response(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| discover_agent_skill_bundles | get_settings().api_prefix.rstrip | 133 | `get_settings().api_prefix.rstrip('/')` |
| discover_agent_skill_bundles | get_settings | 133 | `get_settings(data not statically known)` |
| get_settings | Settings | 528 | `Settings(data not statically known)` |
| discover_agent_skill_bundles | _resolve_payload | 134 | `_resolve_payload(...)` |
| _resolve_payload | action | 67 | `action(data not statically known)` |
| _resolve_payload | HTTPException | 69 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |
| _resolve_payload | str | 73 | `str(exc)` |
| _resolve_payload | HTTPException | 82 | `HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail={...})` |
| _resolve_payload | str | 86 | `str(exc)` |
| discover_agent_skill_bundles | service.discovery_payload | 135 | `service.discovery_payload(...)` |
| discover_agent_skill_bundles | _response | 137 | `_response(payload, request)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `discover_agent_skill_bundles` | `get_settings().api_prefix.rstrip` | 133 |
| unresolved_call | `_resolve_payload` | `action` | 67 |
| external_call | `_resolve_payload` | `HTTPException` | 69 |
| external_call | `_resolve_payload` | `HTTPException` | 82 |
| unresolved_call | `discover_agent_skill_bundles` | `service.discovery_payload` | 135 |
| step_limit | `discover_agent_skill_bundles` | `first 12 steps` | 0 |

## Behavior

This flow starts at `discover_agent_skill_bundles` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

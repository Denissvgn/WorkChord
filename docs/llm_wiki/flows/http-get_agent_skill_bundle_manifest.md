# get_agent_skill_bundle_manifest

**Entry point:** `get_agent_skill_bundle_manifest` (`http`)
**Source:** [agent_skill_bundles](../modules/agent_skill_bundles.md)
**Modules touched:** [agent_skill_bundles](../modules/agent_skill_bundles.md), [config](../modules/config.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_skill_bundle_manifest
    participant p1 as _resolve_payload
    participant p2 as service.manifest_payload
    participant p3 as _response
    participant p4 as action
    participant p5 as get_settings
    participant p6 as HTTPException
    participant p7 as cache_control.replace
    participant p8 as str
    participant p9 as _etag_matches
    participant p10 as request.headers.get
    participant p11 as Response
    participant p12 as Settings
    participant p13 as if_none_match.split
    participant p14 as candidate.strip
    participant p15 as value.removeprefix
    p0->>p1: _resolve_payload
    p0-->>p2: service.manifest_payload(skill_name, version)
    p0->>p3: _response
    p1-->>p4: action
    p3->>p5: get_settings
    p1-->>p6: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p3-->>p7: cache_control.replace('public,', 'private,', 1)
    p1-->>p8: str(exc)
    p3->>p9: _etag_matches
    p1-->>p6: HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail={...})
    p3-->>p10: request.headers.get('if-none-match')
    p1-->>p8: str(exc)
    p3-->>p11: Response(status_code=status.HTTP_304_NOT_MODIFIED, headers=headers)
    p3-->>p11: Response(content=payload.content, media_type=payload.media_type, headers=headers)
    p5->>p12: Settings
    p9-->>p13: if_none_match.split(',')
    p9-->>p14: candidate.strip
    p9-->>p15: value.removeprefix('W/')
```

> Call sequence diagram shows 18 of 18 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 6 (0 omitted); unresolved 7 of 7 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 5, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 24, emitted: 24, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_skill_bundle_manifest` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `_resolve_payload` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `action` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.manifest_payload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_response` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `cache_control.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_skill_bundle_manifest"]
    s2["2. _resolve_payload"]
    s3["3. action"]
    s4["4. HTTPException"]
    s5["5. str"]
    s6["6. HTTPException"]
    s7["7. str"]
    s8["8. service.manifest_payload"]
    s9["9. _response"]
    s10["10. get_settings"]
    s11["11. Settings"]
    s12["12. cache_control.replace"]
    s1 -->|"_resolve_payload(...)"| s2
    s2 -. "action(data not statically known)" .-> s3
    s2 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})" .-> s4
    s2 -. "str(exc)" .-> s5
    s2 -. "HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail={...})" .-> s6
    s2 -. "str(exc)" .-> s7
    s1 -. "service.manifest_payload(skill_name, version)" .-> s8
    s1 -->|"_response(payload, request)"| s9
    s9 -->|"get_settings(data not statically known)"| s10
    s10 -->|"Settings(data not statically known)"| s11
    s9 -. "cache_control.replace('public,', 'private,', 1)" .-> s12
    click s1 "../modules/agent_skill_bundles.md"
    click s2 "../modules/agent_skill_bundles.md"
    click s9 "../modules/agent_skill_bundles.md"
    click s10 "../modules/config.md"
    click s11 "../modules/config.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_skill_bundle_manifest` | `skill_name: str`, `version: str`, `request: Request`, `service: Annotated[AgentSkillBundleService, Depends(get_agent_skill_bundle_service)]`, `_access: Annotated[None, Depends(require_agent_skill_bundle_access)]` | - | - | `_response(...)` |
| `_resolve_payload` | `action: Callable[[], SkillBundlePayload]` | `SkillBundleNotFoundError`, `status`, `SkillBundleArtifactError`, `status` | - | `action(...)` |
| `action` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `service.manifest_payload` | - | - | - | - |
| `_response` | `payload: SkillBundlePayload`, `request: Request` | `status` | `headers[...]` | `Response(...)`, `Response(...)` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `cache_control.replace` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_skill_bundle_manifest | _resolve_payload | 162 | `_resolve_payload(...)` |
| _resolve_payload | action | 67 | `action(data not statically known)` |
| _resolve_payload | HTTPException | 69 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |
| _resolve_payload | str | 73 | `str(exc)` |
| _resolve_payload | HTTPException | 82 | `HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail={...})` |
| _resolve_payload | str | 86 | `str(exc)` |
| get_agent_skill_bundle_manifest | service.manifest_payload | 162 | `service.manifest_payload(skill_name, version)` |
| get_agent_skill_bundle_manifest | _response | 163 | `_response(payload, request)` |
| _response | get_settings | 108 | `get_settings(data not statically known)` |
| get_settings | Settings | 562 | `Settings(data not statically known)` |
| _response | cache_control.replace | 109 | `cache_control.replace('public,', 'private,', 1)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_resolve_payload` | `action` | 67 |
| external_call | `_resolve_payload` | `HTTPException` | 69 |
| external_call | `_resolve_payload` | `HTTPException` | 82 |
| unresolved_call | `get_agent_skill_bundle_manifest` | `service.manifest_payload` | 162 |
| unresolved_call | `_response` | `cache_control.replace` | 109 |
| step_limit | `get_agent_skill_bundle_manifest` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_agent_skill_bundle_manifest` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# download_agent_skill_bundle

**Entry point:** `download_agent_skill_bundle` (`http`)
**Source:** [agent_skill_bundles](../modules/agent_skill_bundles.md)
**Modules touched:** [agent_skill_bundles](../modules/agent_skill_bundles.md), [config](../modules/config.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as download_agent_skill_bundle
    participant p1 as _resolve_payload
    participant p2 as service.archive_payload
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
    p0-->>p2: service.archive_payload(skill_name, version, archive_format)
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

Collector observations for 5 source steps with known totals: observed: 25, emitted: 25, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `download_agent_skill_bundle` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `_resolve_payload` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `action` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.archive_payload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_response` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `cache_control.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. download_agent_skill_bundle"]
    s2["2. _resolve_payload"]
    s3["3. action"]
    s4["4. HTTPException"]
    s5["5. str"]
    s6["6. HTTPException"]
    s7["7. str"]
    s8["8. service.archive_payload"]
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
    s1 -. "service.archive_payload(skill_name, version, archive_format)" .-> s8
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
| `download_agent_skill_bundle` | `skill_name: str`, `version: str`, `request: Request`, `service: Annotated[AgentSkillBundleService, Depends(get_agent_skill_bundle_service)]`, `_access: Annotated[None, Depends(require_agent_skill_bundle_access)]`, `archive_format: Annotated[Literal['zip', 'tar.gz'], Query(alias='format')]` | - | - | `_response(...)` |
| `_resolve_payload` | `action: Callable[[], SkillBundlePayload]` | `SkillBundleNotFoundError`, `status`, `SkillBundleArtifactError`, `status` | - | `action(...)` |
| `action` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `service.archive_payload` | - | - | - | - |
| `_response` | `payload: SkillBundlePayload`, `request: Request` | `status` | `headers[...]` | `Response(...)`, `Response(...)` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `cache_control.replace` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| download_agent_skill_bundle | _resolve_payload | 191 | `_resolve_payload(...)` |
| _resolve_payload | action | 73 | `action(data not statically known)` |
| _resolve_payload | HTTPException | 75 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |
| _resolve_payload | str | 79 | `str(exc)` |
| _resolve_payload | HTTPException | 88 | `HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail={...})` |
| _resolve_payload | str | 92 | `str(exc)` |
| download_agent_skill_bundle | service.archive_payload | 192 | `service.archive_payload(skill_name, version, archive_format)` |
| download_agent_skill_bundle | _response | 194 | `_response(payload, request)` |
| _response | get_settings | 114 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| _response | cache_control.replace | 115 | `cache_control.replace('public,', 'private,', 1)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_resolve_payload` | `action` | 73 |
| external_call | `_resolve_payload` | `HTTPException` | 75 |
| external_call | `_resolve_payload` | `HTTPException` | 88 |
| unresolved_call | `download_agent_skill_bundle` | `service.archive_payload` | 192 |
| unresolved_call | `_response` | `cache_control.replace` | 115 |
| step_limit | `download_agent_skill_bundle` | `first 12 steps` | 0 |

## Behavior

When a requested bundle version or archive format is unavailable, the route returns HTTP 404 with code `skill_bundle_pin_unavailable` and recovery guidance to restore the matching immutable release and verify its archive digest. Artifact integrity or availability failures return HTTP 503 with code `skill_bundle_artifact_unavailable` and guidance to restore and verify the complete immutable release; neither response recommends substituting or rebuilding a version.

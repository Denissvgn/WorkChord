# create_project_release

**Entry point:** `create_project_release` (`http`)
**Source:** [projects](../modules/projects.md)
**Modules touched:** [config](../modules/config.md), [language_service](../modules/language_service.md), [projects](../modules/projects.md), [system_settings_service](../modules/system_settings_service.md), and 1 more

**Complete modules touched:**

- [config](../modules/config.md)
- [language_service](../modules/language_service.md)
- [projects](../modules/projects.md)
- [system_settings_service](../modules/system_settings_service.md)
- [url_policy](../modules/url_policy.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_project_release
    participant p1 as _localized_detail
    participant p2 as _not_found_detail
    participant p3 as _release_refusal
    participant p4 as resolve_runtime_ui_language
    participant p5 as backend_error_message
    participant p6 as RuntimeSettingsService.get_app_settings
    participant p7 as entity_not_found_message
    participant p8 as get_settings
    participant p9 as scoped_entity_not_found_message
    participant p10 as entity_deleted_message
    participant p11 as RuntimeSettingsService.resolve
    participant p12 as localized
    participant p13 as RuntimeSettingsService._definition
    participant p14 as RuntimeSettingsService._decrypt_secret
    participant p15 as RuntimeSettingsService._coerce
    participant p16 as normalize_language
    participant p17 as RuntimeSettingsService
    participant p18 as Settings
    participant p19 as RuntimeSettingsService._row
    participant p20 as RuntimeSettingsService._env_value
    participant p21 as RuntimeSettingsError
    participant p22 as RuntimeSettingsService._fernet
    participant p23 as RuntimeSettingsEncryptionError
    participant p24 as normalize_provider_api_url
    participant p25 as HTTPException (backend/app/routers/proje…py:create_project_release)
    participant p26 as service.create_for_project
    participant p27 as str (backend/app/routers/proje…py:create_project_release)
    participant p28 as HTTPException (backend/app/routers/projects.py:_release_refusal)
    participant p29 as exc.detail
    p0->>p1: _localized_detail
    p0->>p2: _not_found_detail
    p0->>p3: _release_refusal
    p1->>p4: resolve_runtime_ui_language
    p1->>p5: backend_error_message
    p4->>p6: RuntimeSettingsService.get_app_settings
    p5->>p7: entity_not_found_message
    p4->>p8: get_settings
    p5->>p9: scoped_entity_not_found_message
    p5->>p10: entity_deleted_message
    p6->>p11: RuntimeSettingsService.resolve
    p7->>p12: localized
    p11->>p13: RuntimeSettingsService._definition
    p11->>p14: RuntimeSettingsService._decrypt_secret
    p11->>p15: RuntimeSettingsService._coerce
    p4->>p16: normalize_language
    p4->>p17: RuntimeSettingsService
    p8->>p18: Settings
    p11->>p19: RuntimeSettingsService._row
    p11->>p20: RuntimeSettingsService._env_value
    p13->>p21: RuntimeSettingsError
    p14->>p22: RuntimeSettingsService._fernet
    p14->>p23: RuntimeSettingsEncryptionError
    p15->>p24: normalize_provider_api_url
    p0-->>p25: HTTPException (backend/app/routers/proje…py:create_project_release)(status_code=status.HTTP_400_BAD_REQUEST, detail=...)
    p0-->>p26: service.create_for_project(project_id, data)
    p0-->>p27: str (backend/app/routers/proje…py:create_project_release)(e)
    p0-->>p25: HTTPException (backend/app/routers/proje…py:create_project_release)(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p3-->>p28: HTTPException (backend/app/routers/projects.py:_release_refusal)(status_code=exc.status, detail=exc.detail(...))
    p3-->>p29: exc.detail
```

> Call sequence diagram shows 30 of 168 interactions; 138 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 48 (44 omitted); unresolved 2 of 71 (69 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/language_service.py:normalize_language` | 9 | - | unresolved | 2 |
| `backend/app/services/language_service.py:normalize_language` | 9 | - | external | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._definition` | 15 | - | unresolved | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._row` | 18 | - | unresolved | 3 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._row` | 18 | - | external | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._decrypt_secret` | 23 | - | unresolved | 3 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._coerce` | 29 | - | external | 8 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._coerce` | 29 | [backend/app/services/system_settings_service.py](../modules/system_settings_service.md) | internal | 14 |
> Omission summary shows 8 of 27 groups; 19 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 50; effect analysis evaluated: 31, partial: 1, unavailable: 18. Counts include steps omitted from the displayed trace.

Collector observations for 32 source steps with known totals: observed: 163, emitted: 137, omitted: 26. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_project_release` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `service.create_for_project` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_release_refusal` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `HTTPException (backend/app/routers/projects.py:_release_refusal)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/proje…py:create_project_release)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_localized_detail` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `resolve_runtime_ui_language` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `normalize_language` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `str(…).strip().lower` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str(…).strip (backend/app/services/lang…ice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/services/lang…ice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. create_project_release"]
    s2["2. service.create_for_project"]
    s3["3. _release_refusal"]
    s4["4. HTTPException (backend/app/routers/projects.py:_release_refusal)"]
    s5["5. exc.detail"]
    s6["6. HTTPException (backend/app/routers/proje…py:create_project_release)"]
    s7["7. _localized_detail"]
    s8["8. resolve_runtime_ui_language"]
    s9["9. normalize_language"]
    s10["10. str(…).strip().lower"]
    s11["11. str(…).strip (backend/app/services/lang…ice.py:normalize_language)"]
    s12["12. str (backend/app/services/lang…ice.py:normalize_language)"]
    s1 -. "service.create_for_project(project_id, data)" .-> s2
    s1 -->|"_release_refusal(exc)"| s3
    s3 -. "HTTPException (backend/app/routers/projects.py:_release_refusal)(status_code=exc.status, detail=exc.detail(...))" .-> s4
    s3 -. "exc.detail(data not statically known)" .-> s5
    s1 -. "HTTPException (backend/app/routers/proje…py:create_project_release)(status_code=status.HTTP_400_BAD_REQUEST, detail=...)" .-> s6
    s1 -->|"_localized_detail(service, str(...))"| s7
    s7 -->|"resolve_runtime_ui_language(service.db)"| s8
    s8 -->|"normalize_language(default)"| s9
    s9 -. "str(…).strip().lower(data not statically known)" .-> s10
    s9 -. "str(…).strip (backend/app/services/lang…ice.py:normalize_language)(data not statically known)" .-> s11
    s9 -. "str (backend/app/services/lang…ice.py:normalize_language)(...)" .-> s12
    click s1 "../modules/projects.md"
    click s3 "../modules/projects.md"
    click s7 "../modules/projects.md"
    click s8 "../modules/language_service.md"
    click s9 "../modules/language_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `create_project_release` | `project_id: int`, `data: ReleaseCreateRequest`, `service: Annotated[ReleaseService, Depends(get_release_service)]` | `ReleaseRefusal`, `status`, `status` | - | `release` |
| `service.create_for_project` | - | - | - | - |
| `_release_refusal` | `exc: ReleaseRefusal` | - | - | `HTTPException(...)` |
| `HTTPException (backend/app/routers/projects.py:_release_refusal)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException (backend/app/routers/proje…py:create_project_release)` | - | - | - | - |
| `_localized_detail` | `service: Any`, `message: str` | - | - | `backend_error_message(...)` |
| `resolve_runtime_ui_language` | `db: Any`, `default: LanguageCode \| None` | - | - | `normalize_language(...)`, `normalize_language(...)`, `fallback` |
| `normalize_language` | `value: Any`, `default: LanguageCode` | - | - | `normalized`, `default` |
| `str(…).strip().lower` | - | - | - | - |
| `str(…).strip (backend/app/services/lang…ice.py:normalize_language)` | - | - | - | - |
| `str (backend/app/services/lang…ice.py:normalize_language)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| create_project_release | service.create_for_project | 442 | `service.create_for_project(project_id, data)` |
| create_project_release | _release_refusal | 444 | `_release_refusal(exc)` |
| _release_refusal | HTTPException (backend/app/routers/projects.py:_release_refusal) | 500 | `HTTPException(status_code=exc.status, detail=exc.detail(...))` |
| _release_refusal | exc.detail | 500 | `exc.detail(data not statically known)` |
| create_project_release | HTTPException (backend/app/routers/proje…py:create_project_release) | 446 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=...)` |
| create_project_release | _localized_detail | 448 | `_localized_detail(service, str(...))` |
| _localized_detail | resolve_runtime_ui_language | 71 | `resolve_runtime_ui_language(service.db)` |
| resolve_runtime_ui_language | normalize_language | 406 | `normalize_language(default)` |
| normalize_language | str(…).strip().lower | 35 | `str(value or '').strip().lower(data not statically known)` |
| normalize_language | str(…).strip (backend/app/services/lang…ice.py:normalize_language) | 35 | `str(value or '').strip(data not statically known)` |
| normalize_language | str (backend/app/services/lang…ice.py:normalize_language) | 35 | `str(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_project_release` | `service.create_for_project` | 442 |
| external_call | `_release_refusal` | `HTTPException` | 500 |
| unresolved_call | `_release_refusal` | `exc.detail` | 500 |
| external_call | `create_project_release` | `HTTPException` | 446 |
| unresolved_call | `normalize_language` | `str(value or '').strip().lower` | 35 |
| unresolved_call | `normalize_language` | `str(value or '').strip` | 35 |
| step_limit | `create_project_release` | `first 12 steps` | 0 |
| truncated_flow | `create_project_release` | `depth limit` | 0 |

## Behavior

This flow starts at `create_project_release` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

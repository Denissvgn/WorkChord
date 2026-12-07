# archive_release

**Entry point:** `archive_release` (`http`)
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
    participant p0 as archive_release
    participant p1 as _not_found_detail
    participant p2 as _release_refusal
    participant p3 as resolve_runtime_ui_language
    participant p4 as entity_not_found_message
    participant p5 as RuntimeSettingsService.get_app_settings
    participant p6 as localized
    participant p7 as get_settings
    participant p8 as RuntimeSettingsService.resolve
    participant p9 as RuntimeSettingsService._definition
    participant p10 as RuntimeSettingsService._decrypt_secret
    participant p11 as RuntimeSettingsService._coerce
    participant p12 as normalize_language
    participant p13 as RuntimeSettingsService
    participant p14 as Settings
    participant p15 as RuntimeSettingsService._row
    participant p16 as RuntimeSettingsService._env_value
    participant p17 as RuntimeSettingsError
    participant p18 as RuntimeSettingsService._fernet
    participant p19 as RuntimeSettingsEncryptionError
    participant p20 as normalize_provider_api_url
    participant p21 as HTTPException (backend/app/routers/projects.py:archive_release)
    participant p22 as service.archive
    participant p23 as HTTPException (backend/app/routers/projects.py:_release_refusal)
    participant p24 as exc.detail
    participant p25 as _RESOURCE_LABELS.get
    participant p26 as getattr (backend/app/services/lang…esolve_runtime_ui_language)
    participant p27 as logger.warning
    participant p28 as str(…).strip().lower
    p0->>p1: _not_found_detail
    p0->>p2: _release_refusal
    p1->>p3: resolve_runtime_ui_language
    p1->>p4: entity_not_found_message
    p3->>p5: RuntimeSettingsService.get_app_settings
    p4->>p6: localized
    p3->>p7: get_settings
    p5->>p8: RuntimeSettingsService.resolve
    p8->>p9: RuntimeSettingsService._definition
    p8->>p10: RuntimeSettingsService._decrypt_secret
    p8->>p11: RuntimeSettingsService._coerce
    p3->>p12: normalize_language
    p3->>p13: RuntimeSettingsService
    p7->>p14: Settings
    p8->>p15: RuntimeSettingsService._row
    p8->>p16: RuntimeSettingsService._env_value
    p9->>p17: RuntimeSettingsError
    p10->>p18: RuntimeSettingsService._fernet
    p10->>p19: RuntimeSettingsEncryptionError
    p11->>p20: normalize_provider_api_url
    p0-->>p21: HTTPException (backend/app/routers/projects.py:archive_release)(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p22: service.archive(release_id, data)
    p2-->>p23: HTTPException (backend/app/routers/projects.py:_release_refusal)(status_code=exc.status, detail=exc.detail(...))
    p2-->>p24: exc.detail
    p4-->>p25: _RESOURCE_LABELS.get(entity, (...))
    p3-->>p26: getattr (backend/app/services/lang…esolve_runtime_ui_language)(settings, 'app_ui_language', None)
    p3-->>p27: logger.warning('Unable to resolve DB-backed runtime UI language using fallback', exc_info=True)
    p3-->>p26: getattr (backend/app/services/lang…esolve_runtime_ui_language)(get_settings(...), 'app_ui_language', None)
    p3-->>p27: logger.warning('Unable to resolve environment-backed UI language using fallback', exc_info=True)
    p12-->>p28: str(…).strip().lower
```

> Call sequence diagram shows 30 of 71 interactions; 41 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 16 (12 omitted); unresolved 6 of 15 (9 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/language_service.py:normalize_language` | 9 | - | unresolved | 1 |
| `backend/app/services/language_service.py:normalize_language` | 9 | - | external | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._definition` | 15 | - | unresolved | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._row` | 18 | - | unresolved | 3 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._row` | 18 | - | external | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._decrypt_secret` | 23 | - | unresolved | 3 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._coerce` | 29 | - | external | 8 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._coerce` | 29 | [backend/app/services/system_settings_service.py](../modules/system_settings_service.md) | internal | 14 |
> Omission summary shows 8 of 16 groups; 8 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 41; effect analysis evaluated: 23, partial: 0, unavailable: 18. Counts include steps omitted from the displayed trace.

Collector observations for 23 source steps with known totals: observed: 88, emitted: 88, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `archive_release` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.archive` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_release_refusal` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `HTTPException (backend/app/routers/projects.py:_release_refusal)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/projects.py:archive_release)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_not_found_detail` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `resolve_runtime_ui_language` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `normalize_language` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `str(…).strip().lower` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str(…).strip (backend/app/services/lang…vice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/services/lang…vice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. archive_release"]
    s2["2. service.archive"]
    s3["3. _release_refusal"]
    s4["4. HTTPException (backend/app/routers/projects.py:_release_refusal)"]
    s5["5. exc.detail"]
    s6["6. HTTPException (backend/app/routers/projects.py:archive_release)"]
    s7["7. _not_found_detail"]
    s8["8. resolve_runtime_ui_language"]
    s9["9. normalize_language"]
    s10["10. str(…).strip().lower"]
    s11["11. str(…).strip (backend/app/services/lang…vice.py:normalize_language)"]
    s12["12. str (backend/app/services/lang…vice.py:normalize_language)"]
    s1 -. "service.archive(release_id, data)" .-> s2
    s1 -->|"_release_refusal(exc)"| s3
    s3 -. "HTTPException (backend/app/routers/projects.py:_release_refusal)(status_code=exc.status, detail=exc.detail(...))" .-> s4
    s3 -. "exc.detail(data not statically known)" .-> s5
    s1 -. "HTTPException (backend/app/routers/projects.py:archive_release)(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s6
    s1 -->|"_not_found_detail(service, 'release', release_id)"| s7
    s7 -->|"resolve_runtime_ui_language(service.db)"| s8
    s8 -->|"normalize_language(default)"| s9
    s9 -. "str(…).strip().lower(data not statically known)" .-> s10
    s9 -. "str(…).strip (backend/app/services/lang…vice.py:normalize_language)(data not statically known)" .-> s11
    s9 -. "str (backend/app/services/lang…vice.py:normalize_language)(...)" .-> s12
    click s1 "../modules/projects.md"
    click s3 "../modules/projects.md"
    click s7 "../modules/projects.md"
    click s8 "../modules/language_service.md"
    click s9 "../modules/language_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `archive_release` | `release_id: int`, `data: ReleaseArchiveRequest`, `service: Annotated[ReleaseService, Depends(get_release_service)]` | `ReleaseRefusal`, `status` | - | `release` |
| `service.archive` | - | - | - | - |
| `_release_refusal` | `exc: ReleaseRefusal` | - | - | `HTTPException(...)` |
| `HTTPException (backend/app/routers/projects.py:_release_refusal)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException (backend/app/routers/projects.py:archive_release)` | - | - | - | - |
| `_not_found_detail` | `service: Any`, `entity: str`, `entity_id: int` | - | - | `entity_not_found_message(...)` |
| `resolve_runtime_ui_language` | `db: Any`, `default: LanguageCode \| None` | - | - | `normalize_language(...)`, `normalize_language(...)`, `fallback` |
| `normalize_language` | `value: Any`, `default: LanguageCode` | - | - | `normalized`, `default` |
| `str(…).strip().lower` | - | - | - | - |
| `str(…).strip (backend/app/services/lang…vice.py:normalize_language)` | - | - | - | - |
| `str (backend/app/services/lang…vice.py:normalize_language)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| archive_release | service.archive | 635 | `service.archive(release_id, data)` |
| archive_release | _release_refusal | 637 | `_release_refusal(exc)` |
| _release_refusal | HTTPException (backend/app/routers/projects.py:_release_refusal) | 567 | `HTTPException(status_code=exc.status, detail=exc.detail(...))` |
| _release_refusal | exc.detail | 567 | `exc.detail(data not statically known)` |
| archive_release | HTTPException (backend/app/routers/projects.py:archive_release) | 639 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |
| archive_release | _not_found_detail | 641 | `_not_found_detail(service, 'release', release_id)` |
| _not_found_detail | resolve_runtime_ui_language | 82 | `resolve_runtime_ui_language(service.db)` |
| resolve_runtime_ui_language | normalize_language | 407 | `normalize_language(default)` |
| normalize_language | str(…).strip().lower | 35 | `str(value or '').strip().lower(data not statically known)` |
| normalize_language | str(…).strip (backend/app/services/lang…vice.py:normalize_language) | 35 | `str(value or '').strip(data not statically known)` |
| normalize_language | str (backend/app/services/lang…vice.py:normalize_language) | 35 | `str(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `archive_release` | `service.archive` | 635 |
| external_call | `_release_refusal` | `HTTPException` | 567 |
| unresolved_call | `_release_refusal` | `exc.detail` | 567 |
| external_call | `archive_release` | `HTTPException` | 639 |
| unresolved_call | `normalize_language` | `str(value or '').strip().lower` | 35 |
| unresolved_call | `normalize_language` | `str(value or '').strip` | 35 |
| step_limit | `archive_release` | `first 12 steps` | 0 |
| truncated_flow | `archive_release` | `depth limit` | 0 |

## Behavior

This flow starts at `archive_release` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

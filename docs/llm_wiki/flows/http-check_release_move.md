# check_release_move

**Entry point:** `check_release_move` (`http`)
**Source:** [projects](../modules/projects.md)
**Modules touched:** [config](../modules/config.md), [language_service](../modules/language_service.md), [projects](../modules/projects.md), [schemas_release](../modules/schemas_release.md), and 2 more

**Complete modules touched:**

- [config](../modules/config.md)
- [language_service](../modules/language_service.md)
- [projects](../modules/projects.md)
- [schemas_release](../modules/schemas_release.md)
- [system_settings_service](../modules/system_settings_service.md)
- [url_policy](../modules/url_policy.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as check_release_move
    participant p1 as _not_found_detail
    participant p2 as ReleaseMoveRequest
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
    participant p21 as HTTPException
    participant p22 as service.check_move
    participant p23 as _RESOURCE_LABELS.get
    participant p24 as getattr (backend/app/services/lang…esolve_runtime_ui_language)
    participant p25 as logger.warning
    participant p26 as str(…).strip().lower
    participant p27 as str(…).strip (backend/app/services/lang…vice.py:normalize_language)
    participant p28 as str (backend/app/services/lang…vice.py:normalize_language)
    p0->>p1: _not_found_detail
    p0->>p2: ReleaseMoveRequest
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
    p0-->>p21: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p22: service.check_move(release_id, ReleaseMoveRequest(...))
    p4-->>p23: _RESOURCE_LABELS.get(entity, (...))
    p3-->>p24: getattr (backend/app/services/lang…esolve_runtime_ui_language)(settings, 'app_ui_language', None)
    p3-->>p25: logger.warning('Unable to resolve DB-backed runtime UI language using fallback', exc_info=True)
    p3-->>p24: getattr (backend/app/services/lang…esolve_runtime_ui_language)(get_settings(...), 'app_ui_language', None)
    p3-->>p25: logger.warning('Unable to resolve environment-backed UI language using fallback', exc_info=True)
    p12-->>p26: str(…).strip().lower
    p12-->>p27: str(…).strip (backend/app/services/lang…vice.py:normalize_language)
    p12-->>p28: str (backend/app/services/lang…vice.py:normalize_language)(...)
```

> Call sequence diagram shows 30 of 69 interactions; 39 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 15 (11 omitted); unresolved 6 of 14 (8 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._definition` | 13 | - | unresolved | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._row` | 16 | - | unresolved | 3 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._row` | 16 | - | external | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._decrypt_secret` | 21 | - | unresolved | 3 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._coerce` | 27 | - | external | 8 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._coerce` | 27 | [backend/app/services/system_settings_service.py](../modules/system_settings_service.md) | internal | 14 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._coerce` | 27 | - | unresolved | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._coerce` | 27 | [backend/app/utils/url_policy.py](../modules/url_policy.md) | internal | 1 |
> Omission summary shows 8 of 14 groups; 6 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 41; effect analysis evaluated: 22, partial: 0, unavailable: 19. Counts include steps omitted from the displayed trace.

Collector observations for 22 source steps with known totals: observed: 87, emitted: 87, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `check_release_move` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `service.check_move` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ReleaseMoveRequest` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_not_found_detail` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `resolve_runtime_ui_language` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `normalize_language` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `str(…).strip().lower` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str(…).strip (backend/app/services/lang…vice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/services/lang…vice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `RuntimeSettingsService.get_app_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `RuntimeSettingsService.resolve` | `available` | `evaluated` | `available` | `4` | `4` | `0` |

```mermaid
flowchart LR
    s1["1. check_release_move"]
    s2["2. service.check_move"]
    s3["3. ReleaseMoveRequest"]
    s4["4. HTTPException"]
    s5["5. _not_found_detail"]
    s6["6. resolve_runtime_ui_language"]
    s7["7. normalize_language"]
    s8["8. str(…).strip().lower"]
    s9["9. str(…).strip (backend/app/services/lang…vice.py:normalize_language)"]
    s10["10. str (backend/app/services/lang…vice.py:normalize_language)"]
    s11["11. RuntimeSettingsService.get_app_settings"]
    s12["12. RuntimeSettingsService.resolve"]
    s1 -. "service.check_move(release_id, ReleaseMoveRequest(...))" .-> s2
    s1 -->|"ReleaseMoveRequest(target_project_id=target_project_id, expected_project_id=expected_project_id, unlink_task_ids=unlink_task_ids)"| s3
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s4
    s1 -->|"_not_found_detail(service, 'release', release_id)"| s5
    s5 -->|"resolve_runtime_ui_language(service.db)"| s6
    s6 -->|"normalize_language(default)"| s7
    s7 -. "str(…).strip().lower(data not statically known)" .-> s8
    s7 -. "str(…).strip (backend/app/services/lang…vice.py:normalize_language)(data not statically known)" .-> s9
    s7 -. "str (backend/app/services/lang…vice.py:normalize_language)(...)" .-> s10
    s6 -->|"RuntimeSettingsService.get_app_settings(data not statically known)"| s11
    s11 -->|"RuntimeSettingsService.resolve('app.ui_language')"| s12
    click s1 "../modules/projects.md"
    click s3 "../modules/schemas_release.md"
    click s5 "../modules/projects.md"
    click s6 "../modules/language_service.md"
    click s7 "../modules/language_service.md"
    click s11 "../modules/system_settings_service.md"
    click s12 "../modules/system_settings_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `check_release_move` | `release_id: int`, `service: Annotated[ReleaseService, Depends(get_release_service)]`, `target_project_id: Annotated[int, Query(ge=1)]`, `expected_project_id: Annotated[Optional[int], Query(ge=1)]`, `unlink_task_ids: Annotated[list[int], Query(max_length=500)]` | `status` | - | `check` |
| `service.check_move` | - | - | - | - |
| `ReleaseMoveRequest` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `_not_found_detail` | `service: Any`, `entity: str`, `entity_id: int` | - | - | `entity_not_found_message(...)` |
| `resolve_runtime_ui_language` | `db: Any`, `default: LanguageCode \| None` | - | - | `normalize_language(...)`, `normalize_language(...)`, `fallback` |
| `normalize_language` | `value: Any`, `default: LanguageCode` | - | - | `normalized`, `default` |
| `str(…).strip().lower` | - | - | - | - |
| `str(…).strip (backend/app/services/lang…vice.py:normalize_language)` | - | - | - | - |
| `str (backend/app/services/lang…vice.py:normalize_language)` | - | - | - | - |
| `RuntimeSettingsService.get_app_settings` | - | - | - | `SimpleNamespace(...)` |
| `RuntimeSettingsService.resolve` | `key: str` | - | - | `(...)`, `(...)`, `(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| check_release_move | service.check_move | 528 | `service.check_move(release_id, ReleaseMoveRequest(...))` |
| check_release_move | ReleaseMoveRequest | 528 | `ReleaseMoveRequest(target_project_id=target_project_id, expected_project_id=expected_project_id, unlink_task_ids=unlink_task_ids)` |
| check_release_move | HTTPException | 534 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |
| check_release_move | _not_found_detail | 536 | `_not_found_detail(service, 'release', release_id)` |
| _not_found_detail | resolve_runtime_ui_language | 76 | `resolve_runtime_ui_language(service.db)` |
| resolve_runtime_ui_language | normalize_language | 406 | `normalize_language(default)` |
| normalize_language | str(…).strip().lower | 35 | `str(value or '').strip().lower(data not statically known)` |
| normalize_language | str(…).strip (backend/app/services/lang…vice.py:normalize_language) | 35 | `str(value or '').strip(data not statically known)` |
| normalize_language | str (backend/app/services/lang…vice.py:normalize_language) | 35 | `str(...)` |
| resolve_runtime_ui_language | RuntimeSettingsService.get_app_settings | 411 | `RuntimeSettingsService(db).get_app_settings(data not statically known)` |
| RuntimeSettingsService.get_app_settings | RuntimeSettingsService.resolve | 337 | `self.resolve('app.ui_language')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `check_release_move` | `service.check_move` | 528 |
| external_call | `check_release_move` | `HTTPException` | 534 |
| unresolved_call | `normalize_language` | `str(value or '').strip().lower` | 35 |
| unresolved_call | `normalize_language` | `str(value or '').strip` | 35 |
| step_limit | `check_release_move` | `first 12 steps` | 0 |
| truncated_flow | `check_release_move` | `depth limit` | 0 |

## Behavior

This flow starts at `check_release_move` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

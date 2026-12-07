# create_triage_item

**Entry point:** `create_triage_item` (`http`)
**Source:** [routers_triage](../modules/routers_triage.md)
**Modules touched:** [config](../modules/config.md), [language_service](../modules/language_service.md), [routers_triage](../modules/routers_triage.md), [system_settings_service](../modules/system_settings_service.md), and 1 more

**Complete modules touched:**

- [config](../modules/config.md)
- [language_service](../modules/language_service.md)
- [routers_triage](../modules/routers_triage.md)
- [system_settings_service](../modules/system_settings_service.md)
- [url_policy](../modules/url_policy.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_triage_item
    participant p1 as _bad_request
    participant p2 as resolve_runtime_ui_language
    participant p3 as backend_error_message
    participant p4 as RuntimeSettingsService.get_app_settings
    participant p5 as entity_not_found_message
    participant p6 as get_settings
    participant p7 as scoped_entity_not_found_message
    participant p8 as entity_deleted_message
    participant p9 as RuntimeSettingsService.resolve
    participant p10 as localized
    participant p11 as RuntimeSettingsService._definition
    participant p12 as RuntimeSettingsService._decrypt_secret
    participant p13 as RuntimeSettingsService._coerce
    participant p14 as normalize_language
    participant p15 as RuntimeSettingsService
    participant p16 as Settings
    participant p17 as RuntimeSettingsService._row
    participant p18 as RuntimeSettingsService._env_value
    participant p19 as RuntimeSettingsError
    participant p20 as RuntimeSettingsService._fernet
    participant p21 as RuntimeSettingsEncryptionError
    participant p22 as normalize_provider_api_url
    participant p23 as isinstance (backend/app/routers/triage.py:_bad_request)
    participant p24 as service.require_filing_details
    participant p25 as service.create
    participant p26 as HTTPException
    participant p27 as error.detail
    participant p28 as str (backend/app/routers/triage.py:_bad_request)
    participant p29 as message.lower
    p0->>p1: _bad_request
    p1->>p2: resolve_runtime_ui_language
    p1->>p3: backend_error_message
    p2->>p4: RuntimeSettingsService.get_app_settings
    p3->>p5: entity_not_found_message
    p2->>p6: get_settings
    p3->>p7: scoped_entity_not_found_message
    p3->>p8: entity_deleted_message
    p4->>p9: RuntimeSettingsService.resolve
    p5->>p10: localized
    p9->>p11: RuntimeSettingsService._definition
    p9->>p12: RuntimeSettingsService._decrypt_secret
    p9->>p13: RuntimeSettingsService._coerce
    p2->>p14: normalize_language
    p2->>p15: RuntimeSettingsService
    p6->>p16: Settings
    p9->>p17: RuntimeSettingsService._row
    p9->>p18: RuntimeSettingsService._env_value
    p11->>p19: RuntimeSettingsError
    p12->>p20: RuntimeSettingsService._fernet
    p12->>p21: RuntimeSettingsEncryptionError
    p13->>p22: normalize_provider_api_url
    p1-->>p23: isinstance (backend/app/routers/triage.py:_bad_request)(error, SourceLinkRefused)
    p0-->>p24: service.require_filing_details(data)
    p0-->>p25: service.create(data)
    p1-->>p26: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error.detail(...))
    p1-->>p27: error.detail
    p1-->>p26: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=backend_error_message(...))
    p1-->>p28: str (backend/app/routers/triage.py:_bad_request)(error)
    p3-->>p29: message.lower
```

> Call sequence diagram shows 30 of 165 interactions; 135 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 48 (44 omitted); unresolved 4 of 72 (68 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 26 groups; 18 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 46; effect analysis evaluated: 27, partial: 1, unavailable: 18. Counts include steps omitted from the displayed trace.

Collector observations for 28 source steps with known totals: observed: 148, emitted: 122, omitted: 26. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_triage_item` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `service.require_filing_details` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.create` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_bad_request` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (backend/app/routers/triage.py:_bad_request)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `resolve_runtime_ui_language` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `normalize_language` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `str(…).strip().lower` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str(…).strip (backend/app/services/lang…ice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/services/lang…ice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. create_triage_item"]
    s2["2. service.require_filing_details"]
    s3["3. service.create"]
    s4["4. _bad_request"]
    s5["5. isinstance (backend/app/routers/triage.py:_bad_request)"]
    s6["6. HTTPException"]
    s7["7. error.detail"]
    s8["8. resolve_runtime_ui_language"]
    s9["9. normalize_language"]
    s10["10. str(…).strip().lower"]
    s11["11. str(…).strip (backend/app/services/lang…ice.py:normalize_language)"]
    s12["12. str (backend/app/services/lang…ice.py:normalize_language)"]
    s1 -. "service.require_filing_details(data)" .-> s2
    s1 -. "service.create(data)" .-> s3
    s1 -->|"_bad_request(service, e)"| s4
    s4 -. "isinstance (backend/app/routers/triage.py:_bad_request)(error, SourceLinkRefused)" .-> s5
    s4 -. "HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error.detail(...))" .-> s6
    s4 -. "error.detail(data not statically known)" .-> s7
    s4 -->|"resolve_runtime_ui_language(service.db)"| s8
    s8 -->|"normalize_language(default)"| s9
    s9 -. "str(…).strip().lower(data not statically known)" .-> s10
    s9 -. "str(…).strip (backend/app/services/lang…ice.py:normalize_language)(data not statically known)" .-> s11
    s9 -. "str (backend/app/services/lang…ice.py:normalize_language)(...)" .-> s12
    click s1 "../modules/routers_triage.md"
    click s4 "../modules/routers_triage.md"
    click s8 "../modules/language_service.md"
    click s9 "../modules/language_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `create_triage_item` | `data: TriageItemCreate`, `service: Annotated[TriageService, Depends(get_triage_service)]` | - | - | `...` |
| `service.require_filing_details` | - | - | - | - |
| `service.create` | - | - | - | - |
| `_bad_request` | `service`, `error: ValueError` | `SourceLinkRefused`, `status`, `status` | - | `HTTPException(...)`, `HTTPException(...)` |
| `isinstance (backend/app/routers/triage.py:_bad_request)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `error.detail` | - | - | - | - |
| `resolve_runtime_ui_language` | `db: Any`, `default: LanguageCode \| None` | - | - | `normalize_language(...)`, `normalize_language(...)`, `fallback` |
| `normalize_language` | `value: Any`, `default: LanguageCode` | - | - | `normalized`, `default` |
| `str(…).strip().lower` | - | - | - | - |
| `str(…).strip (backend/app/services/lang…ice.py:normalize_language)` | - | - | - | - |
| `str (backend/app/services/lang…ice.py:normalize_language)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| create_triage_item | service.require_filing_details | 113 | `service.require_filing_details(data)` |
| create_triage_item | service.create | 114 | `service.create(data)` |
| create_triage_item | _bad_request | 116 | `_bad_request(service, e)` |
| _bad_request | isinstance (backend/app/routers/triage.py:_bad_request) | 67 | `isinstance(error, SourceLinkRefused)` |
| _bad_request | HTTPException | 68 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error.detail(...))` |
| _bad_request | error.detail | 68 | `error.detail(data not statically known)` |
| _bad_request | resolve_runtime_ui_language | 69 | `resolve_runtime_ui_language(service.db)` |
| resolve_runtime_ui_language | normalize_language | 411 | `normalize_language(default)` |
| normalize_language | str(…).strip().lower | 35 | `str(value or '').strip().lower(data not statically known)` |
| normalize_language | str(…).strip (backend/app/services/lang…ice.py:normalize_language) | 35 | `str(value or '').strip(data not statically known)` |
| normalize_language | str (backend/app/services/lang…ice.py:normalize_language) | 35 | `str(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_triage_item` | `service.require_filing_details` | 113 |
| unresolved_call | `create_triage_item` | `service.create` | 114 |
| external_call | `_bad_request` | `isinstance` | 67 |
| external_call | `_bad_request` | `HTTPException` | 68 |
| unresolved_call | `_bad_request` | `error.detail` | 68 |
| unresolved_call | `normalize_language` | `str(value or '').strip().lower` | 35 |
| unresolved_call | `normalize_language` | `str(value or '').strip` | 35 |
| step_limit | `create_triage_item` | `first 12 steps` | 0 |
| truncated_flow | `create_triage_item` | `depth limit` | 0 |

## Behavior

`POST /api/triage` files a triage item. Before creating it, `TriageService.require_filing_details` refuses an item that lacks what is needed to find and plan it: a project hint, at least one label and a priority hint (1 to 10). The refusal names each missing field and lists the active projects (id and name) and existing label slugs, noting that assignee and iteration hints are optional. Items created by imports, mirrors and webhooks bypass this check; their responses report `missing_details` and `needs_details`.

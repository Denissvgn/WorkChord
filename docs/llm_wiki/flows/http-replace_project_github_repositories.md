# replace_project_github_repositories

**Entry point:** `replace_project_github_repositories` (`http`)
**Source:** [routers_github](../modules/routers_github.md)
**Modules touched:** [config](../modules/config.md), [language_service](../modules/language_service.md), [project_github_repository_service](../modules/project_github_repository_service.md), and 3 more

**Complete modules touched:**

- [config](../modules/config.md)
- [language_service](../modules/language_service.md)
- [project_github_repository_service](../modules/project_github_repository_service.md)
- [routers_github](../modules/routers_github.md)
- [system_settings_service](../modules/system_settings_service.md)
- [url_policy](../modules/url_policy.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as replace_project_github_repositories
    participant p1 as resolve_runtime_ui_language
    participant p2 as entity_not_found_message
    participant p3 as ProjectGitHubRepositoryService
    participant p4 as RuntimeSettingsService.get_app_settings
    participant p5 as localized
    participant p6 as RuntimeSettingsService.resolve
    participant p7 as RuntimeSettingsService._definition
    participant p8 as RuntimeSettingsService._decrypt_secret
    participant p9 as RuntimeSettingsService._coerce
    participant p10 as RuntimeSettingsService._fernet
    participant p11 as normalize_provider_api_url
    participant p12 as normalize_language
    participant p13 as RuntimeSettingsService
    participant p14 as get_settings
    participant p15 as RuntimeSettingsService._row
    participant p16 as RuntimeSettingsService._env_value
    participant p17 as RuntimeSettingsError
    participant p18 as RuntimeSettingsEncryptionError
    participant p19 as normalize_external_http_url
    participant p20 as HTTPException
    participant p21 as ProjectGitHubRepositoryService(…).replace_for_project
    participant p22 as exc.detail
    participant p23 as _RESOURCE_LABELS.get
    participant p24 as getattr (backend/app/services/lang…esolve_runtime_ui_language)
    participant p25 as logger.warning
    participant p26 as str(…).strip().lower
    participant p27 as str(…).strip (backend/app/services/lang…vice.py:normalize_language)
    p0->>p1: resolve_runtime_ui_language
    p0->>p2: entity_not_found_message
    p0->>p3: ProjectGitHubRepositoryService
    p1->>p4: RuntimeSettingsService.get_app_settings
    p2->>p5: localized
    p4->>p6: RuntimeSettingsService.resolve
    p6->>p7: RuntimeSettingsService._definition
    p6->>p8: RuntimeSettingsService._decrypt_secret
    p6->>p9: RuntimeSettingsService._coerce
    p8->>p10: RuntimeSettingsService._fernet
    p9->>p11: normalize_provider_api_url
    p1->>p12: normalize_language
    p1->>p13: RuntimeSettingsService
    p1->>p14: get_settings
    p6->>p15: RuntimeSettingsService._row
    p6->>p16: RuntimeSettingsService._env_value
    p7->>p17: RuntimeSettingsError
    p8->>p18: RuntimeSettingsEncryptionError
    p11->>p19: normalize_external_http_url
    p0-->>p20: HTTPException(status_code=exc.status, detail=exc.detail(...))
    p0-->>p21: ProjectGitHubRepositoryService(…).replace_for_project(project_id, data.repositories)
    p0-->>p22: exc.detail
    p0-->>p20: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=entity_not_found_message(...))
    p2-->>p23: _RESOURCE_LABELS.get(entity, (...))
    p1-->>p24: getattr (backend/app/services/lang…esolve_runtime_ui_language)(settings, 'app_ui_language', None)
    p1-->>p25: logger.warning('Unable to resolve DB-backed runtime UI language using fallback', exc_info=True)
    p1-->>p24: getattr (backend/app/services/lang…esolve_runtime_ui_language)(get_settings(...), 'app_ui_language', None)
    p1-->>p25: logger.warning('Unable to resolve environment-backed UI language using fallback', exc_info=True)
    p12-->>p26: str(…).strip().lower
    p12-->>p27: str(…).strip (backend/app/services/lang…vice.py:normalize_language)
```

> Call sequence diagram shows 30 of 75 interactions; 45 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 18 (14 omitted); unresolved 7 of 15 (8 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/language_service.py:normalize_language` | 7 | - | external | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._definition` | 13 | - | unresolved | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._row` | 16 | - | unresolved | 3 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._row` | 16 | - | external | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._decrypt_secret` | 21 | - | unresolved | 3 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._fernet` | 24 | - | external | 2 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._fernet` | 24 | [backend/app/services/system_settings_service.py](../modules/system_settings_service.md) | internal | 2 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._coerce` | 31 | - | external | 8 |
> Omission summary shows 8 of 18 groups; 10 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 43; effect analysis evaluated: 25, partial: 0, unavailable: 18. Counts include steps omitted from the displayed trace.

Collector observations for 25 source steps with known totals: observed: 95, emitted: 95, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `replace_project_github_repositories` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `ProjectGitHubRepositoryService(…).replace_for_project` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ProjectGitHubRepositoryService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `resolve_runtime_ui_language` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `normalize_language` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `str(…).strip().lower` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str(…).strip (backend/app/services/lang…vice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/services/lang…vice.py:normalize_language)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `RuntimeSettingsService.get_app_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `RuntimeSettingsService.resolve` | `available` | `evaluated` | `available` | `4` | `4` | `0` |

```mermaid
flowchart LR
    s1["1. replace_project_github_repositories"]
    s2["2. ProjectGitHubRepositoryService(…).replace_for_project"]
    s3["3. ProjectGitHubRepositoryService"]
    s4["4. HTTPException"]
    s5["5. exc.detail"]
    s6["6. resolve_runtime_ui_language"]
    s7["7. normalize_language"]
    s8["8. str(…).strip().lower"]
    s9["9. str(…).strip (backend/app/services/lang…vice.py:normalize_language)"]
    s10["10. str (backend/app/services/lang…vice.py:normalize_language)"]
    s11["11. RuntimeSettingsService.get_app_settings"]
    s12["12. RuntimeSettingsService.resolve"]
    s1 -. "ProjectGitHubRepositoryService(…).replace_for_project(project_id, data.repositories)" .-> s2
    s1 -->|"ProjectGitHubRepositoryService(db)"| s3
    s1 -. "HTTPException(status_code=exc.status, detail=exc.detail(...))" .-> s4
    s1 -. "exc.detail(data not statically known)" .-> s5
    s1 -->|"resolve_runtime_ui_language(db)"| s6
    s6 -->|"normalize_language(default)"| s7
    s7 -. "str(…).strip().lower(data not statically known)" .-> s8
    s7 -. "str(…).strip (backend/app/services/lang…vice.py:normalize_language)(data not statically known)" .-> s9
    s7 -. "str (backend/app/services/lang…vice.py:normalize_language)(...)" .-> s10
    s6 -->|"RuntimeSettingsService.get_app_settings(data not statically known)"| s11
    s11 -->|"RuntimeSettingsService.resolve('app.ui_language')"| s12
    click s1 "../modules/routers_github.md"
    click s3 "../modules/project_github_repository_service.md"
    click s6 "../modules/language_service.md"
    click s7 "../modules/language_service.md"
    click s11 "../modules/system_settings_service.md"
    click s12 "../modules/system_settings_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `replace_project_github_repositories` | `project_id: int`, `data: ProjectGitHubRepositoriesUpdate`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `ReleaseRefusal`, `status` | - | `repositories` |
| `ProjectGitHubRepositoryService(…).replace_for_project` | - | - | - | - |
| `ProjectGitHubRepositoryService` | `db: AsyncSession` | - | `self.db` | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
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
| replace_project_github_repositories | ProjectGitHubRepositoryService(…).replace_for_project | 80 | `ProjectGitHubRepositoryService(db).replace_for_project(project_id, data.repositories)` |
| replace_project_github_repositories | ProjectGitHubRepositoryService | 80 | `ProjectGitHubRepositoryService(db)` |
| replace_project_github_repositories | HTTPException | 82 | `HTTPException(status_code=exc.status, detail=exc.detail(...))` |
| replace_project_github_repositories | exc.detail | 82 | `exc.detail(data not statically known)` |
| replace_project_github_repositories | resolve_runtime_ui_language | 84 | `resolve_runtime_ui_language(db)` |
| resolve_runtime_ui_language | normalize_language | 411 | `normalize_language(default)` |
| normalize_language | str(…).strip().lower | 35 | `str(value or '').strip().lower(data not statically known)` |
| normalize_language | str(…).strip (backend/app/services/lang…vice.py:normalize_language) | 35 | `str(value or '').strip(data not statically known)` |
| normalize_language | str (backend/app/services/lang…vice.py:normalize_language) | 35 | `str(...)` |
| resolve_runtime_ui_language | RuntimeSettingsService.get_app_settings | 416 | `RuntimeSettingsService(db).get_app_settings(data not statically known)` |
| RuntimeSettingsService.get_app_settings | RuntimeSettingsService.resolve | 337 | `self.resolve('app.ui_language')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `replace_project_github_repositories` | `ProjectGitHubRepositoryService(db).replace_for_project` | 80 |
| external_call | `replace_project_github_repositories` | `HTTPException` | 82 |
| unresolved_call | `replace_project_github_repositories` | `exc.detail` | 82 |
| unresolved_call | `normalize_language` | `str(value or '').strip().lower` | 35 |
| unresolved_call | `normalize_language` | `str(value or '').strip` | 35 |
| step_limit | `replace_project_github_repositories` | `first 12 steps` | 0 |
| truncated_flow | `replace_project_github_repositories` | `depth limit` | 0 |

## Behavior

This flow starts at `replace_project_github_repositories` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

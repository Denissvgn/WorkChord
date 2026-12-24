# list_project_github_repositories

**Entry point:** `list_project_github_repositories` (`http`)
**Source:** [routers_github](../modules/routers_github.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [language_service](../modules/language_service.md), and 4 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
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
    participant p0 as list_project_github_repositories
    participant p1 as ProjectGitHubRepositoryService.list_for_project
    participant p2 as resolve_runtime_ui_language
    participant p3 as entity_not_found_message
    participant p4 as ProjectGitHubRepositoryService
    participant p5 as RuntimeSettingsService.get_app_settings
    participant p6 as localized
    participant p7 as require_project
    participant p8 as RuntimeSettingsService.resolve
    participant p9 as get_settings
    participant p10 as RuntimeSettingsService._definition
    participant p11 as RuntimeSettingsService._decrypt_secret
    participant p12 as RuntimeSettingsService._coerce
    participant p13 as RuntimeSettingsService._fernet
    participant p14 as normalize_provider_api_url
    participant p15 as normalize_language
    participant p16 as RuntimeSettingsService
    participant p17 as AuthorityError
    participant p18 as Settings
    participant p19 as RuntimeSettingsService._row
    participant p20 as RuntimeSettingsService._env_value
    participant p21 as RuntimeSettingsError
    participant p22 as RuntimeSettingsEncryptionError
    participant p23 as normalize_external_http_url
    participant p24 as HTTPException
    participant p25 as self.db.scalar
    participant p26 as _RESOURCE_LABELS.get
    participant p27 as select(…).where (backend/app/services/proj…ryService.list_for_project)
    participant p28 as select (backend/app/services/proj…ryService.list_for_project)
    participant p29 as self.db.execute (backend/app/services/proj…ryService.list_for_project)
    participant p30 as getattr (backend/app/services/lang…esolve_runtime_ui_language)
    p0->>p1: ProjectGitHubRepositoryService.list_for_project
    p0->>p2: resolve_runtime_ui_language
    p0->>p3: entity_not_found_message
    p0->>p4: ProjectGitHubRepositoryService
    p2->>p5: RuntimeSettingsService.get_app_settings
    p3->>p6: localized
    p1->>p7: require_project
    p5->>p8: RuntimeSettingsService.resolve
    p7->>p9: get_settings
    p8->>p10: RuntimeSettingsService._definition
    p8->>p11: RuntimeSettingsService._decrypt_secret
    p8->>p12: RuntimeSettingsService._coerce
    p11->>p13: RuntimeSettingsService._fernet
    p12->>p14: normalize_provider_api_url
    p2->>p15: normalize_language
    p2->>p16: RuntimeSettingsService
    p7->>p17: AuthorityError
    p9->>p18: Settings
    p8->>p19: RuntimeSettingsService._row
    p8->>p20: RuntimeSettingsService._env_value
    p10->>p21: RuntimeSettingsError
    p11->>p22: RuntimeSettingsEncryptionError
    p14->>p23: normalize_external_http_url
    p0-->>p24: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=entity_not_found_message(...))
    p1-->>p25: self.db.scalar(...)
    p3-->>p26: _RESOURCE_LABELS.get(entity, (...))
    p1-->>p27: select(…).where (backend/app/services/proj…ryService.list_for_project)(...)
    p1-->>p28: select (backend/app/services/proj…ryService.list_for_project)(Project.id)
    p1-->>p29: self.db.execute (backend/app/services/proj…ryService.list_for_project)(...)
    p2-->>p30: getattr (backend/app/services/lang…esolve_runtime_ui_language)(settings, 'app_ui_language', None)
```

> Call sequence diagram shows 30 of 90 interactions; 60 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 19 (16 omitted); unresolved 4 of 23 (19 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:require_project` | 6 | - | unresolved | 3 |
| `backend/app/authority.py:require_project` | 6 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/project_github_repository_service.py:ProjectGitHubRepositoryService.list_for_project` | 2 | - | unresolved | 4 |
| `backend/app/services/project_github_repository_service.py:ProjectGitHubRepositoryService.list_for_project` | 2 | - | external | 1 |
| `backend/app/services/language_service.py:normalize_language` | 22 | - | unresolved | 2 |
| `backend/app/services/language_service.py:normalize_language` | 22 | - | external | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._definition` | 28 | - | unresolved | 1 |
| `backend/app/services/system_settings_service.py:RuntimeSettingsService._row` | 31 | - | unresolved | 3 |
> Omission summary shows 8 of 26 groups; 18 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 49; effect analysis evaluated: 28, partial: 0, unavailable: 21. Counts include steps omitted from the displayed trace.

Collector observations for 28 source steps with known totals: observed: 104, emitted: 104, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_project_github_repositories` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `ProjectGitHubRepositoryService.list_for_project` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `self.db.scalar` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/proj…ryService.list_for_project)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/proj…ryService.list_for_project)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_project` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `authority.allows_project_role` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_project_github_repositories"]
    s2["2. ProjectGitHubRepositoryService.list_for_project"]
    s3["3. self.db.scalar"]
    s4["4. select(…).where (backend/app/services/proj…ryService.list_for_project)"]
    s5["5. select (backend/app/services/proj…ryService.list_for_project)"]
    s6["6. require_project"]
    s7["7. db.info.get"]
    s8["8. get_settings"]
    s9["9. Settings"]
    s10["10. AuthorityError"]
    s11["11. authority.allows_project_role"]
    s12["12. AuthorityError"]
    s1 -->|"ProjectGitHubRepositoryService.list_for_project(project_id)"| s2
    s2 -. "self.db.scalar(...)" .-> s3
    s2 -. "select(…).where (backend/app/services/proj…ryService.list_for_project)(...)" .-> s4
    s2 -. "select (backend/app/services/proj…ryService.list_for_project)(Project.id)" .-> s5
    s2 -->|"require_project(self.db, project_id, 'read')"| s6
    s6 -. "db.info.get('authority')" .-> s7
    s6 -->|"get_settings(data not statically known)"| s8
    s8 -->|"Settings(data not statically known)"| s9
    s6 -->|"AuthorityError('authentication_required', 'Sign in to continue.', 401)"| s10
    s6 -. "authority.allows_project_role(project_id, action)" .-> s11
    s6 -->|"AuthorityError(data not statically known)"| s12
    click s1 "../modules/routers_github.md"
    click s2 "../modules/project_github_repository_service.md"
    click s6 "../modules/app_authority.md"
    click s8 "../modules/config.md"
    click s9 "../modules/config.md"
    click s10 "../modules/app_authority.md"
    click s12 "../modules/app_authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_project_github_repositories` | `project_id: int`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status` | - | `repositories` |
| `ProjectGitHubRepositoryService.list_for_project` | `project_id: int` | `Project`, `self.db`, `ProjectGitHubRepository` | - | `None`, `...` |
| `self.db.scalar` | - | - | - | - |
| `select(…).where (backend/app/services/proj…ryService.list_for_project)` | - | - | - | - |
| `select (backend/app/services/proj…ryService.list_for_project)` | - | - | - | - |
| `require_project` | `db`, `project_id`, `action` | - | - | `none` |
| `db.info.get` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `authority.allows_project_role` | - | - | - | - |
| `AuthorityError` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_project_github_repositories | ProjectGitHubRepositoryService.list_for_project | 59 | `ProjectGitHubRepositoryService(db).list_for_project(project_id)` |
| ProjectGitHubRepositoryService.list_for_project | self.db.scalar | 32 | `self.db.scalar(...)` |
| ProjectGitHubRepositoryService.list_for_project | select(…).where (backend/app/services/proj…ryService.list_for_project) | 32 | `select(Project.id).where(...)` |
| ProjectGitHubRepositoryService.list_for_project | select (backend/app/services/proj…ryService.list_for_project) | 32 | `select(Project.id)` |
| ProjectGitHubRepositoryService.list_for_project | require_project | 34 | `require_project(self.db, project_id, 'read')` |
| require_project | db.info.get | 147 | `db.info.get('authority')` |
| require_project | get_settings | 149 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| require_project | AuthorityError | 151 | `AuthorityError('authentication_required', 'Sign in to continue.', 401)` |
| require_project | authority.allows_project_role | 152 | `authority.allows_project_role(project_id, action)` |
| require_project | AuthorityError | 153 | `AuthorityError(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `ProjectGitHubRepositoryService.list_for_project` | `self.db.scalar` | 32 |
| unresolved_call | `ProjectGitHubRepositoryService.list_for_project` | `select(Project.id).where` | 32 |
| external_call | `ProjectGitHubRepositoryService.list_for_project` | `select` | 32 |
| unresolved_call | `require_project` | `db.info.get` | 147 |
| unresolved_call | `require_project` | `authority.allows_project_role` | 152 |
| step_limit | `list_project_github_repositories` | `first 12 steps` | 0 |
| truncated_flow | `list_project_github_repositories` | `depth limit` | 0 |

## Behavior

This flow starts at `list_project_github_repositories` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

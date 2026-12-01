# task_github_catch_up

**Entry point:** `task_github_catch_up` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [authority](../modules/authority.md), [config](../modules/config.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), and 6 more

**Complete modules touched:**

- [authority](../modules/authority.md)
- [config](../modules/config.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [url_policy](../modules/url_policy.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_github_catch_up
    participant p1 as GitHubReconciliationService.catch_up
    participant p2 as domain_result
    participant p3 as GitHubReconciliationService
    participant p4 as GitHubReconciliationService._task
    participant p5 as GitHubReconciliationService._pull_links
    participant p6 as GitHubStatusService.from_runtime
    participant p7 as GitHubReconciliationService.view
    participant p8 as RuntimeSettingsService.get_github_settings
    participant p9 as ExternalLinkService.iter_task_pull_links
    participant p10 as require_project
    participant p11 as relation_for
    participant p12 as GitHubReconciliationService._pull
    participant p13 as RuntimeSettingsService.resolve
    participant p14 as replaced_by
    participant p15 as current_link_observation
    participant p16 as get_settings
    participant p17 as replacing
    participant p18 as GitHubReconciliationService._submissions
    participant p19 as pull_request_key
    participant p20 as parse_github_url
    participant p21 as RuntimeSettingsService._definition
    participant p22 as _sha
    participant p23 as RuntimeSettingsService._decrypt_secret
    participant p24 as RuntimeSettingsService._coerce
    participant p25 as RuntimeSettingsService
    participant p26 as ExternalLinkService
    participant p27 as GitHubStatusService
    participant p28 as pull_state
    participant p29 as HTTPException
    participant p30 as exc.detail
    p0->>p1: GitHubReconciliationService.catch_up
    p0->>p2: domain_result
    p0->>p3: GitHubReconciliationService
    p1->>p4: GitHubReconciliationService._task
    p1->>p5: GitHubReconciliationService._pull_links
    p1->>p6: GitHubStatusService.from_runtime
    p1->>p7: GitHubReconciliationService.view
    p6->>p8: RuntimeSettingsService.get_github_settings
    p5->>p9: ExternalLinkService.iter_task_pull_links
    p4->>p10: require_project
    p7->>p11: relation_for
    p7->>p12: GitHubReconciliationService._pull
    p8->>p13: RuntimeSettingsService.resolve
    p11->>p14: replaced_by
    p12->>p15: current_link_observation
    p10->>p16: get_settings
    p11->>p17: replacing
    p12->>p18: GitHubReconciliationService._submissions
    p9->>p19: pull_request_key
    p19->>p20: parse_github_url
    p13->>p21: RuntimeSettingsService._definition
    p18->>p22: _sha
    p13->>p23: RuntimeSettingsService._decrypt_secret
    p13->>p24: RuntimeSettingsService._coerce
    p6->>p25: RuntimeSettingsService
    p5->>p26: ExternalLinkService
    p6->>p27: GitHubStatusService
    p12->>p28: pull_state
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p2-->>p30: exc.detail
```

> Call sequence diagram shows 30 of 208 interactions; 178 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 41 (40 omitted); unresolved 1 of 86 (85 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 5 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService._task` | 11 | - | unresolved | 2 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService._task` | 11 | - | external | 2 |
| `backend/app/authority.py:require_project` | 16 | - | unresolved | 2 |
| `backend/app/config.py:get_settings` | 18 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/authority.py:require_project` | 16 | [backend/app/authority.py](../modules/authority.md) | internal | 2 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService._pull_links` | 23 | - | external | 2 |
| `backend/app/services/external_link_service.py:ExternalLinkService.iter_task_pull_links` | 25 | - | unresolved | 7 |
> Omission summary shows 8 of 55 groups; 47 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 82; effect analysis evaluated: 50, partial: 1, unavailable: 31. Counts include steps omitted from the displayed trace.

Collector observations for 51 source steps with known totals: observed: 256, emitted: 251, omitted: 5. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_github_catch_up` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `GitHubReconciliationService.catch_up` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `GitHubReconciliationService._task` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `self.db.scalar` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_github_catch_up"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. str (backend/app/routers/task_domain.py:domain_result)"]
    s7["7. HTTPException"]
    s8["8. str (backend/app/routers/task_domain.py:domain_result)"]
    s9["9. HTTPException"]
    s10["10. GitHubReconciliationService.catch_up"]
    s11["11. GitHubReconciliationService._task"]
    s12["12. self.db.scalar"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(404, detail=str(...))" .-> s5
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s6
    s2 -. "HTTPException(422, detail=[...])" .-> s7
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s8
    s2 -. "HTTPException(404, detail='Task not found or inaccessible')" .-> s9
    s1 -->|"GitHubReconciliationService.catch_up(task_id)"| s10
    s10 -->|"GitHubReconciliationService._task(task_id, 'edit')"| s11
    s11 -. "self.db.scalar(...)" .-> s12
    b0["mutation fetched.append"]
    s10 -. "mutation fetched.append" .-> b0
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
    click s10 "../modules/github_reconciliation_service.md"
    click s11 "../modules/github_reconciliation_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_github_catch_up` | `task_id: int`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `GitHubReconciliationService.catch_up` | `task_id: int` | `MAX_CATCH_UP_LINKS`, `self.db`, `ExternalLinkValidationError` | - | `...` |
| `GitHubReconciliationService._task` | `task_id: int`, `action: str` | `Task`, `self.db` | - | `task` |
| `self.db.scalar` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_github_catch_up | domain_result | 387 | `domain_result(...)` |
| domain_result | HTTPException | 56 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 56 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 58 | `HTTPException(404, detail=str(...))` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 58 | `str(exc)` |
| domain_result | HTTPException | 60 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 60 | `str(exc)` |
| domain_result | HTTPException | 62 | `HTTPException(404, detail='Task not found or inaccessible')` |
| task_github_catch_up | GitHubReconciliationService.catch_up | 387 | `GitHubReconciliationService(db).catch_up(task_id)` |
| GitHubReconciliationService.catch_up | GitHubReconciliationService._task | 95 | `self._task(task_id, 'edit')` |
| GitHubReconciliationService._task | self.db.scalar | 78 | `self.db.scalar(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `fetched.append` | `GitHubReconciliationService.catch_up` | 108 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 56 |
| unresolved_call | `domain_result` | `exc.detail` | 56 |
| external_call | `domain_result` | `HTTPException` | 58 |
| external_call | `domain_result` | `HTTPException` | 60 |
| external_call | `domain_result` | `HTTPException` | 62 |
| unresolved_call | `GitHubReconciliationService._task` | `self.db.scalar` | 78 |
| step_limit | `task_github_catch_up` | `first 12 steps` | 0 |
| truncated_flow | `task_github_catch_up` | `depth limit` | 0 |

## Behavior

Requires edit permission on the task. It refreshes the task's own GitHub pull request links, up to a fixed bound, from GitHub for events a deployment never received, then returns the same reconciliation view. It reads only this task's links and accepts nothing.

When catch-up records a merge, it evaluates the project’s merge rules after applying the full batch of observations in the same transaction. An eligible task can move to Implemented during catch-up. Independent review still owns acceptance.

When catch-up records a merged pull request, it evaluates the project’s merge rules after saving the batch of observations in the same transaction. If a rule moves the task to Implemented, the returned reconciliation reflects that status.

Before saving the batch, catch-up checks that each fetched result still matches a GitHub pull request link on the task. Deleted links and links retargeted to a different pull request are skipped while other results can still be saved. Equivalent URL spellings still match the same pull request.

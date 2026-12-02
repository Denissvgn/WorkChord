# task_github_reconciliation

**Entry point:** `task_github_reconciliation` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [authority](../modules/authority.md), [config](../modules/config.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), and 4 more

**Complete modules touched:**

- [authority](../modules/authority.md)
- [config](../modules/config.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [task_replacement_service](../modules/task_replacement_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_github_reconciliation
    participant p1 as GitHubReconciliationService.view
    participant p2 as domain_result
    participant p3 as GitHubReconciliationService
    participant p4 as GitHubReconciliationService._task
    participant p5 as GitHubReconciliationService._pull_links
    participant p6 as relation_for
    participant p7 as GitHubReconciliationService._pull
    participant p8 as replaced_by
    participant p9 as current_link_observation
    participant p10 as ExternalLinkService.iter_task_pull_links
    participant p11 as replacing
    participant p12 as GitHubReconciliationService._submissions
    participant p13 as require_project
    participant p14 as get_settings
    participant p15 as _sha
    participant p16 as pull_request_key
    participant p17 as parse_github_url
    participant p18 as pull_state
    participant p19 as ExternalLinkService
    participant p20 as GitHubReconciliationService._next
    participant p21 as parse_github_time
    participant p22 as internal_authority
    participant p23 as AuthorityError
    participant p24 as Settings
    participant p25 as GitHubLinkError
    participant p26 as _commit
    participant p27 as ParsedGitHubLink
    participant p28 as HTTPException
    participant p29 as exc.detail
    participant p30 as (…).all (backend/app/services/gith…econciliationService.view)
    p0->>p1: GitHubReconciliationService.view
    p0->>p2: domain_result
    p0->>p3: GitHubReconciliationService
    p1->>p4: GitHubReconciliationService._task
    p1->>p5: GitHubReconciliationService._pull_links
    p1->>p6: relation_for
    p1->>p7: GitHubReconciliationService._pull
    p6->>p8: replaced_by
    p7->>p9: current_link_observation
    p5->>p10: ExternalLinkService.iter_task_pull_links
    p6->>p11: replacing
    p7->>p12: GitHubReconciliationService._submissions
    p4->>p13: require_project
    p13->>p14: get_settings
    p12->>p15: _sha
    p10->>p16: pull_request_key
    p16->>p17: parse_github_url
    p7->>p18: pull_state
    p5->>p19: ExternalLinkService
    p7->>p20: GitHubReconciliationService._next
    p7->>p21: parse_github_time
    p8->>p22: internal_authority
    p13->>p23: AuthorityError
    p14->>p24: Settings
    p17->>p25: GitHubLinkError
    p17->>p26: _commit
    p17->>p27: ParsedGitHubLink
    p2-->>p28: HTTPException(409, detail=exc.detail(...))
    p2-->>p29: exc.detail
    p1-->>p30: (…).all (backend/app/services/gith…econciliationService.view)
```

> Call sequence diagram shows 30 of 149 interactions; 119 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 30 (29 omitted); unresolved 2 of 75 (73 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 5 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService._task` | 11 | - | unresolved | 2 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService._task` | 11 | - | external | 2 |
| `backend/app/authority.py:require_project` | 16 | - | unresolved | 2 |
| `backend/app/authority.py:require_project` | 16 | [backend/app/authority.py](../modules/authority.md) | internal | 1 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService.view` | 10 | - | unresolved | 10 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService.view` | 10 | - | external | 3 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService._pull_links` | 35 | - | external | 2 |
> Omission summary shows 8 of 36 groups; 28 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 45; effect analysis evaluated: 31, partial: 1, unavailable: 13. Counts include steps omitted from the displayed trace.

Collector observations for 32 source steps with known totals: observed: 180, emitted: 175, omitted: 5. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_github_reconciliation` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `GitHubReconciliationService.view` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `GitHubReconciliationService._task` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `self.db.scalar` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_github_reconciliation"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. str"]
    s7["7. HTTPException"]
    s8["8. str"]
    s9["9. HTTPException"]
    s10["10. GitHubReconciliationService.view"]
    s11["11. GitHubReconciliationService._task"]
    s12["12. self.db.scalar"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(404, detail=str(...))" .-> s5
    s2 -. "str(exc)" .-> s6
    s2 -. "HTTPException(422, detail=[...])" .-> s7
    s2 -. "str(exc)" .-> s8
    s2 -. "HTTPException(404, detail='Task not found or inaccessible')" .-> s9
    s1 -->|"GitHubReconciliationService.view(task_id)"| s10
    s10 -->|"GitHubReconciliationService._task(task_id, 'read')"| s11
    s11 -. "self.db.scalar(...)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
    click s10 "../modules/github_reconciliation_service.md"
    click s11 "../modules/github_reconciliation_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_github_reconciliation` | `task_id: int`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `GitHubReconciliationService.view` | `task_id: int` | `self.db`, `Task` | - | `{...}` |
| `GitHubReconciliationService._task` | `task_id: int`, `action: str` | `Task`, `self.db` | - | `task` |
| `self.db.scalar` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_github_reconciliation | domain_result | 374 | `domain_result(...)` |
| domain_result | HTTPException | 56 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 56 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 58 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 58 | `str(exc)` |
| domain_result | HTTPException | 60 | `HTTPException(422, detail=[...])` |
| domain_result | str | 60 | `str(exc)` |
| domain_result | HTTPException | 62 | `HTTPException(404, detail='Task not found or inaccessible')` |
| task_github_reconciliation | GitHubReconciliationService.view | 374 | `GitHubReconciliationService(db).view(task_id)` |
| GitHubReconciliationService.view | GitHubReconciliationService._task | 114 | `self._task(task_id, 'read')` |
| GitHubReconciliationService._task | self.db.scalar | 78 | `self.db.scalar(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 56 |
| unresolved_call | `domain_result` | `exc.detail` | 56 |
| external_call | `domain_result` | `HTTPException` | 58 |
| external_call | `domain_result` | `HTTPException` | 60 |
| external_call | `domain_result` | `HTTPException` | 62 |
| unresolved_call | `GitHubReconciliationService._task` | `self.db.scalar` | 78 |
| step_limit | `task_github_reconciliation` | `first 12 steps` | 0 |
| truncated_flow | `task_github_reconciliation` | `depth limit` | 0 |

## Behavior

Compares, for each pull request linked to the task, the commit each run submitted with the observed head, checks, merge or unmerged closure and review state, and names who acts next. A replaced original or a replacement shows its relation and successor pull requests. Observing a merge never accepts or closes a task: acceptance stays with the independent reviewer's verdict.

When a stored observation includes both a repository and a pull request number, reconciliation compares that identity with the current task link. A mismatch is shown as unobserved until a fresh observation supplies the selected pull request’s status and merge details.

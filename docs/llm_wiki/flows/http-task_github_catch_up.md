# task_github_catch_up

**Entry point:** `task_github_catch_up` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [admin_read](../modules/admin_read.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), and 21 more

**Complete modules touched:**

- [admin_read](../modules/admin_read.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [delivery_time_github](../modules/delivery_time_github.md)
- [delivery_time_service](../modules/delivery_time_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [merge_approval](../modules/merge_approval.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [query_limits](../modules/query_limits.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [services_delivery_time](../modules/services_delivery_time.md)
- [sql_semantics](../modules/sql_semantics.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)
- [time](../modules/time.md)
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
    participant p7 as read_further
    participant p8 as GitHubReconciliationService.view
    participant p9 as RuntimeSettingsService.get_github_settings
    participant p10 as ExternalLinkService.iter_task_pull_links
    participant p11 as DeliveryTimeService.recorded
    participant p12 as has_current_acceptance
    participant p13 as _accepted_selection
    participant p14 as DeliveryTimeService.deployments_to_ask
    participant p15 as require_project
    participant p16 as _tasks_per_pull
    participant p17 as github_reads_refusal
    participant p18 as relation_for
    participant p19 as GitHubReconciliationService._pull
    participant p20 as provider_error_code
    participant p21 as _own_failure
    participant p22 as merge_hold
    participant p23 as _PullReads.read
    participant p24 as receipt
    participant p25 as RuntimeSettingsService.resolve
    participant p26 as DeliveryTimeService._recorded
    participant p27 as _refusal
    participant p28 as replaced_by
    participant p29 as HTTPException
    participant p30 as delivery_time_github.monotonic
    p0->>p1: GitHubReconciliationService.catch_up
    p0->>p2: domain_result
    p0->>p3: GitHubReconciliationService
    p1->>p4: GitHubReconciliationService._task
    p1->>p5: GitHubReconciliationService._pull_links
    p1->>p6: GitHubStatusService.from_runtime
    p1->>p7: read_further
    p1->>p8: GitHubReconciliationService.view
    p6->>p9: RuntimeSettingsService.get_github_settings
    p5->>p10: ExternalLinkService.iter_task_pull_links
    p7->>p11: DeliveryTimeService.recorded
    p8->>p12: has_current_acceptance
    p8->>p13: _accepted_selection
    p7->>p14: DeliveryTimeService.deployments_to_ask
    p4->>p15: require_project
    p7->>p16: _tasks_per_pull
    p8->>p17: github_reads_refusal
    p8->>p18: relation_for
    p8->>p19: GitHubReconciliationService._pull
    p7->>p20: provider_error_code
    p7->>p21: _own_failure
    p8->>p22: merge_hold
    p7->>p23: _PullReads.read
    p8->>p24: receipt
    p9->>p25: RuntimeSettingsService.resolve
    p11->>p26: DeliveryTimeService._recorded
    p17->>p27: _refusal
    p18->>p28: replaced_by
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: delivery_time_github.monotonic
```

> Call sequence diagram shows 30 of 641 interactions; 611 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 121 (120 omitted); unresolved 1 of 287 (286 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 3 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 9 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService._task` | 18 | - | unresolved | 2 |
| `backend/app/services/github_reconciliation_service.py:GitHubReconciliationService._task` | 18 | - | external | 2 |
| `backend/app/authority.py:require_project` | 23 | - | unresolved | 3 |
| `backend/app/authority.py:require_project` | 23 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/config.py:get_settings` | 25 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/authority.py:require_project` | 23 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
> Omission summary shows 8 of 208 groups; 200 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 234; effect analysis evaluated: 189, partial: 4, unavailable: 41. Counts include steps omitted from the displayed trace.

Collector observations for 193 source steps with known totals: observed: 1012, emitted: 1001, omitted: 11. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_github_catch_up` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_github_catch_up"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. exc.detail"]
    s9["9. HTTPException"]
    s10["10. str (backend/app/routers/task_domain.py:domain_result)"]
    s11["11. HTTPException"]
    s12["12. str (backend/app/routers/task_domain.py:domain_result)"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail(data not statically known)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s10
    s2 -. "HTTPException(404, detail=str(...))" .-> s11
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_github_catch_up` | `task_id: int`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_github_catch_up | domain_result | 495 | `domain_result(...)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 75 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 75 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 78 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 78 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 81 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 81 | `str(exc)` |
| domain_result | HTTPException | 83 | `HTTPException(404, detail=str(...))` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 83 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 75 |
| unresolved_call | `domain_result` | `exc.detail` | 75 |
| external_call | `domain_result` | `HTTPException` | 78 |
| unresolved_call | `domain_result` | `exc.detail` | 78 |
| external_call | `domain_result` | `HTTPException` | 81 |
| external_call | `domain_result` | `HTTPException` | 83 |
| step_limit | `task_github_catch_up` | `first 12 steps` | 0 |
| truncated_flow | `task_github_catch_up` | `depth limit` | 0 |

## Behavior

Requires edit permission on the task. It refreshes the task's own GitHub pull request links, up to a fixed bound, from GitHub for events a deployment never received, then returns the same reconciliation view. It reads only this task's links and accepts nothing.

When catch-up records a merge, it evaluates the project’s merge rules after applying the full batch of observations in the same transaction. An eligible task can move to Implemented during catch-up. Independent review still owns acceptance.

When catch-up records a merged pull request, it evaluates the project’s merge rules after saving the batch of observations in the same transaction. If a rule moves the task to Implemented, the returned reconciliation reflects that status.

Before saving the batch, catch-up checks that each fetched result still matches a GitHub pull request link on the task. Deleted links and links retargeted to a different pull request are skipped while other results can still be saved. Equivalent URL spellings still match the same pull request.

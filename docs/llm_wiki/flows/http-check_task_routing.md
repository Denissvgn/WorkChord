# check_task_routing

**Entry point:** `check_task_routing` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [manual_provenance_service](../modules/manual_provenance_service.md), and 8 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [query_limits](../modules/query_limits.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_routing](../modules/task_routing.md)
- [task_routing_service](../modules/task_routing_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as check_task_routing
    participant p1 as TaskBriefService.routing_check
    participant p2 as domain_result
    participant p3 as TaskBriefService
    participant p4 as resolve_routing
    participant p5 as check_routing
    participant p6 as stored_routing_invalid_check
    participant p7 as project_policy
    participant p8 as assignee_models
    participant p9 as refuse_merged_profile
    participant p10 as _contributor_publishers
    participant p11 as _issues
    participant p12 as suggest_routing
    participant p13 as different_publisher_required
    participant p14 as _rung_from
    participant p15 as review_history
    participant p16 as _attempt_history
    participant p17 as carried_contributors
    participant p18 as catalog_entries
    participant p19 as RoutingCheck
    participant p20 as _routing_keys
    participant p21 as RoutingIssue
    participant p22 as _Facts
    participant p23 as _verifier_profiles
    participant p24 as _refreshed
    participant p25 as ProfileMergeRefused
    participant p26 as AssigneeModels
    participant p27 as _available
    participant p28 as _choose_first_rung
    participant p29 as HTTPException
    participant p30 as self.tasks.get_by_id
    p0->>p1: TaskBriefService.routing_check
    p0->>p2: domain_result
    p0->>p3: TaskBriefService
    p1->>p4: resolve_routing
    p1->>p5: check_routing
    p1->>p6: stored_routing_invalid_check
    p5->>p7: project_policy
    p5->>p8: assignee_models
    p4->>p9: refuse_merged_profile
    p5->>p10: _contributor_publishers
    p5->>p11: _issues
    p5->>p12: suggest_routing
    p7->>p13: different_publisher_required
    p12->>p14: _rung_from
    p10->>p15: review_history
    p15->>p16: _attempt_history
    p15->>p17: carried_contributors
    p4->>p18: catalog_entries
    p5->>p19: RoutingCheck
    p4->>p20: _routing_keys
    p6->>p21: RoutingIssue
    p5->>p22: _Facts
    p5->>p23: _verifier_profiles
    p5->>p24: _refreshed
    p9->>p25: ProfileMergeRefused
    p8->>p26: AssigneeModels
    p11->>p27: _available
    p12->>p28: _choose_first_rung
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.tasks.get_by_id(task_id)
```

> Call sequence diagram shows 30 of 232 interactions; 202 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 51 (50 omitted); unresolved 1 of 112 (111 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 3 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 9 |
| `backend/app/services/task_brief_service.py:TaskBriefService.routing_check` | 16 | - | external | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService.routing_check` | 16 | - | unresolved | 2 |
| `backend/app/services/task_routing_service.py:catalog_entries` | 21 | - | external | 3 |
| `backend/app/services/task_routing_service.py:catalog_entries` | 21 | - | unresolved | 5 |
| `backend/app/services/task_routing_service.py:_routing_keys` | 30 | - | external | 1 |
| `backend/app/services/task_routing_service.py:resolve_routing` | 20 | - | unresolved | 7 |
> Omission summary shows 8 of 49 groups; 41 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 70; effect analysis evaluated: 47, partial: 5, unavailable: 18. Counts include steps omitted from the displayed trace.

Collector observations for 52 source steps with known totals: observed: 338, emitted: 327, omitted: 11. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `check_task_routing` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. check_task_routing"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. exc.detail"]
    s9["9. HTTPException"]
    s10["10. str"]
    s11["11. HTTPException"]
    s12["12. str"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail(data not statically known)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(404, detail=str(...))" .-> s11
    s2 -. "str(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `check_task_routing` | `task_id: int`, `db: DB`, `assignee_id: int \| None` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| check_task_routing | domain_result | 289 | `domain_result(...)` |
| domain_result | HTTPException | 71 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 71 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 76 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 76 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 79 | `HTTPException(422, detail=[...])` |
| domain_result | str | 79 | `str(exc)` |
| domain_result | HTTPException | 81 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 81 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 71 |
| unresolved_call | `domain_result` | `exc.detail` | 71 |
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 76 |
| unresolved_call | `domain_result` | `exc.detail` | 76 |
| external_call | `domain_result` | `HTTPException` | 79 |
| external_call | `domain_result` | `HTTPException` | 81 |
| step_limit | `check_task_routing` | `first 12 steps` | 0 |
| truncated_flow | `check_task_routing` | `depth limit` | 0 |

## Behavior

Read-only evaluation of a task's structured routing against an assignee and the project's review policy. It fills catalog facts into the routing, then reports issues as conflicts or warnings: a first rung that is not a model the assignee's agent runs, a reviewer who shares the assignee's profile or, under a different-publisher policy, a publisher with the assignee, first rung or a recorded contributor, a reviewer nobody can carry out, and unavailable catalog entries. When the routing is inconsistent it proposes a consistent replacement. Routing named only in free text is reported as such so it can be converted. Nothing is saved.

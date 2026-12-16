# check_task_routing

**Entry point:** `check_task_routing` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [config](../modules/config.md), [manual_provenance_service](../modules/manual_provenance_service.md), and 12 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [not_found](../modules/not_found.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [query_limits](../modules/query_limits.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_operating_teams](../modules/schemas_operating_teams.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_routing](../modules/task_routing.md)
- [task_routing_service](../modules/task_routing_service.md)
- [team_eligibility](../modules/team_eligibility.md)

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
    participant p8 as refuse_merged_profile
    participant p9 as resolve_project_team
    participant p10 as project_actors
    participant p11 as assignee_models
    participant p12 as _contributor_publishers
    participant p13 as _issues
    participant p14 as suggest_routing
    participant p15 as different_publisher_required
    participant p16 as get_settings
    participant p17 as _rung_from
    participant p18 as review_history
    participant p19 as teams_required
    participant p20 as _roster
    participant p21 as _attempt_history
    participant p22 as carried_contributors
    participant p23 as _ref
    participant p24 as _actors
    participant p25 as catalog_entries
    participant p26 as RoutingCheck
    participant p27 as _routing_keys
    participant p28 as RoutingIssue
    participant p29 as HTTPException
    participant p30 as self.tasks.get_by_id
    p0->>p1: TaskBriefService.routing_check
    p0->>p2: domain_result
    p0->>p3: TaskBriefService
    p1->>p4: resolve_routing
    p1->>p5: check_routing
    p1->>p6: stored_routing_invalid_check
    p5->>p7: project_policy
    p4->>p8: refuse_merged_profile
    p5->>p9: resolve_project_team
    p5->>p10: project_actors
    p5->>p11: assignee_models
    p5->>p12: _contributor_publishers
    p5->>p13: _issues
    p5->>p14: suggest_routing
    p7->>p15: different_publisher_required
    p10->>p16: get_settings
    p14->>p17: _rung_from
    p12->>p18: review_history
    p9->>p19: teams_required
    p9->>p20: _roster
    p18->>p21: _attempt_history
    p18->>p22: carried_contributors
    p20->>p23: _ref
    p20->>p24: _actors
    p4->>p25: catalog_entries
    p5->>p26: RoutingCheck
    p4->>p27: _routing_keys
    p6->>p28: RoutingIssue
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.tasks.get_by_id(task_id)
```

> Call sequence diagram shows 30 of 329 interactions; 299 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 73 (72 omitted); unresolved 1 of 165 (164 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 73 groups; 65 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 92; effect analysis evaluated: 60, partial: 5, unavailable: 27. Counts include steps omitted from the displayed trace.

Collector observations for 65 source steps with known totals: observed: 406, emitted: 395, omitted: 11. Unavailable totals are excluded.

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
| check_task_routing | domain_result | 307 | `domain_result(...)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 75 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 75 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 78 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 78 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 81 | `HTTPException(422, detail=[...])` |
| domain_result | str | 81 | `str(exc)` |
| domain_result | HTTPException | 83 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 83 | `str(exc)` |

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
| step_limit | `check_task_routing` | `first 12 steps` | 0 |
| truncated_flow | `check_task_routing` | `depth limit` | 0 |

## Behavior

Read-only evaluation of a task's structured routing against an assignee and the project's review policy. It fills catalog facts into the routing, then reports issues as conflicts or warnings: a first rung that is not a model the assignee's agent runs, a reviewer who shares the assignee's profile or, under a different-publisher policy, a publisher with the assignee, first rung or a recorded contributor, a reviewer nobody can carry out, and unavailable catalog entries. When the routing is inconsistent it proposes a consistent replacement. Routing named only in free text is reported as such so it can be converted. Nothing is saved.

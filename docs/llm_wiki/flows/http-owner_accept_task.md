# owner_accept_task

**Entry point:** `owner_accept_task` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [agent_readiness](../modules/agent_readiness.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [external_link_service](../modules/external_link_service.md), and 17 more

**Complete modules touched:**

- [agent_readiness](../modules/agent_readiness.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [identity_service](../modules/identity_service.md)
- [not_found](../modules/not_found.md)
- [owner_acceptance](../modules/owner_acceptance.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_external_link](../modules/schemas_external_link.md)
- [schemas_task](../modules/schemas_task.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [snapshot_service](../modules/snapshot_service.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as owner_accept_task
    participant p1 as TaskBriefService.owner_accept
    participant p2 as TaskService.task_to_response
    participant p3 as domain_result
    participant p4 as TaskBriefService
    participant p5 as TaskService
    participant p6 as require_owner_override
    participant p7 as TaskBriefService._owner_accept
    participant p8 as task_signals
    participant p9 as evaluate_agent_readiness
    participant p10 as ExternalLinkService.task_links_to_response
    participant p11 as working_today
    participant p12 as ExternalLinkService.link_to_response
    participant p13 as ExternalLinkService.legacy_task_link_response
    participant p14 as TaskBriefService._locked
    participant p15 as TaskBriefService.owner_acceptance_ground
    participant p16 as _add_criterion
    participant p17 as brief_definition_blockers
    participant p18 as current_link_observation
    participant p19 as different_publisher_required
    participant p20 as TaskBriefService._require_finished_leaf
    participant p21 as TaskBriefService._acting_contributed
    participant p22 as require_acceptable
    participant p23 as is_own_manual_work
    participant p24 as acting_reviewer_contributed
    participant p25 as pull_request_key
    participant p26 as current_command
    participant p27 as AuthorityError
    participant p28 as TaskAssignee
    participant p29 as HTTPException
    participant p30 as exc.detail
    p0->>p1: TaskBriefService.owner_accept
    p0->>p2: TaskService.task_to_response
    p0->>p3: domain_result
    p0->>p4: TaskBriefService
    p0->>p5: TaskService
    p1->>p6: require_owner_override
    p1->>p7: TaskBriefService._owner_accept
    p2->>p8: task_signals
    p2->>p9: evaluate_agent_readiness
    p2->>p10: ExternalLinkService.task_links_to_response
    p8->>p11: working_today
    p10->>p12: ExternalLinkService.link_to_response
    p10->>p13: ExternalLinkService.legacy_task_link_response
    p7->>p14: TaskBriefService._locked
    p7->>p15: TaskBriefService.owner_acceptance_ground
    p9->>p16: _add_criterion
    p9->>p17: brief_definition_blockers
    p12->>p18: current_link_observation
    p15->>p19: different_publisher_required
    p15->>p20: TaskBriefService._require_finished_leaf
    p15->>p21: TaskBriefService._acting_contributed
    p20->>p22: require_acceptable
    p20->>p23: is_own_manual_work
    p21->>p24: acting_reviewer_contributed
    p18->>p25: pull_request_key
    p2->>p26: current_command
    p1->>p27: AuthorityError
    p2->>p28: TaskAssignee
    p3-->>p29: HTTPException(409, detail=exc.detail(...))
    p3-->>p30: exc.detail
```

> Call sequence diagram shows 30 of 245 interactions; 215 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 68 (67 omitted); unresolved 1 of 91 (90 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 9 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 2 |
| `backend/app/authority.py:require_owner_override` | 17 | - | unresolved | 1 |
| `backend/app/authority.py:require_owner_override` | 17 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/task_brief_service.py:TaskBriefService.owner_accept` | 16 | - | unresolved | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService.owner_accept` | 16 | - | external | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService._owner_accept` | 24 | [backend/app/commands.py](../modules/commands.md) | internal | 1 |
| `backend/app/commands.py:current_command` | 25 | - | external | 2 |
> Omission summary shows 8 of 76 groups; 68 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 87; effect analysis evaluated: 65, partial: 0, unavailable: 22. Counts include steps omitted from the displayed trace.

Collector observations for 65 source steps with known totals: observed: 370, emitted: 370, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `owner_accept_task` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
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
    s1["1. owner_accept_task"]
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
| `owner_accept_task` | `task_id: int`, `data: OwnerAcceptanceWrite`, `db: DB` | - | - | `...` |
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
| owner_accept_task | domain_result | 360 | `domain_result(...)` |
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
| step_limit | `owner_accept_task` | `first 12 steps` | 0 |
| truncated_flow | `owner_accept_task` | `depth limit` | 0 |

## Behavior

This flow starts at `owner_accept_task` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

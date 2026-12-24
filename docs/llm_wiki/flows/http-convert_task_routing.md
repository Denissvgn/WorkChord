# convert_task_routing

**Entry point:** `convert_task_routing` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [config](../modules/config.md), and 22 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [identity_service](../modules/identity_service.md)
- [models_agent](../modules/models_agent.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [models_task_brief](../modules/models_task_brief.md)
- [mutation_versions](../modules/mutation_versions.md)
- [not_found](../modules/not_found.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [snapshot_service](../modules/snapshot_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_routing](../modules/task_routing.md)
- [task_routing_service](../modules/task_routing_service.md)
- [task_service](../modules/task_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as convert_task_routing
    participant p1 as TaskBriefService.routing_conversion
    participant p2 as domain_result
    participant p3 as TaskBriefService
    participant p4 as convert_text_routing
    participant p5 as command_transaction
    participant p6 as TaskBriefService._locked
    participant p7 as parse_text_routing
    participant p8 as process_reactivation_checks
    participant p9 as _remove_first
    participant p10 as DeliveryDependencyService.reconcile
    participant p11 as check_pending_prerequisites
    participant p12 as resolve_routing
    participant p13 as DiscussionService.enqueue
    participant p14 as check_routing
    participant p15 as TaskBriefService.apply_brief
    participant p16 as require_project
    participant p17 as project_policy
    participant p18 as ReactivationService.evaluate_waiting
    participant p19 as _refuse_open_prerequisites
    participant p20 as refuse_merged_profile
    participant p21 as resolve_project_team
    participant p22 as project_actors
    participant p23 as assignee_models
    participant p24 as DeliveryDependencyService.validate_cycles
    participant p25 as _contributor_publishers
    participant p26 as _rung_from
    participant p27 as DiscussionService.recipient_authorized
    participant p28 as _issues
    participant p29 as HTTPException
    participant p30 as self.tasks.get_by_id (backend/app/services/task…ervice.routing_conversion)
    p0->>p1: TaskBriefService.routing_conversion
    p0->>p2: domain_result
    p0->>p3: TaskBriefService
    p1->>p4: convert_text_routing
    p1->>p5: command_transaction
    p1->>p6: TaskBriefService._locked
    p4->>p7: parse_text_routing
    p5->>p8: process_reactivation_checks
    p4->>p9: _remove_first
    p5->>p10: DeliveryDependencyService.reconcile
    p5->>p11: check_pending_prerequisites
    p4->>p12: resolve_routing
    p5->>p13: DiscussionService.enqueue
    p4->>p14: check_routing
    p4->>p15: TaskBriefService.apply_brief
    p15->>p16: require_project
    p14->>p17: project_policy
    p8->>p18: ReactivationService.evaluate_waiting
    p11->>p19: _refuse_open_prerequisites
    p12->>p20: refuse_merged_profile
    p14->>p21: resolve_project_team
    p14->>p22: project_actors
    p14->>p23: assignee_models
    p10->>p24: DeliveryDependencyService.validate_cycles
    p14->>p25: _contributor_publishers
    p7->>p26: _rung_from
    p13->>p27: DiscussionService.recipient_authorized
    p14->>p28: _issues
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.tasks.get_by_id (backend/app/services/task…ervice.routing_conversion)(task_id)
```

> Call sequence diagram shows 30 of 819 interactions; 789 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 164 (163 omitted); unresolved 1 of 468 (467 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 3 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 9 |
| `backend/app/services/task_brief_service.py:TaskBriefService.routing_conversion` | 16 | - | external | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService.routing_conversion` | 16 | - | unresolved | 2 |
| `backend/app/services/task_routing_service.py:convert_text_routing` | 20 | - | external | 9 |
| `backend/app/services/task_routing_service.py:convert_text_routing` | 20 | - | unresolved | 10 |
| `backend/app/services/task_routing_service.py:convert_text_routing` | 20 | [backend/app/services/task_routing_service.py](../modules/task_routing_service.md) | internal | 2 |
| `backend/app/services/task_routing_service.py:catalog_entries` | 25 | - | external | 3 |
> Omission summary shows 8 of 173 groups; 165 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 188; effect analysis evaluated: 138, partial: 6, unavailable: 44. Counts include steps omitted from the displayed trace.

Collector observations for 144 source steps with known totals: observed: 784, emitted: 771, omitted: 13. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `convert_task_routing` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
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
    s1["1. convert_task_routing"]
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
| `convert_task_routing` | `task_id: int`, `data: RoutingConvert`, `db: DB` | - | - | `...` |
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
| convert_task_routing | domain_result | 319 | `domain_result(...)` |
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
| step_limit | `convert_task_routing` | `first 12 steps` | 0 |
| truncated_flow | `convert_task_routing` | `depth limit` | 0 |

## Behavior

Moves routing that a brief names in free text (first rung, escalation, reviewer) into the brief's structured routing. Without `apply` it returns a preview with the structure the conversion parsed and the sentences it would remove; an ambiguous model can be settled by supplying the routing to use. With `apply` it saves the structured routing through the brief with the caller's expected version and removes the replaced sentences, keeping them as audit-only source text. Removing sentences from the brief text is a substantive brief edit, so applying such a conversion can reset the task's progress; the response reports this as `resets_progress`. A brief with nothing to convert is reported as such and not changed.

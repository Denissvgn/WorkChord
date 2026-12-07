# record_closed_acceptance

**Entry point:** `record_closed_acceptance` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [agent_readiness](../modules/agent_readiness.md), [app_maintenance](../modules/app_maintenance.md), [authority](../modules/authority.md), [commands](../modules/commands.md), and 19 more

**Complete modules touched:**

- [agent_readiness](../modules/agent_readiness.md)
- [app_maintenance](../modules/app_maintenance.md)
- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [models_task_brief](../modules/models_task_brief.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_external_link](../modules/schemas_external_link.md)
- [schemas_task](../modules/schemas_task.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [snapshot_service](../modules/snapshot_service.md)
- [sql_semantics](../modules/sql_semantics.md)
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
    participant p0 as record_closed_acceptance
    participant p1 as TaskBriefService.record_closed_acceptance
    participant p2 as TaskService.task_to_response
    participant p3 as domain_result
    participant p4 as TaskBriefService
    participant p5 as TaskService
    participant p6 as TaskBriefService._record_closed_acceptance
    participant p7 as task_signals
    participant p8 as evaluate_agent_readiness
    participant p9 as ExternalLinkService.task_links_to_response
    participant p10 as TaskBriefService._locked
    participant p11 as working_today
    participant p12 as ExternalLinkService.link_to_response
    participant p13 as require_project
    participant p14 as ExternalLinkService.legacy_task_link_response
    participant p15 as _add_criterion
    participant p16 as require_acceptable
    participant p17 as acting_principal_id
    participant p18 as acting_reviewer_contributed
    participant p19 as different_publisher_required
    participant p20 as require_owner_override
    participant p21 as replaced_by
    participant p22 as current_link_observation
    participant p23 as get_settings
    participant p24 as local_work_profile
    participant p25 as carried_contributors
    participant p26 as reviewer_contributed
    participant p27 as require_identity_writes
    participant p28 as replacing
    participant p29 as HTTPException
    participant p30 as self.db.info.get (backend/app/services/task….record_closed_acceptance)
    p0->>p1: TaskBriefService.record_closed_acceptance
    p0->>p2: TaskService.task_to_response
    p0->>p3: domain_result
    p0->>p4: TaskBriefService
    p0->>p5: TaskService
    p1->>p6: TaskBriefService._record_closed_acceptance
    p2->>p7: task_signals
    p2->>p8: evaluate_agent_readiness
    p2->>p9: ExternalLinkService.task_links_to_response
    p6->>p10: TaskBriefService._locked
    p7->>p11: working_today
    p9->>p12: ExternalLinkService.link_to_response
    p6->>p13: require_project
    p9->>p14: ExternalLinkService.legacy_task_link_response
    p8->>p15: _add_criterion
    p6->>p16: require_acceptable
    p6->>p17: acting_principal_id
    p6->>p18: acting_reviewer_contributed
    p6->>p19: different_publisher_required
    p6->>p20: require_owner_override
    p16->>p21: replaced_by
    p12->>p22: current_link_observation
    p13->>p23: get_settings
    p17->>p24: local_work_profile
    p16->>p25: carried_contributors
    p18->>p26: reviewer_contributed
    p17->>p27: require_identity_writes
    p25->>p28: replacing
    p3-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.db.info.get (backend/app/services/task….record_closed_acceptance)('authority')
```

> Call sequence diagram shows 30 of 372 interactions; 342 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 109 (108 omitted); unresolved 1 of 150 (149 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 2 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 6 |
| `backend/app/services/task_brief_service.py:TaskBriefService.record_closed_acceptance` | 12 | [backend/app/services/task_brief_service.py](../modules/task_brief_service.md) | internal | 1 |
| `backend/app/services/task_brief_service.py:_accountable_review_override` | 14 | - | external | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService.record_closed_acceptance` | 12 | - | unresolved | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService.record_closed_acceptance` | 12 | - | external | 1 |
| `backend/app/services/task_brief_service.py:TaskBriefService._locked` | 19 | - | unresolved | 4 |
| `backend/app/services/task_brief_service.py:TaskBriefService._locked` | 19 | - | external | 1 |
> Omission summary shows 8 of 104 groups; 96 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 114; effect analysis evaluated: 84, partial: 0, unavailable: 30. Counts include steps omitted from the displayed trace.

Collector observations for 84 source steps with known totals: observed: 432, emitted: 432, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `record_closed_acceptance` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskBriefService.record_closed_acceptance` | `available` | `evaluated` | `available` | `5` | `5` | `0` |

```mermaid
flowchart LR
    s1["1. record_closed_acceptance"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. str (backend/app/routers/task_domain.py:domain_result)"]
    s9["9. HTTPException"]
    s10["10. str (backend/app/routers/task_domain.py:domain_result)"]
    s11["11. HTTPException"]
    s12["12. TaskBriefService.record_closed_acceptance"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(404, detail=str(...))" .-> s7
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s10
    s2 -. "HTTPException(404, detail='Task not found or inaccessible')" .-> s11
    s1 -->|"TaskBriefService.record_closed_acceptance(task_id, data)"| s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
    click s12 "../modules/task_brief_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `record_closed_acceptance` | `task_id: int`, `data: ClosedAcceptanceWrite`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `TaskBriefService.record_closed_acceptance` | `task_id: int`, `data: ClosedAcceptanceWrite` | - | `self.db.info[...]`, `self.db.info[...]` | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| record_closed_acceptance | domain_result | 314 | `domain_result(...)` |
| domain_result | HTTPException | 59 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 59 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 61 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 61 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 63 | `HTTPException(404, detail=str(...))` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 63 | `str(exc)` |
| domain_result | HTTPException | 65 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 65 | `str(exc)` |
| domain_result | HTTPException | 67 | `HTTPException(404, detail='Task not found or inaccessible')` |
| record_closed_acceptance | TaskBriefService.record_closed_acceptance | 314 | `TaskBriefService(db).record_closed_acceptance(task_id, data)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 59 |
| unresolved_call | `domain_result` | `exc.detail` | 59 |
| external_call | `domain_result` | `HTTPException` | 61 |
| unresolved_call | `domain_result` | `exc.detail` | 61 |
| external_call | `domain_result` | `HTTPException` | 63 |
| external_call | `domain_result` | `HTTPException` | 65 |
| external_call | `domain_result` | `HTTPException` | 67 |
| step_limit | `record_closed_acceptance` | `first 12 steps` | 0 |
| truncated_flow | `record_closed_acceptance` | `depth limit` | 0 |

## Behavior

Records an acceptance that was really given for work that is already closed, since closing is terminal and closed work without an acceptance record could otherwise never get one. It needs closed, uncanceled leaf work, the caller's expected version and matching brief and artifact revisions; agents are refused (an assigned verifier uses its verification command) and the admin key needs an explicit accountable override with a reason.

The same reviewer independence, publisher policy and accountable-override rules as an accepting review apply; under a different-publisher policy only an owner may decide. The status, dates and progress stay as they are. The task version advances, the acceptance principal and version are set, and a review record (`review` or `owner_override`) and a `closed_acceptance_recorded` timeline event name the principal, reason and evidence.

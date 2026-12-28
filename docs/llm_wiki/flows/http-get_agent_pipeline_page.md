# get_agent_pipeline_page

**Entry point:** `get_agent_pipeline_page` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_readiness](../modules/agent_readiness.md), [agent_routing_policy](../modules/agent_routing_policy.md), and 45 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_readiness](../modules/agent_readiness.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_rollout](../modules/agent_routing_rollout.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [execution_reconciliation](../modules/execution_reconciliation.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [identity_service](../modules/identity_service.md)
- [model_identity](../modules/model_identity.md)
- [models_delivery_dependency](../modules/models_delivery_dependency.md)
- [not_found](../modules/not_found.md)
- [pipeline_filters](../modules/pipeline_filters.md)
- [pipeline_read_service](../modules/pipeline_read_service.md)
- [planning_window_reconciliation](../modules/planning_window_reconciliation.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [query_limits](../modules/query_limits.md)
- [quota_coverage](../modules/quota_coverage.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [retained_planning_output](../modules/retained_planning_output.md)
- [retained_work](../modules/retained_work.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_task](../modules/schemas_task.md)
- [schemas_task_approval](../modules/schemas_task_approval.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [sql_semantics](../modules/sql_semantics.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_pipeline_page
    participant p1 as PipelineReadService.page
    participant p2 as PipelineReadService
    participant p3 as PipelineReadService._cursor_position
    participant p4 as PipelineReadService._eligible
    participant p5 as PipelineReadService._classify
    participant p6 as task_matches_pipeline_filters
    participant p7 as PipelineReadService._responses
    participant p8 as _planning_issue
    participant p9 as AgentWorkService.policy_ancestry
    participant p10 as AgentWorkService.latest_recovery_events
    participant p11 as AgentWorkService._start_blockers
    participant p12 as AgentWorkService.recovery_signal
    participant p13 as merge_hold
    participant p14 as evaluate_agent_readiness
    participant p15 as annotate
    participant p16 as window_authority_matches
    participant p17 as current_submission
    participant p18 as GitHubReconciliationService._pull_links
    participant p19 as waits_for
    participant p20 as AgentWorkService._rework_recovery
    participant p21 as recovery_attestation_hint
    participant p22 as _hold
    participant p23 as evaluate_delivery
    participant p24 as project_target_branches
    participant p25 as AgentWorkService._resolve_rework_mode
    participant p26 as _without_refused_catch_up
    participant p27 as _add_criterion
    participant p28 as AgentWorkService._supervised_handoff
    participant p29 as HTTPException
    participant p30 as sha256(…).hexdigest
    p0->>p1: PipelineReadService.page
    p0->>p2: PipelineReadService
    p1->>p3: PipelineReadService._cursor_position
    p1->>p4: PipelineReadService._eligible
    p1->>p5: PipelineReadService._classify
    p1->>p6: task_matches_pipeline_filters
    p1->>p7: PipelineReadService._responses
    p6->>p8: _planning_issue
    p5->>p9: AgentWorkService.policy_ancestry
    p5->>p10: AgentWorkService.latest_recovery_events
    p5->>p11: AgentWorkService._start_blockers
    p5->>p12: AgentWorkService.recovery_signal
    p7->>p13: merge_hold
    p5->>p14: evaluate_agent_readiness
    p7->>p15: annotate
    p11->>p16: window_authority_matches
    p13->>p17: current_submission
    p13->>p18: GitHubReconciliationService._pull_links
    p15->>p19: waits_for
    p12->>p20: AgentWorkService._rework_recovery
    p11->>p21: recovery_attestation_hint
    p13->>p22: _hold
    p13->>p23: evaluate_delivery
    p13->>p24: project_target_branches
    p11->>p25: AgentWorkService._resolve_rework_mode
    p13->>p26: _without_refused_catch_up
    p14->>p27: _add_criterion
    p11->>p28: AgentWorkService._supervised_handoff
    p0-->>p29: HTTPException(status_code=422, detail=str(...))
    p1-->>p30: sha256(…).hexdigest
```

> Call sequence diagram shows 30 of 1075 interactions; 1045 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 246 (245 omitted); unresolved 1 of 531 (530 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/pipeline_read_service.py:PipelineReadService.page` | 2 | - | external | 14 |
| `backend/app/services/pipeline_read_service.py:PipelineReadService.page` | 2 | - | unresolved | 30 |
| `backend/app/services/pipeline_read_service.py:PipelineReadService._cursor_position` | 7 | - | unresolved | 1 |
| `backend/app/services/pipeline_read_service.py:PipelineReadService._cursor_position` | 7 | - | external | 2 |
| `backend/app/services/pipeline_read_service.py:PipelineReadService._cursor_position` | 7 | [backend/app/services/pipeline_read_service.py](../modules/pipeline_read_service.md) | internal | 1 |
| `backend/app/services/pipeline_read_service.py:PipelineReadService._eligible` | 13 | - | unresolved | 6 |
| `backend/app/services/pipeline_read_service.py:PipelineReadService._eligible` | 13 | - | external | 1 |
| `backend/app/services/pipeline_read_service.py:PipelineReadService._eligible` | 13 | [backend/app/services/work_metrics.py](../modules/services_work_metrics.md) | internal | 1 |
> Omission summary shows 8 of 268 groups; 260 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 299; effect analysis evaluated: 254, partial: 11, unavailable: 34. Counts include steps omitted from the displayed trace.

Collector observations for 265 source steps with known totals: observed: 1737, emitted: 1625, omitted: 112. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_pipeline_page` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `PipelineReadService.page` | `available` | `evaluated` | `available` | `12` | `12` | `0` |
| `sha256(…).hexdigest` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `sha256` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `query.model_dump_json(…).encode` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `query.model_dump_json` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `PipelineReadService._cursor_position` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `query.cursor.split` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `int (backend/app/services/pipe…dService._cursor_position)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `int (backend/app/services/pipe…dService._cursor_position)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `InvalidPipelineCursor` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `self._eligible().options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_pipeline_page"]
    s2["2. PipelineReadService.page"]
    s3["3. sha256(…).hexdigest"]
    s4["4. sha256"]
    s5["5. query.model_dump_json(…).encode"]
    s6["6. query.model_dump_json"]
    s7["7. PipelineReadService._cursor_position"]
    s8["8. query.cursor.split"]
    s9["9. int (backend/app/services/pipe…dService._cursor_position)"]
    s10["10. int (backend/app/services/pipe…dService._cursor_position)"]
    s11["11. InvalidPipelineCursor"]
    s12["12. self._eligible().options"]
    s1 -->|"PipelineReadService.page(query)"| s2
    s2 -. "sha256(…).hexdigest(data not statically known)" .-> s3
    s2 -. "sha256(...)" .-> s4
    s2 -. "query.model_dump_json(…).encode(data not statically known)" .-> s5
    s2 -. "query.model_dump_json(exclude={...})" .-> s6
    s2 -->|"PipelineReadService._cursor_position(query, scope_digest)"| s7
    s7 -. "query.cursor.split(':')" .-> s8
    s7 -. "int (backend/app/services/pipe…dService._cursor_position)(priority)" .-> s9
    s7 -. "int (backend/app/services/pipe…dService._cursor_position)(task_id)" .-> s10
    s7 -->|"InvalidPipelineCursor('Invalid Pipeline cursor for this stage or scope')"| s11
    s2 -. "self._eligible().options(...)" .-> s12
    b0["mutation group_slugs.update"]
    s2 -. "mutation group_slugs.update" .-> b0
    b1["mutation agents.update"]
    s2 -. "mutation agents.update" .-> b1
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/pipeline_read_service.md"
    click s7 "../modules/pipeline_read_service.md"
    click s11 "../modules/pipeline_read_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_pipeline_page` | `query: Annotated[AgentPipelinePageQuery, Query()]`, `service: Annotated[AgentService, Depends(get_agent_service)]`, `_: Annotated[None, Depends(require_pipeline_read_access)]` | - | - | `...` |
| `PipelineReadService.page` | `query: AgentPipelinePageQuery` | `Task`, `Task`, `STAGES`, `STAGES`, `Task`, `SCAN_BATCH`, `STAGES` | `counts[...]` | `AgentPipelinePage(...)` |
| `sha256(…).hexdigest` | - | - | - | - |
| `sha256` | - | - | - | - |
| `query.model_dump_json(…).encode` | - | - | - | - |
| `query.model_dump_json` | - | - | - | - |
| `PipelineReadService._cursor_position` | `query: AgentPipelinePageQuery`, `digest: str` | - | - | `None`, `position` |
| `query.cursor.split` | - | - | - | - |
| `int (backend/app/services/pipe…dService._cursor_position)` | - | - | - | - |
| `int (backend/app/services/pipe…dService._cursor_position)` | - | - | - | - |
| `InvalidPipelineCursor` | - | - | - | - |
| `self._eligible().options` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_pipeline_page | PipelineReadService.page | 2350 | `PipelineReadService(service.db, service.task_service).page(query)` |
| PipelineReadService.page | sha256(…).hexdigest | 97 | `sha256(query.model_dump_json(exclude={'stage', 'limit', 'cursor'}).encode()).hexdigest(data not statically known)` |
| PipelineReadService.page | sha256 | 97 | `sha256(...)` |
| PipelineReadService.page | query.model_dump_json(…).encode | 97 | `query.model_dump_json(exclude={'stage', 'limit', 'cursor'}).encode(data not statically known)` |
| PipelineReadService.page | query.model_dump_json | 97 | `query.model_dump_json(exclude={...})` |
| PipelineReadService.page | PipelineReadService._cursor_position | 98 | `self._cursor_position(query, scope_digest)` |
| PipelineReadService._cursor_position | query.cursor.split | 170 | `query.cursor.split(':')` |
| PipelineReadService._cursor_position | int (backend/app/services/pipe…dService._cursor_position) | 171 | `int(priority)` |
| PipelineReadService._cursor_position | int (backend/app/services/pipe…dService._cursor_position) | 171 | `int(task_id)` |
| PipelineReadService._cursor_position | InvalidPipelineCursor | 176 | `InvalidPipelineCursor('Invalid Pipeline cursor for this stage or scope')` |
| PipelineReadService.page | self._eligible().options | 99 | `self._eligible().options(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `group_slugs.update` | `PipelineReadService.page` | 106 |
| mutation | `agents.update` | `PipelineReadService.page` | 136 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `PipelineReadService.page` | `sha256(query.model_dump_json(exclude={'stage', 'limit', 'cursor'}).encode()).hexdigest` | 97 |
| external_call | `PipelineReadService.page` | `sha256` | 97 |
| unresolved_call | `PipelineReadService.page` | `query.model_dump_json(exclude={'stage', 'limit', 'cursor'}).encode` | 97 |
| unresolved_call | `PipelineReadService.page` | `query.model_dump_json` | 97 |
| unresolved_call | `PipelineReadService._cursor_position` | `query.cursor.split` | 170 |
| unresolved_call | `PipelineReadService.page` | `self._eligible().options` | 99 |
| step_limit | `get_agent_pipeline_page` | `first 12 steps` | 0 |
| truncated_flow | `get_agent_pipeline_page` | `depth limit` | 0 |

## Behavior

This flow starts at `get_agent_pipeline_page` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

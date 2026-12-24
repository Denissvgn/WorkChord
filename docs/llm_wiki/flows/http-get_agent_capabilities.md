# get_agent_capabilities

**Entry point:** `get_agent_capabilities` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_contract](../modules/agent_contract.md), [agent_routing_rollout](../modules/agent_routing_rollout.md), [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), and 14 more

**Complete modules touched:**

- [agent_contract](../modules/agent_contract.md)
- [agent_routing_rollout](../modules/agent_routing_rollout.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [app_project_access](../modules/app_project_access.md)
- [config](../modules/config.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_workload](../modules/review_workload.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_pm](../modules/schemas_pm.md)
- [services_network_access](../modules/services_network_access.md)
- [task_domain_service](../modules/task_domain_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_capabilities
    participant p1 as AgentRoutingRolloutService.status
    participant p2 as AgentTeamSetupService.routing_readiness
    participant p3 as domain_capabilities
    participant p4 as actor_has_scope
    participant p5 as project_access_notice
    participant p6 as AgentRoutingRolloutService
    participant p7 as AgentTeamSetupService
    participant p8 as agent_contract_features
    participant p9 as get_settings
    participant p10 as AgentCapabilitiesResponse
    participant p11 as actor_scopes
    participant p12 as with_next_step
    participant p13 as AgentTeamSetupService.readiness_gate
    participant p14 as AgentTeamSetupService.membership_boundary
    participant p15 as next_step_for
    participant p16 as AgentTeamSetupService._whole_team_readiness
    participant p17 as AgentTeamSetupService._project_allows
    participant p18 as AgentRoutingTopologyReadiness.unavailable
    participant p19 as AgentRoutingTopologyReadiness.ready
    participant p20 as AgentRoutingTopologyReadiness.not_ready
    participant p21 as project_ownership
    participant p22 as AgentTeamSetupService._status_for_topology
    participant p23 as _iso_or_none
    participant p24 as workload_counts
    participant p25 as _member_contract_outdated
    participant p26 as AgentTeamSetupService._handoff
    participant p27 as preset_scopes_missing
    participant p28 as unconfirmed_privileged_scopes
    participant p29 as getattr
    participant p30 as (…).status
    p0->>p1: AgentRoutingRolloutService.status
    p0->>p2: AgentTeamSetupService.routing_readiness
    p0->>p3: domain_capabilities
    p0->>p4: actor_has_scope
    p0->>p5: project_access_notice
    p0->>p6: AgentRoutingRolloutService
    p0->>p7: AgentTeamSetupService
    p0->>p8: agent_contract_features
    p0->>p9: get_settings
    p0->>p10: AgentCapabilitiesResponse
    p0->>p11: actor_scopes
    p5->>p12: with_next_step
    p2->>p13: AgentTeamSetupService.readiness_gate
    p13->>p14: AgentTeamSetupService.membership_boundary
    p12->>p15: next_step_for
    p13->>p16: AgentTeamSetupService._whole_team_readiness
    p13->>p17: AgentTeamSetupService._project_allows
    p13->>p18: AgentRoutingTopologyReadiness.unavailable
    p16->>p19: AgentRoutingTopologyReadiness.ready
    p16->>p20: AgentRoutingTopologyReadiness.not_ready
    p14->>p21: project_ownership
    p14->>p22: AgentTeamSetupService._status_for_topology
    p14->>p23: _iso_or_none
    p22->>p24: workload_counts
    p22->>p25: _member_contract_outdated
    p22->>p26: AgentTeamSetupService._handoff
    p22->>p27: preset_scopes_missing
    p22->>p28: unconfirmed_privileged_scopes
    p0-->>p29: getattr(service, 'db', None)
    p0-->>p30: (…).status
```

> Call sequence diagram shows 30 of 327 interactions; 297 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 88 (87 omitted); unresolved 1 of 128 (127 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/agent_routing_rollout.py:AgentRoutingRolloutService.status` | 2 | [backend/app/services/agent_routing_rollout.py](../modules/agent_routing_rollout.md) | internal | 4 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.routing_readiness` | 8 | - | unresolved | 2 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.routing_readiness` | 8 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 11 | - | unresolved | 1 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 14 | - | unresolved | 6 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 14 | - | external | 10 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 14 | [backend/app/services/agent_team_setup_service.py](../modules/agent_team_setup_service.md) | internal | 3 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._topology` | 20 | - | unresolved | 16 |
> Omission summary shows 8 of 81 groups; 73 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 112; effect analysis evaluated: 84, partial: 1, unavailable: 27. Counts include steps omitted from the displayed trace.

Collector observations for 85 source steps with known totals: observed: 408, emitted: 393, omitted: 15. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_capabilities` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AgentRoutingRolloutService.status` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AgentRoutingRolloutMode` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AgentRoutingRolloutStatus` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AgentRoutingRolloutStatus` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AgentRoutingRolloutStatus` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AgentRoutingRolloutService` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `AgentTeamSetupService.routing_readiness` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `self.db.info.get (backend/app/services/agen…Service.routing_readiness)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `authority.allows (backend/app/services/agen…Service.routing_readiness)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_capabilities"]
    s2["2. AgentRoutingRolloutService.status"]
    s3["3. AgentRoutingRolloutMode"]
    s4["4. AgentRoutingRolloutStatus"]
    s5["5. AgentRoutingRolloutStatus"]
    s6["6. AgentRoutingRolloutStatus"]
    s7["7. AgentRoutingRolloutService"]
    s8["8. AgentTeamSetupService.routing_readiness"]
    s9["9. self.db.info.get (backend/app/services/agen…Service.routing_readiness)"]
    s10["10. authority.allows (backend/app/services/agen…Service.routing_readiness)"]
    s11["11. internal_authority"]
    s12["12. db.info.get"]
    s1 -->|"AgentRoutingRolloutService.status(data not statically known)"| s2
    s2 -->|"AgentRoutingRolloutMode(self.settings.model_aware_routing_mode)"| s3
    s2 -->|"AgentRoutingRolloutStatus(…)"| s4
    s2 -->|"AgentRoutingRolloutStatus(…)"| s5
    s2 -->|"AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=configured, feature_advertised=True, blocker_codes=(...), topology_readiness=readiness)"| s6
    s1 -->|"AgentRoutingRolloutService(data not statically known)"| s7
    s1 -->|"AgentTeamSetupService.routing_readiness(actor)"| s8
    s8 -. "self.db.info.get (backend/app/services/agen…Service.routing_readiness)('authority')" .-> s9
    s8 -. "authority.allows (backend/app/services/agen…Service.routing_readiness)(project_id)" .-> s10
    s8 -->|"internal_authority(self.db)"| s11
    s11 -. "db.info.get('authority_internal', False)" .-> s12
    b0["mutation features.extend"]
    s1 -. "mutation features.extend" .-> b0
    b1["mutation features.append"]
    s1 -. "mutation features.append" .-> b1
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/agent_routing_rollout.md"
    click s3 "../modules/agent_routing_rollout.md"
    click s4 "../modules/agent_routing_rollout.md"
    click s5 "../modules/agent_routing_rollout.md"
    click s6 "../modules/agent_routing_rollout.md"
    click s7 "../modules/agent_routing_rollout.md"
    click s8 "../modules/agent_team_setup_service.md"
    click s11 "../modules/app_authority.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_capabilities` | `request: Request`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentWorkService, Depends(get_agent_work_service)]`, `bundle_service: Annotated[AgentSkillBundleService, Depends(get_agent_skill_bundle_service)]` | `SkillBundleArtifactError` | `recommended_skills[...]` | `AgentCapabilitiesResponse(...)` |
| `AgentRoutingRolloutService.status` | - | `self.settings.model_aware_routing_mode`, `self.topology_readiness`, `AgentRoutingRolloutMode`, `AgentRoutingRolloutMode`, `AgentRoutingTopologyReadinessStatus`, `AgentRoutingRolloutMode` | - | `AgentRoutingRolloutStatus(...)`, `AgentRoutingRolloutStatus(...)`, `AgentRoutingRolloutStatus(...)` |
| `AgentRoutingRolloutMode` | - | - | - | - |
| `AgentRoutingRolloutStatus` | - | - | - | - |
| `AgentRoutingRolloutStatus` | - | - | - | - |
| `AgentRoutingRolloutStatus` | - | - | - | - |
| `AgentRoutingRolloutService` | `settings_override: Any \| None`, `topology_readiness: AgentRoutingTopologyReadiness \| None` | - | `self.settings`, `self.topology_readiness` | - |
| `AgentTeamSetupService.routing_readiness` | `actor: AgentActor`, `project_id: int \| None`, `observed_boundaries: dict[int, AgentTeamMembershipBoundary \| None] \| None` | `self.db` | - | `readiness`, `readiness` |
| `self.db.info.get (backend/app/services/agen…Service.routing_readiness)` | - | - | - | - |
| `authority.allows (backend/app/services/agen…Service.routing_readiness)` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_capabilities | AgentRoutingRolloutService.status | 772 | `AgentRoutingRolloutService().status(data not statically known)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutMode | 253 | `AgentRoutingRolloutMode(self.settings.model_aware_routing_mode)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutStatus | 258 | `AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=AgentRoutingRolloutMode.OFF, feature_advertised=False, blocker_codes=(...), topology_readiness=readiness)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutStatus | 266 | `AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=AgentRoutingRolloutMode.OFF, feature_advertised=False, blocker_codes=(...), topology_readiness=readiness)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutStatus | 273 | `AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=configured, feature_advertised=True, blocker_codes=(...), topology_readiness=readiness)` |
| get_agent_capabilities | AgentRoutingRolloutService | 772 | `AgentRoutingRolloutService(data not statically known)` |
| get_agent_capabilities | AgentTeamSetupService.routing_readiness | 774 | `AgentTeamSetupService(service.db).routing_readiness(actor)` |
| AgentTeamSetupService.routing_readiness | self.db.info.get (backend/app/services/agen…Service.routing_readiness) | 6454 | `self.db.info.get('authority')` |
| AgentTeamSetupService.routing_readiness | authority.allows (backend/app/services/agen…Service.routing_readiness) | 6457 | `authority.allows(project_id)` |
| AgentTeamSetupService.routing_readiness | internal_authority | 6460 | `internal_authority(self.db)` |
| internal_authority | db.info.get | 185 | `db.info.get('authority_internal', False)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `features.extend` | `get_agent_capabilities` | 790 |
| mutation | `features.append` | `get_agent_capabilities` | 807 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `AgentTeamSetupService.routing_readiness` | `self.db.info.get` | 6454 |
| unresolved_call | `AgentTeamSetupService.routing_readiness` | `authority.allows` | 6457 |
| unresolved_call | `internal_authority` | `db.info.get` | 185 |
| step_limit | `get_agent_capabilities` | `first 12 steps` | 0 |
| truncated_flow | `get_agent_capabilities` | `depth limit` | 0 |

## Behavior

This flow starts at `get_agent_capabilities` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

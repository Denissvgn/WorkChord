# get_agent_capabilities

**Entry point:** `get_agent_capabilities` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_contract](../modules/agent_contract.md), [agent_routing_rollout](../modules/agent_routing_rollout.md), [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), and 13 more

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
    participant p12 as AgentTeamSetupService.readiness_gate
    participant p13 as with_next_step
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
    participant p24 as _member_contract_outdated
    participant p25 as AgentTeamSetupService._handoff
    participant p26 as preset_scopes_missing
    participant p27 as unconfirmed_privileged_scopes
    participant p28 as stored_privileged_confirmations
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
    p2->>p12: AgentTeamSetupService.readiness_gate
    p5->>p13: with_next_step
    p12->>p14: AgentTeamSetupService.membership_boundary
    p13->>p15: next_step_for
    p12->>p16: AgentTeamSetupService._whole_team_readiness
    p12->>p17: AgentTeamSetupService._project_allows
    p12->>p18: AgentRoutingTopologyReadiness.unavailable
    p16->>p19: AgentRoutingTopologyReadiness.ready
    p16->>p20: AgentRoutingTopologyReadiness.not_ready
    p14->>p21: project_ownership
    p14->>p22: AgentTeamSetupService._status_for_topology
    p14->>p23: _iso_or_none
    p22->>p24: _member_contract_outdated
    p22->>p25: AgentTeamSetupService._handoff
    p22->>p26: preset_scopes_missing
    p22->>p27: unconfirmed_privileged_scopes
    p22->>p28: stored_privileged_confirmations
    p0-->>p29: getattr(service, 'db', None)
    p0-->>p30: (…).status
```

> Call sequence diagram shows 30 of 317 interactions; 287 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 87 (86 omitted); unresolved 1 of 123 (122 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/agent_routing_rollout.py:AgentRoutingRolloutService.status` | 2 | [backend/app/services/agent_routing_rollout.py](../modules/agent_routing_rollout.md) | internal | 4 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 10 | - | unresolved | 6 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 10 | - | external | 10 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 10 | [backend/app/services/agent_team_setup_service.py](../modules/agent_team_setup_service.md) | internal | 3 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._topology` | 16 | - | unresolved | 16 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._topology` | 16 | - | external | 5 |
| `backend/app/services/pm_ownership_service.py:project_ownership` | 38 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 39 | - | unresolved | 1 |
> Omission summary shows 8 of 75 groups; 67 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 108; effect analysis evaluated: 75, partial: 1, unavailable: 32. Counts include steps omitted from the displayed trace.

Collector observations for 76 source steps with known totals: observed: 353, emitted: 338, omitted: 15. Unavailable totals are excluded.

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
| `AgentRoutingRolloutService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AgentTeamSetupService.routing_readiness` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `AgentTeamSetupService.readiness_gate` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `AgentTeamSetupService.membership_boundary` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `self.db.execute (backend/app/services/agen…rvice.membership_boundary)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).join(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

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
    s9["9. AgentTeamSetupService.readiness_gate"]
    s10["10. AgentTeamSetupService.membership_boundary"]
    s11["11. self.db.execute (backend/app/services/agen…rvice.membership_boundary)"]
    s12["12. select(…).join(…).where"]
    s1 -->|"AgentRoutingRolloutService.status(data not statically known)"| s2
    s2 -->|"AgentRoutingRolloutMode(self.settings.model_aware_routing_mode)"| s3
    s2 -->|"AgentRoutingRolloutStatus(…)"| s4
    s2 -->|"AgentRoutingRolloutStatus(…)"| s5
    s2 -->|"AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=configured, feature_advertised=True, blocker_codes=(...), topology_readiness=readiness)"| s6
    s1 -->|"AgentRoutingRolloutService(data not statically known)"| s7
    s1 -->|"AgentTeamSetupService.routing_readiness(actor)"| s8
    s8 -->|"AgentTeamSetupService.readiness_gate(actor, project_id=project_id, observed_boundaries=observed_boundaries)"| s9
    s9 -->|"AgentTeamSetupService.membership_boundary(principal.id, project_id=project_id)"| s10
    s10 -. "self.db.execute (backend/app/services/agen…rvice.membership_boundary)(...)" .-> s11
    s10 -. "select(…).join(…).where(..., ...)" .-> s12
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
    click s9 "../modules/agent_team_setup_service.md"
    click s10 "../modules/agent_team_setup_service.md"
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
| `AgentRoutingRolloutService` | - | - | - | - |
| `AgentTeamSetupService.routing_readiness` | `actor: AgentActor`, `project_id: int \| None`, `observed_boundaries: dict[int, AgentTeamMembershipBoundary \| None] \| None` | - | - | `readiness` |
| `AgentTeamSetupService.readiness_gate` | `principal: AgentActor`, `verifier_actor_id: int \| None`, `project_id: int \| None`, `action: str`, `observed_boundaries: dict[int, AgentTeamMembershipBoundary \| None] \| None` | `CALLER_PRESENCE_BLOCKERS`, `AgentTeamMemberLifecycle` | `observed_boundaries[...]` | `(...)`, `(...)`, `(...)`, `(...)`, `(...)`, `(...)`, `(...)` |
| `AgentTeamSetupService.membership_boundary` | `actor_id: int`, `project_id: int \| None` | `AgentTeamTopologyMember`, `AgentTeamTopology`, `self.db` | - | `None`, `None`, `AgentTeamMembershipBoundary(...)` |
| `self.db.execute (backend/app/services/agen…rvice.membership_boundary)` | - | - | - | - |
| `select(…).join(…).where` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_capabilities | AgentRoutingRolloutService.status | 730 | `AgentRoutingRolloutService().status(data not statically known)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutMode | 253 | `AgentRoutingRolloutMode(self.settings.model_aware_routing_mode)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutStatus | 258 | `AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=AgentRoutingRolloutMode.OFF, feature_advertised=False, blocker_codes=(...), topology_readiness=readiness)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutStatus | 266 | `AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=AgentRoutingRolloutMode.OFF, feature_advertised=False, blocker_codes=(...), topology_readiness=readiness)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutStatus | 273 | `AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=configured, feature_advertised=True, blocker_codes=(...), topology_readiness=readiness)` |
| get_agent_capabilities | AgentRoutingRolloutService | 730 | `AgentRoutingRolloutService(data not statically known)` |
| get_agent_capabilities | AgentTeamSetupService.routing_readiness | 732 | `AgentTeamSetupService(service.db).routing_readiness(actor)` |
| AgentTeamSetupService.routing_readiness | AgentTeamSetupService.readiness_gate | 6353 | `self.readiness_gate(actor, project_id=project_id, observed_boundaries=observed_boundaries)` |
| AgentTeamSetupService.readiness_gate | AgentTeamSetupService.membership_boundary | 6292 | `self.membership_boundary(principal.id, project_id=project_id)` |
| AgentTeamSetupService.membership_boundary | self.db.execute (backend/app/services/agen…rvice.membership_boundary) | 6146 | `self.db.execute(...)` |
| AgentTeamSetupService.membership_boundary | select(…).join(…).where | 6147 | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id).where(..., ...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `features.extend` | `get_agent_capabilities` | 748 |
| mutation | `features.append` | `get_agent_capabilities` | 765 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `self.db.execute` | 6146 |
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id).where` | 6147 |
| step_limit | `get_agent_capabilities` | `first 12 steps` | 0 |
| truncated_flow | `get_agent_capabilities` | `depth limit` | 0 |

## Behavior

This flow starts at `get_agent_capabilities` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

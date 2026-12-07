# get_agent_capabilities

**Entry point:** `get_agent_capabilities` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_contract](../modules/agent_contract.md), [agent_routing_rollout](../modules/agent_routing_rollout.md), [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), and 8 more

**Complete modules touched:**

- [agent_contract](../modules/agent_contract.md)
- [agent_routing_rollout](../modules/agent_routing_rollout.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [authority](../modules/authority.md)
- [config](../modules/config.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_agent](../modules/schemas_agent.md)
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
    participant p5 as AgentRoutingRolloutService
    participant p6 as AgentTeamSetupService
    participant p7 as agent_contract_features
    participant p8 as get_settings
    participant p9 as AgentCapabilitiesResponse
    participant p10 as actor_scopes
    participant p11 as AgentTeamSetupService.readiness_gate
    participant p12 as AgentTeamSetupService.membership_boundary
    participant p13 as AgentTeamSetupService._whole_team_readiness
    participant p14 as AgentTeamSetupService._project_allows
    participant p15 as AgentRoutingTopologyReadiness.unavailable
    participant p16 as AgentRoutingTopologyReadiness.ready
    participant p17 as AgentRoutingTopologyReadiness.not_ready
    participant p18 as AgentTeamSetupService._status_for_topology
    participant p19 as _iso_or_none
    participant p20 as _member_contract_outdated
    participant p21 as AgentTeamSetupService._handoff
    participant p22 as preset_scopes_held
    participant p23 as AgentTeamSetupService._runtime_identity_status
    participant p24 as _canonical_json
    participant p25 as AgentRoutingRolloutMode
    participant p26 as internal_authority
    participant p27 as AgentRoutingRolloutStatus
    participant p28 as readiness_refusal_context
    participant p29 as getattr
    participant p30 as (…).status
    p0->>p1: AgentRoutingRolloutService.status
    p0->>p2: AgentTeamSetupService.routing_readiness
    p0->>p3: domain_capabilities
    p0->>p4: actor_has_scope
    p0->>p5: AgentRoutingRolloutService
    p0->>p6: AgentTeamSetupService
    p0->>p7: agent_contract_features
    p0->>p8: get_settings
    p0->>p9: AgentCapabilitiesResponse
    p0->>p10: actor_scopes
    p2->>p11: AgentTeamSetupService.readiness_gate
    p11->>p12: AgentTeamSetupService.membership_boundary
    p11->>p13: AgentTeamSetupService._whole_team_readiness
    p11->>p14: AgentTeamSetupService._project_allows
    p11->>p15: AgentRoutingTopologyReadiness.unavailable
    p13->>p16: AgentRoutingTopologyReadiness.ready
    p13->>p17: AgentRoutingTopologyReadiness.not_ready
    p12->>p18: AgentTeamSetupService._status_for_topology
    p12->>p19: _iso_or_none
    p18->>p20: _member_contract_outdated
    p18->>p21: AgentTeamSetupService._handoff
    p18->>p22: preset_scopes_held
    p18->>p23: AgentTeamSetupService._runtime_identity_status
    p18->>p24: _canonical_json
    p1->>p25: AgentRoutingRolloutMode
    p3->>p26: internal_authority
    p1->>p27: AgentRoutingRolloutStatus
    p11->>p28: readiness_refusal_context
    p0-->>p29: getattr(service, 'db', None)
    p0-->>p30: (…).status
```

> Call sequence diagram shows 30 of 264 interactions; 234 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 74 (73 omitted); unresolved 1 of 106 (105 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/agent_routing_rollout.py:AgentRoutingRolloutService.status` | 2 | [backend/app/services/agent_routing_rollout.py](../modules/agent_routing_rollout.md) | internal | 2 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 10 | - | unresolved | 4 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 10 | - | external | 9 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 10 | [backend/app/services/agent_team_setup_service.py](../modules/agent_team_setup_service.md) | internal | 3 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._topology` | 16 | - | unresolved | 16 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._topology` | 16 | - | external | 5 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._status_for_topology` | 38 | [backend/app/schemas/agent_team_setup.py](../modules/agent_team_setup.md) | internal | 12 |
| `backend/app/schemas/agent_team_setup.py:load_stored_agent_team_master` | 39 | - | unresolved | 1 |
> Omission summary shows 8 of 53 groups; 45 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 85; effect analysis evaluated: 56, partial: 1, unavailable: 28. Counts include steps omitted from the displayed trace.

Collector observations for 57 source steps with known totals: observed: 266, emitted: 252, omitted: 14. Unavailable totals are excluded.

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
| `AgentTeamSetupService.routing_readiness` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `AgentTeamSetupService.readiness_gate` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `AgentTeamSetupService.membership_boundary` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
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
    s8 -->|"AgentTeamSetupService.readiness_gate(actor, observed_boundaries=observed_boundaries)"| s9
    s9 -->|"AgentTeamSetupService.membership_boundary(principal.id)"| s10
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
| `AgentTeamSetupService.routing_readiness` | `actor: AgentActor`, `observed_boundaries: dict[int, AgentTeamMembershipBoundary \| None] \| None` | - | - | `readiness` |
| `AgentTeamSetupService.readiness_gate` | `principal: AgentActor`, `verifier_actor_id: int \| None`, `project_id: int \| None`, `action: str`, `observed_boundaries: dict[int, AgentTeamMembershipBoundary \| None] \| None` | `CALLER_PRESENCE_BLOCKERS`, `AgentTeamMemberLifecycle` | `observed_boundaries[...]` | `(...)`, `(...)`, `(...)`, `(...)`, `(...)`, `(...)`, `(...)` |
| `AgentTeamSetupService.membership_boundary` | `actor_id: int` | `AgentTeamTopologyMember`, `AgentTeamTopology` | - | `None`, `None`, `AgentTeamMembershipBoundary(...)` |
| `self.db.execute (backend/app/services/agen…rvice.membership_boundary)` | - | - | - | - |
| `select(…).join(…).where` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_capabilities | AgentRoutingRolloutService.status | 490 | `AgentRoutingRolloutService().status(data not statically known)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutMode | 253 | `AgentRoutingRolloutMode(self.settings.model_aware_routing_mode)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutStatus | 258 | `AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=AgentRoutingRolloutMode.OFF, feature_advertised=False, blocker_codes=(...), topology_readiness=readiness)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutStatus | 266 | `AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=AgentRoutingRolloutMode.OFF, feature_advertised=False, blocker_codes=(...), topology_readiness=readiness)` |
| AgentRoutingRolloutService.status | AgentRoutingRolloutStatus | 273 | `AgentRoutingRolloutStatus(configured_mode=configured, effective_mode=configured, feature_advertised=True, blocker_codes=(...), topology_readiness=readiness)` |
| get_agent_capabilities | AgentRoutingRolloutService | 490 | `AgentRoutingRolloutService(data not statically known)` |
| get_agent_capabilities | AgentTeamSetupService.routing_readiness | 492 | `AgentTeamSetupService(service.db).routing_readiness(actor)` |
| AgentTeamSetupService.routing_readiness | AgentTeamSetupService.readiness_gate | 4639 | `self.readiness_gate(actor, observed_boundaries=observed_boundaries)` |
| AgentTeamSetupService.readiness_gate | AgentTeamSetupService.membership_boundary | 4579 | `self.membership_boundary(principal.id)` |
| AgentTeamSetupService.membership_boundary | self.db.execute (backend/app/services/agen…rvice.membership_boundary) | 4445 | `self.db.execute(...)` |
| AgentTeamSetupService.membership_boundary | select(…).join(…).where | 4446 | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id).where(..., ...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `features.extend` | `get_agent_capabilities` | 508 |
| mutation | `features.append` | `get_agent_capabilities` | 525 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `self.db.execute` | 4445 |
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id).where` | 4446 |
| step_limit | `get_agent_capabilities` | `first 12 steps` | 0 |
| truncated_flow | `get_agent_capabilities` | `depth limit` | 0 |

## Behavior

This flow starts at `get_agent_capabilities` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

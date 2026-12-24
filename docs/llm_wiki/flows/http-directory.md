# directory

**Entry point:** `directory` (`http`)
**Source:** [routers_operating_teams](../modules/routers_operating_teams.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), and 10 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [review_workload](../modules/review_workload.md)
- [routers_operating_teams](../modules/routers_operating_teams.md)
- [schemas_operating_teams](../modules/schemas_operating_teams.md)
- [schemas_pm](../modules/schemas_pm.md)
- [services_network_access](../modules/services_network_access.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as directory
    participant p1 as actor_directory
    participant p2 as _visibility
    participant p3 as _actors
    participant p4 as teams_required
    participant p5 as AgentTeamSetupService.membership_boundary
    participant p6 as project_ownership
    participant p7 as AgentTeamSetupService._status_for_topology
    participant p8 as _iso_or_none
    participant p9 as workload_counts
    participant p10 as _member_contract_outdated
    participant p11 as AgentTeamSetupService._handoff
    participant p12 as preset_scopes_missing
    participant p13 as unconfirmed_privileged_scopes
    participant p14 as stored_privileged_confirmations
    participant p15 as AgentTeamSetupService._runtime_identity_status
    participant p16 as PMHarnessService.status_for_member
    participant p17 as _canonical_json
    participant p18 as ActorRef
    participant p19 as ActorDirectory
    participant p20 as internal_authority
    participant p21 as AgentTeamSetupService
    participant p22 as _blocked
    participant p23 as DirectoryActor
    participant p24 as AgentTeamSetupService._topology
    participant p25 as load_stored_agent_team_master
    participant p26 as AgentTeamMembershipBoundary
    participant p27 as AgentTeamSetupConflictError
    participant p28 as as_utc
    participant p29 as ValueError
    participant p30 as select(…).where (backend/app/services/oper…ams.py:actor_directory, 3)
    p0->>p1: actor_directory
    p1->>p2: _visibility
    p1->>p3: _actors
    p1->>p4: teams_required
    p2->>p5: AgentTeamSetupService.membership_boundary
    p5->>p6: project_ownership
    p5->>p7: AgentTeamSetupService._status_for_topology
    p5->>p8: _iso_or_none
    p7->>p9: workload_counts
    p7->>p10: _member_contract_outdated
    p7->>p11: AgentTeamSetupService._handoff
    p7->>p12: preset_scopes_missing
    p7->>p13: unconfirmed_privileged_scopes
    p7->>p14: stored_privileged_confirmations
    p7->>p15: AgentTeamSetupService._runtime_identity_status
    p7->>p16: PMHarnessService.status_for_member
    p7->>p17: _canonical_json
    p1->>p18: ActorRef
    p1->>p19: ActorDirectory
    p4->>p20: internal_authority
    p2->>p21: AgentTeamSetupService
    p3->>p22: _blocked
    p3->>p23: DirectoryActor
    p5->>p24: AgentTeamSetupService._topology
    p5->>p25: load_stored_agent_team_master
    p5->>p26: AgentTeamMembershipBoundary
    p7->>p27: AgentTeamSetupConflictError
    p8->>p28: as_utc
    p1-->>p29: ValueError('Choose a nonnegative offset and a limit from 1 to 100.')
    p1-->>p30: select(…).where (backend/app/services/oper…ams.py:actor_directory, 3)(...)
```

> Call sequence diagram shows 30 of 336 interactions; 306 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 101 (100 omitted); unresolved 1 of 161 (160 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/operating_teams.py:_visibility` | 4 | - | unresolved | 2 |
| `backend/app/services/operating_teams.py:_visibility` | 4 | - | external | 3 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 8 | - | unresolved | 6 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 8 | - | external | 10 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._topology` | 14 | - | unresolved | 16 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._topology` | 14 | - | external | 5 |
| `backend/app/services/pm_ownership_service.py:project_ownership` | 36 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 37 | - | unresolved | 1 |
> Omission summary shows 8 of 58 groups; 50 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 75; effect analysis evaluated: 53, partial: 1, unavailable: 21. Counts include steps omitted from the displayed trace.

Collector observations for 54 source steps with known totals: observed: 278, emitted: 263, omitted: 15. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `directory` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `actor_directory` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `ValueError` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_visibility` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `db.info.get (backend/app/services/operating_teams.py:_visibility)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `authority.scopes.intersection` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `frozenset (backend/app/services/operating_teams.py:_visibility)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentTeamSetupService.membership_boundary` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `self.db.execute (backend/app/services/agen…rvice.membership_boundary)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).join(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).join` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/agen…rvice.membership_boundary)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. directory"]
    s2["2. actor_directory"]
    s3["3. ValueError"]
    s4["4. _visibility"]
    s5["5. db.info.get (backend/app/services/operating_teams.py:_visibility)"]
    s6["6. authority.scopes.intersection"]
    s7["7. frozenset (backend/app/services/operating_teams.py:_visibility)"]
    s8["8. AgentTeamSetupService.membership_boundary"]
    s9["9. self.db.execute (backend/app/services/agen…rvice.membership_boundary)"]
    s10["10. select(…).join(…).where"]
    s11["11. select(…).join"]
    s12["12. select (backend/app/services/agen…rvice.membership_boundary)"]
    s1 -->|"actor_directory(db, offset=offset, limit=limit, q=q, team_id=team_id)"| s2
    s2 -. "ValueError('Choose a nonnegative offset and a limit from 1 to 100.')" .-> s3
    s2 -->|"_visibility(db)"| s4
    s4 -. "db.info.get (backend/app/services/operating_teams.py:_visibility)('authority')" .-> s5
    s4 -. "authority.scopes.intersection({...})" .-> s6
    s4 -. "frozenset (backend/app/services/operating_teams.py:_visibility)(data not statically known)" .-> s7
    s4 -->|"AgentTeamSetupService.membership_boundary(authority.actor_id)"| s8
    s8 -. "self.db.execute (backend/app/services/agen…rvice.membership_boundary)(...)" .-> s9
    s8 -. "select(…).join(…).where(..., ...)" .-> s10
    s8 -. "select(…).join(AgentTeamTopologyMember, ...)" .-> s11
    s8 -. "select (backend/app/services/agen…rvice.membership_boundary)(AgentTeamTopology.topology_key)" .-> s12
    click s1 "../modules/routers_operating_teams.md"
    click s2 "../modules/services_operating_teams.md"
    click s4 "../modules/services_operating_teams.md"
    click s8 "../modules/agent_team_setup_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `directory` | `db: Session`, `offset: int`, `limit: int`, `q: str \| None`, `team_id: int \| None` | - | - | `...` |
| `actor_directory` | `db`, `offset`, `limit`, `q`, `team_id` | `Profile`, `AgentActor`, `Profile`, `AgentActor`, `Member`, `Member`, `Profile` | - | `ActorDirectory(...)` |
| `ValueError` | - | - | - | - |
| `_visibility` | `db` | - | - | `(...)`, `(...)`, `(...)`, `(...)` |
| `db.info.get (backend/app/services/operating_teams.py:_visibility)` | - | - | - | - |
| `authority.scopes.intersection` | - | - | - | - |
| `frozenset (backend/app/services/operating_teams.py:_visibility)` | - | - | - | - |
| `AgentTeamSetupService.membership_boundary` | `actor_id: int`, `project_id: int \| None` | `AgentTeamTopologyMember`, `AgentTeamTopology`, `self.db` | - | `None`, `None`, `AgentTeamMembershipBoundary(...)` |
| `self.db.execute (backend/app/services/agen…rvice.membership_boundary)` | - | - | - | - |
| `select(…).join(…).where` | - | - | - | - |
| `select(…).join` | - | - | - | - |
| `select (backend/app/services/agen…rvice.membership_boundary)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| directory | actor_directory | 23 | `actor_directory(db, offset=offset, limit=limit, q=q, team_id=team_id)` |
| actor_directory | ValueError | 142 | `ValueError('Choose a nonnegative offset and a limit from 1 to 100.')` |
| actor_directory | _visibility | 143 | `_visibility(db)` |
| _visibility | db.info.get (backend/app/services/operating_teams.py:_visibility) | 66 | `db.info.get('authority')` |
| _visibility | authority.scopes.intersection | 69 | `authority.scopes.intersection({...})` |
| _visibility | frozenset (backend/app/services/operating_teams.py:_visibility) | 70 | `frozenset(data not statically known)` |
| _visibility | AgentTeamSetupService.membership_boundary | 72 | `AgentTeamSetupService(db).membership_boundary(authority.actor_id)` |
| AgentTeamSetupService.membership_boundary | self.db.execute (backend/app/services/agen…rvice.membership_boundary) | 6239 | `self.db.execute(...)` |
| AgentTeamSetupService.membership_boundary | select(…).join(…).where | 6240 | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id).where(..., ...)` |
| AgentTeamSetupService.membership_boundary | select(…).join | 6240 | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, ...)` |
| AgentTeamSetupService.membership_boundary | select (backend/app/services/agen…rvice.membership_boundary) | 6240 | `select(AgentTeamTopology.topology_key)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `actor_directory` | `ValueError` | 142 |
| unresolved_call | `_visibility` | `db.info.get` | 66 |
| unresolved_call | `_visibility` | `authority.scopes.intersection` | 69 |
| external_call | `_visibility` | `frozenset` | 70 |
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `self.db.execute` | 6239 |
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id).where` | 6240 |
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `select(AgentTeamTopology.topology_key).join` | 6240 |
| external_call | `AgentTeamSetupService.membership_boundary` | `select` | 6240 |
| step_limit | `directory` | `first 12 steps` | 0 |
| truncated_flow | `directory` | `depth limit` | 0 |

## Behavior

This flow starts at `directory` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

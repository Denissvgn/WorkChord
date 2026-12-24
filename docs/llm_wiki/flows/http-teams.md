# teams

**Entry point:** `teams` (`http`)
**Source:** [routers_operating_teams](../modules/routers_operating_teams.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), [agent_team_setup_service](../modules/agent_team_setup_service.md), and 11 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [query_limits](../modules/query_limits.md)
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
    participant p0 as teams
    participant p1 as list_teams
    participant p2 as _visibility
    participant p3 as _ref
    participant p4 as AgentTeamSetupService.membership_boundary
    participant p5 as project_ownership
    participant p6 as AgentTeamSetupService._status_for_topology
    participant p7 as _iso_or_none
    participant p8 as workload_counts
    participant p9 as _member_contract_outdated
    participant p10 as AgentTeamSetupService._handoff
    participant p11 as preset_scopes_missing
    participant p12 as unconfirmed_privileged_scopes
    participant p13 as stored_privileged_confirmations
    participant p14 as AgentTeamSetupService._runtime_identity_status
    participant p15 as PMHarnessService.status_for_member
    participant p16 as _canonical_json
    participant p17 as CollectionLimitExceededError
    participant p18 as OperatingTeamResponse
    participant p19 as ActorRef
    participant p20 as AgentTeamSetupService
    participant p21 as AgentTeamSetupService._topology
    participant p22 as load_stored_agent_team_master
    participant p23 as AgentTeamMembershipBoundary
    participant p24 as internal_authority
    participant p25 as AgentTeamSetupConflictError
    participant p26 as as_utc
    participant p27 as utc_now
    participant p28 as PMOwnership
    participant p29 as select (backend/app/services/operating_teams.py:list_teams)
    participant p30 as (…).all (backend/app/services/operating_teams.py:list_teams)
    p0->>p1: list_teams
    p1->>p2: _visibility
    p1->>p3: _ref
    p2->>p4: AgentTeamSetupService.membership_boundary
    p4->>p5: project_ownership
    p4->>p6: AgentTeamSetupService._status_for_topology
    p4->>p7: _iso_or_none
    p6->>p8: workload_counts
    p6->>p9: _member_contract_outdated
    p6->>p10: AgentTeamSetupService._handoff
    p6->>p11: preset_scopes_missing
    p6->>p12: unconfirmed_privileged_scopes
    p6->>p13: stored_privileged_confirmations
    p6->>p14: AgentTeamSetupService._runtime_identity_status
    p6->>p15: PMHarnessService.status_for_member
    p6->>p16: _canonical_json
    p1->>p17: CollectionLimitExceededError
    p1->>p18: OperatingTeamResponse
    p3->>p19: ActorRef
    p2->>p20: AgentTeamSetupService
    p4->>p21: AgentTeamSetupService._topology
    p4->>p22: load_stored_agent_team_master
    p4->>p23: AgentTeamMembershipBoundary
    p5->>p24: internal_authority
    p6->>p25: AgentTeamSetupConflictError
    p7->>p26: as_utc
    p6->>p27: utc_now
    p5->>p28: PMOwnership
    p1-->>p29: select (backend/app/services/operating_teams.py:list_teams)(OperatingTeam)
    p1-->>p30: (…).all (backend/app/services/operating_teams.py:list_teams)
```

> Call sequence diagram shows 30 of 281 interactions; 251 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 87 (86 omitted); unresolved 1 of 122 (121 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/operating_teams.py:_visibility` | 3 | - | unresolved | 2 |
| `backend/app/services/operating_teams.py:_visibility` | 3 | - | external | 3 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 7 | - | unresolved | 6 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService.membership_boundary` | 7 | - | external | 10 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._topology` | 13 | - | unresolved | 16 |
| `backend/app/services/agent_team_setup_service.py:AgentTeamSetupService._topology` | 13 | - | external | 5 |
| `backend/app/authority.py:internal_authority` | 36 | - | unresolved | 1 |
| `backend/app/services/pm_ownership_service.py:project_ownership` | 35 | - | unresolved | 4 |
> Omission summary shows 8 of 53 groups; 45 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 73; effect analysis evaluated: 50, partial: 1, unavailable: 22. Counts include steps omitted from the displayed trace.

Collector observations for 51 source steps with known totals: observed: 247, emitted: 232, omitted: 15. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `teams` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `list_teams` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `_visibility` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `db.info.get (backend/app/services/operating_teams.py:_visibility)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `authority.scopes.intersection` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `frozenset (backend/app/services/operating_teams.py:_visibility)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentTeamSetupService.membership_boundary` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `self.db.execute (backend/app/services/agen…rvice.membership_boundary)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).join(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).join` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/agen…rvice.membership_boundary)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `result.scalar_one_or_none (backend/app/services/agen…rvice.membership_boundary)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. teams"]
    s2["2. list_teams"]
    s3["3. _visibility"]
    s4["4. db.info.get (backend/app/services/operating_teams.py:_visibility)"]
    s5["5. authority.scopes.intersection"]
    s6["6. frozenset (backend/app/services/operating_teams.py:_visibility)"]
    s7["7. AgentTeamSetupService.membership_boundary"]
    s8["8. self.db.execute (backend/app/services/agen…rvice.membership_boundary)"]
    s9["9. select(…).join(…).where"]
    s10["10. select(…).join"]
    s11["11. select (backend/app/services/agen…rvice.membership_boundary)"]
    s12["12. result.scalar_one_or_none (backend/app/services/agen…rvice.membership_boundary)"]
    s1 -->|"list_teams(db)"| s2
    s2 -->|"_visibility(db)"| s3
    s3 -. "db.info.get (backend/app/services/operating_teams.py:_visibility)('authority')" .-> s4
    s3 -. "authority.scopes.intersection({...})" .-> s5
    s3 -. "frozenset (backend/app/services/operating_teams.py:_visibility)(data not statically known)" .-> s6
    s3 -->|"AgentTeamSetupService.membership_boundary(authority.actor_id)"| s7
    s7 -. "self.db.execute (backend/app/services/agen…rvice.membership_boundary)(...)" .-> s8
    s7 -. "select(…).join(…).where(..., ...)" .-> s9
    s7 -. "select(…).join(AgentTeamTopologyMember, ...)" .-> s10
    s7 -. "select (backend/app/services/agen…rvice.membership_boundary)(AgentTeamTopology.topology_key)" .-> s11
    s7 -. "result.scalar_one_or_none (backend/app/services/agen…rvice.membership_boundary)(data not statically known)" .-> s12
    click s1 "../modules/routers_operating_teams.md"
    click s2 "../modules/services_operating_teams.md"
    click s3 "../modules/services_operating_teams.md"
    click s7 "../modules/agent_team_setup_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `teams` | `db: Session` | - | - | `...` |
| `list_teams` | `db` | `MAX_BOUNDED_LIST_ITEMS`, `MAX_BOUNDED_LIST_ITEMS`, `Member`, `Member` | - | `...` |
| `_visibility` | `db` | - | - | `(...)`, `(...)`, `(...)`, `(...)` |
| `db.info.get (backend/app/services/operating_teams.py:_visibility)` | - | - | - | - |
| `authority.scopes.intersection` | - | - | - | - |
| `frozenset (backend/app/services/operating_teams.py:_visibility)` | - | - | - | - |
| `AgentTeamSetupService.membership_boundary` | `actor_id: int`, `project_id: int \| None` | `AgentTeamTopologyMember`, `AgentTeamTopology`, `self.db` | - | `None`, `None`, `AgentTeamMembershipBoundary(...)` |
| `self.db.execute (backend/app/services/agen…rvice.membership_boundary)` | - | - | - | - |
| `select(…).join(…).where` | - | - | - | - |
| `select(…).join` | - | - | - | - |
| `select (backend/app/services/agen…rvice.membership_boundary)` | - | - | - | - |
| `result.scalar_one_or_none (backend/app/services/agen…rvice.membership_boundary)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| teams | list_teams | 27 | `list_teams(db)` |
| list_teams | _visibility | 175 | `_visibility(db)` |
| _visibility | db.info.get (backend/app/services/operating_teams.py:_visibility) | 66 | `db.info.get('authority')` |
| _visibility | authority.scopes.intersection | 69 | `authority.scopes.intersection({...})` |
| _visibility | frozenset (backend/app/services/operating_teams.py:_visibility) | 70 | `frozenset(data not statically known)` |
| _visibility | AgentTeamSetupService.membership_boundary | 72 | `AgentTeamSetupService(db).membership_boundary(authority.actor_id)` |
| AgentTeamSetupService.membership_boundary | self.db.execute (backend/app/services/agen…rvice.membership_boundary) | 6239 | `self.db.execute(...)` |
| AgentTeamSetupService.membership_boundary | select(…).join(…).where | 6240 | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id).where(..., ...)` |
| AgentTeamSetupService.membership_boundary | select(…).join | 6240 | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, ...)` |
| AgentTeamSetupService.membership_boundary | select (backend/app/services/agen…rvice.membership_boundary) | 6240 | `select(AgentTeamTopology.topology_key)` |
| AgentTeamSetupService.membership_boundary | result.scalar_one_or_none (backend/app/services/agen…rvice.membership_boundary) | 6251 | `result.scalar_one_or_none(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_visibility` | `db.info.get` | 66 |
| unresolved_call | `_visibility` | `authority.scopes.intersection` | 69 |
| external_call | `_visibility` | `frozenset` | 70 |
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `self.db.execute` | 6239 |
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `select(AgentTeamTopology.topology_key).join(AgentTeamTopologyMember, AgentTeamTopologyMember.topology_id == AgentTeamTopology.id).where` | 6240 |
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `select(AgentTeamTopology.topology_key).join` | 6240 |
| external_call | `AgentTeamSetupService.membership_boundary` | `select` | 6240 |
| unresolved_call | `AgentTeamSetupService.membership_boundary` | `result.scalar_one_or_none` | 6251 |
| step_limit | `teams` | `first 12 steps` | 0 |
| truncated_flow | `teams` | `depth limit` | 0 |

## Behavior

This flow starts at `teams` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

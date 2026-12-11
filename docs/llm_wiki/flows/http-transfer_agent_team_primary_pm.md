# transfer_agent_team_primary_pm

**Entry point:** `transfer_agent_team_primary_pm` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_team_setup](../modules/agent_team_setup.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_identity](../modules/models_identity.md), and 3 more

**Complete modules touched:**

- [agent_team_setup](../modules/agent_team_setup.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_identity](../modules/models_identity.md)
- [not_found](../modules/not_found.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as transfer_agent_team_primary_pm
    participant p1 as PMOwnershipService.transfer_primary
    participant p2 as _handle_agent_error
    participant p3 as PMOwnershipService
    participant p4 as lock_pm_team
    participant p5 as lock_planning
    participant p6 as NotFoundError
    participant p7 as AuthorityError
    participant p8 as internal_authority
    participant p9 as load_stored_agent_team_master
    participant p10 as is_plain_lookup_error
    participant p11 as CommandAudit
    participant p12 as current_command
    participant p13 as PlanningConflict
    participant p14 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p15 as exc.detail
    participant p16 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p17 as str
    participant p18 as next
    participant p19 as self.db.scalar
    participant p20 as HTTPException
    participant p21 as select(…).where (backend/app/services/pm_o…ipService.transfer_primary)
    participant p22 as select (backend/app/services/pm_o…ipService.transfer_primary)
    participant p23 as self.db.get
    participant p24 as manifest.model_dump
    p0->>p1: PMOwnershipService.transfer_primary
    p0->>p2: _handle_agent_error
    p0->>p3: PMOwnershipService
    p1->>p4: lock_pm_team
    p4->>p5: lock_planning
    p1->>p6: NotFoundError
    p1->>p7: AuthorityError
    p1->>p8: internal_authority
    p1->>p9: load_stored_agent_team_master
    p2->>p10: is_plain_lookup_error
    p1->>p11: CommandAudit
    p5->>p12: current_command
    p5->>p13: PlanningConflict
    p2-->>p14: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p2-->>p15: exc.detail
    p2-->>p14: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p2-->>p16: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p2-->>p17: str(exc)
    p1-->>p18: next(..., None)
    p2-->>p17: str(exc)
    p1-->>p19: self.db.scalar(...)
    p2-->>p20: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p21: select(…).where (backend/app/services/pm_o…ipService.transfer_primary)(..., ..., ..., ...)
    p2-->>p14: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p22: select (backend/app/services/pm_o…ipService.transfer_primary)(AgentTeamTopologyMember)
    p2-->>p20: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p23: self.db.get(AgentActor, member.actor_id)
    p2-->>p15: exc.detail
    p2-->>p14: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p1-->>p24: manifest.model_dump(mode='json')
```

> Call sequence diagram shows 30 of 91 interactions; 61 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 38 (27 omitted); unresolved 6 of 35 (29 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/pm_ownership_service.py:lock_pm_team` | 3 | - | unresolved | 7 |
| `backend/app/services/pm_ownership_service.py:lock_pm_team` | 3 | - | external | 3 |
| `backend/app/commands.py:current_command` | 9 | - | external | 2 |
| `backend/app/commands.py:current_command` | 9 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 8 | - | external | 2 |
| `backend/app/commands.py:lock_planning` | 8 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 14 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 8 | - | unresolved | 8 |
> Omission summary shows 8 of 17 groups; 9 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 19; effect analysis evaluated: 11, partial: 1, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 12 source steps with known totals: observed: 71, emitted: 64, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `transfer_agent_team_primary_pm` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `PMOwnershipService.transfer_primary` | `available` | `evaluated` | `available` | `16` | `16` | `0` |
| `lock_pm_team` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `select(…).where(…).scalar_subquery` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/pm_o…ip_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.get_bind` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `lock_planning` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `getattr (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. transfer_agent_team_primary_pm"]
    s2["2. PMOwnershipService.transfer_primary"]
    s3["3. lock_pm_team"]
    s4["4. select(…).where(…).scalar_subquery"]
    s5["5. select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team)"]
    s6["6. select (backend/app/services/pm_o…ip_service.py:lock_pm_team)"]
    s7["7. db.get_bind"]
    s8["8. lock_planning"]
    s9["9. current_command"]
    s10["10. getattr (backend/app/commands.py:current_command)"]
    s11["11. isinstance (backend/app/commands.py:current_command)"]
    s12["12. info.get"]
    s1 -->|"PMOwnershipService.transfer_primary(topology_key, data, authority=operator)"| s2
    s2 -->|"lock_pm_team(self.db, topology_key=topology_key, exclusive=True)"| s3
    s3 -. "select(…).where(…).scalar_subquery(data not statically known)" .-> s4
    s3 -. "select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team)(...)" .-> s5
    s3 -. "select (backend/app/services/pm_o…ip_service.py:lock_pm_team)(AgentTeamTopologyMember.topology_id)" .-> s6
    s3 -. "db.get_bind(data not statically known)" .-> s7
    s3 -->|"lock_planning(db, observe_only=True)"| s8
    s8 -->|"current_command(db)"| s9
    s9 -. "getattr (backend/app/commands.py:current_command)(db, 'info', None)" .-> s10
    s9 -. "isinstance (backend/app/commands.py:current_command)(info, dict)" .-> s11
    s9 -. "info.get('command')" .-> s12
    b0["mutation payload.update"]
    s2 -. "mutation payload.update" .-> b0
    b1["mutation self.db.add"]
    s2 -. "mutation self.db.add" .-> b1
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/pm_ownership_service.md"
    click s3 "../modules/pm_ownership_service.md"
    click s8 "../modules/commands.md"
    click s9 "../modules/commands.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `transfer_agent_team_primary_pm` | `topology_key: str`, `data: PMPrimaryTransfer`, `db: AgentRequestDB`, `operator: PMOperator` | - | - | `...` |
| `PMOwnershipService.transfer_primary` | `topology_key`, `data`, `authority` | `self.db`, `self.db`, `AgentTeamTopologyMember`, `AgentTeamTopologyMember`, `AgentActor` | `topology.primary_actor_id`, `topology.revision`, `topology.manifest_payload`, `topology.manifest_digest` | `{...}`, `{...}` |
| `lock_pm_team` | `db`, `actor_id`, `topology_key`, `exclusive` | `AgentTeamTopology`, `OperationalError`, `SQLITE_BUSY` | - | `...` |
| `select(…).where(…).scalar_subquery` | - | - | - | - |
| `select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team)` | - | - | - | - |
| `select (backend/app/services/pm_o…ip_service.py:lock_pm_team)` | - | - | - | - |
| `db.get_bind` | - | - | - | - |
| `lock_planning` | `db`, `expected`, `observe_only` | - | `state.planning_revision` | `revision` |
| `current_command` | `db` | - | - | `...` |
| `getattr (backend/app/commands.py:current_command)` | - | - | - | - |
| `isinstance (backend/app/commands.py:current_command)` | - | - | - | - |
| `info.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| transfer_agent_team_primary_pm | PMOwnershipService.transfer_primary | 412 | `PMOwnershipService(db).transfer_primary(topology_key, data, authority=operator)` |
| PMOwnershipService.transfer_primary | lock_pm_team | 217 | `lock_pm_team(self.db, topology_key=topology_key, exclusive=True)` |
| lock_pm_team | select(…).where(…).scalar_subquery | 57 | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery(data not statically known)` |
| lock_pm_team | select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id).where(...)` |
| lock_pm_team | select (backend/app/services/pm_o…ip_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id)` |
| lock_pm_team | db.get_bind | 59 | `db.get_bind(data not statically known)` |
| lock_pm_team | lock_planning | 63 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 79 | `current_command(db)` |
| current_command | getattr (backend/app/commands.py:current_command) | 103 | `getattr(db, 'info', None)` |
| current_command | isinstance (backend/app/commands.py:current_command) | 104 | `isinstance(info, dict)` |
| current_command | info.get | 104 | `info.get('command')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `payload.update` | `PMOwnershipService.transfer_primary` | 236 |
| mutation | `self.db.add` | `PMOwnershipService.transfer_primary` | 248 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery` | 57 |
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where` | 57 |
| external_call | `lock_pm_team` | `select` | 57 |
| unresolved_call | `lock_pm_team` | `db.get_bind` | 59 |
| external_call | `current_command` | `getattr` | 103 |
| external_call | `current_command` | `isinstance` | 104 |
| unresolved_call | `current_command` | `info.get` | 104 |
| step_limit | `transfer_agent_team_primary_pm` | `first 12 steps` | 0 |

## Behavior

This flow starts at `transfer_agent_team_primary_pm` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# set_agent_team_project_owner

**Entry point:** `set_agent_team_project_owner` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), [commands](../modules/commands.md), [config](../modules/config.md), and 7 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [models_pm](../modules/models_pm.md)
- [not_found](../modules/not_found.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_pm](../modules/schemas_pm.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as set_agent_team_project_owner
    participant p1 as PMOwnershipService.update
    participant p2 as _handle_agent_error
    participant p3 as PMOwnershipService
    participant p4 as get_settings
    participant p5 as lock_pm_team
    participant p6 as IdentityService.actor_context
    participant p7 as lock_planning
    participant p8 as require_identity_writes
    participant p9 as IdentityService.context
    participant p10 as NotFoundError
    participant p11 as AuthorityError
    participant p12 as internal_authority
    participant p13 as IdentityService
    participant p14 as PMProjectOwner
    participant p15 as is_plain_lookup_error
    participant p16 as CommandAudit
    participant p17 as PMProjectOwnerRead
    participant p18 as Principal
    participant p19 as current_command
    participant p20 as MaintenanceModeError
    participant p21 as Authority
    participant p22 as PlanningConflict
    participant p23 as Settings
    participant p24 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p25 as exc.detail
    participant p26 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p27 as self.db.get (backend/app/services/pm_o…PMOwnershipService.update)
    participant p28 as str
    p0->>p1: PMOwnershipService.update
    p0->>p2: _handle_agent_error
    p0->>p3: PMOwnershipService
    p0->>p4: get_settings
    p1->>p5: lock_pm_team
    p1->>p6: IdentityService.actor_context
    p5->>p7: lock_planning
    p6->>p8: require_identity_writes
    p6->>p9: IdentityService.context
    p1->>p10: NotFoundError
    p1->>p11: AuthorityError
    p1->>p12: internal_authority
    p1->>p13: IdentityService
    p1->>p14: PMProjectOwner
    p2->>p15: is_plain_lookup_error
    p1->>p16: CommandAudit
    p1->>p17: PMProjectOwnerRead
    p6->>p18: Principal
    p7->>p19: current_command
    p8->>p20: MaintenanceModeError
    p9->>p21: Authority
    p7->>p22: PlanningConflict
    p4->>p23: Settings
    p2-->>p24: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p2-->>p25: exc.detail
    p2-->>p24: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p2-->>p26: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p1-->>p27: self.db.get (backend/app/services/pm_o…PMOwnershipService.update)(Project, project_id)
    p2-->>p28: str(exc)
    p2-->>p28: str(exc)
```

> Call sequence diagram shows 30 of 118 interactions; 88 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 42 (37 omitted); unresolved 2 of 41 (39 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 23 groups; 15 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 36; effect analysis evaluated: 16, partial: 2, unavailable: 18. Counts include steps omitted from the displayed trace.

Collector observations for 18 source steps with known totals: observed: 89, emitted: 81, omitted: 8. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `set_agent_team_project_owner` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `PMOwnershipService.update` | `available` | `partial` | `available` | `19` | `18` | `1` |
| `lock_pm_team` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `select(…).where(…).scalar_subquery` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/pm_o…p_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.get_bind` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `lock_planning` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `getattr (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. set_agent_team_project_owner"]
    s2["2. PMOwnershipService.update"]
    s3["3. lock_pm_team"]
    s4["4. select(…).where(…).scalar_subquery"]
    s5["5. select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)"]
    s6["6. select (backend/app/services/pm_o…p_service.py:lock_pm_team)"]
    s7["7. db.get_bind"]
    s8["8. lock_planning"]
    s9["9. current_command"]
    s10["10. getattr (backend/app/commands.py:current_command)"]
    s11["11. isinstance (backend/app/commands.py:current_command)"]
    s12["12. info.get"]
    s1 -->|"PMOwnershipService.update(topology_key, project_id, data, require_manager=..., authority=operator)"| s2
    s2 -->|"lock_pm_team(self.db, topology_key=topology_key, exclusive=True)"| s3
    s3 -. "select(…).where(…).scalar_subquery(data not statically known)" .-> s4
    s3 -. "select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)(...)" .-> s5
    s3 -. "select (backend/app/services/pm_o…p_service.py:lock_pm_team)(AgentTeamTopologyMember.topology_id)" .-> s6
    s3 -. "db.get_bind(data not statically known)" .-> s7
    s3 -->|"lock_planning(db, observe_only=True)"| s8
    s8 -->|"current_command(db)"| s9
    s9 -. "getattr (backend/app/commands.py:current_command)(db, 'info', None)" .-> s10
    s9 -. "isinstance (backend/app/commands.py:current_command)(info, dict)" .-> s11
    s9 -. "info.get('command')" .-> s12
    b0["mutation self.db.add"]
    s2 -. "mutation self.db.add" .-> b0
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
| `set_agent_team_project_owner` | `topology_key: str`, `project_id: int`, `data: PMProjectOwnerUpdate`, `db: AgentRequestDB`, `operator: PMOperator` | - | - | `...` |
| `PMOwnershipService.update` | `topology_key`, `project_id`, `data`, `require_manager`, `authority` | `self.db`, `self.db`, `Project`, `PMProjectOwner`, `AgentTeamTopologyMember`, `AgentTeamTopologyMember`, `AgentTeamTopologyMember`, `AgentTeamTopologyMember` | `record.member_id`, `record.revision` | `PMProjectOwnerRead(...)` |
| `lock_pm_team` | `db`, `actor_id`, `topology_key`, `exclusive` | `AgentTeamTopology`, `OperationalError`, `SQLITE_BUSY` | - | `...` |
| `select(…).where(…).scalar_subquery` | - | - | - | - |
| `select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)` | - | - | - | - |
| `select (backend/app/services/pm_o…p_service.py:lock_pm_team)` | - | - | - | - |
| `db.get_bind` | - | - | - | - |
| `lock_planning` | `db`, `expected`, `observe_only` | - | `state.planning_revision` | `revision` |
| `current_command` | `db` | - | - | `...` |
| `getattr (backend/app/commands.py:current_command)` | - | - | - | - |
| `isinstance (backend/app/commands.py:current_command)` | - | - | - | - |
| `info.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| set_agent_team_project_owner | PMOwnershipService.update | 397 | `PMOwnershipService(db).update(topology_key, project_id, data, require_manager=..., authority=operator)` |
| PMOwnershipService.update | lock_pm_team | 169 | `lock_pm_team(self.db, topology_key=topology_key, exclusive=True)` |
| lock_pm_team | select(…).where(…).scalar_subquery | 57 | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery(data not statically known)` |
| lock_pm_team | select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id).where(...)` |
| lock_pm_team | select (backend/app/services/pm_o…p_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id)` |
| lock_pm_team | db.get_bind | 59 | `db.get_bind(data not statically known)` |
| lock_pm_team | lock_planning | 63 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 79 | `current_command(db)` |
| current_command | getattr (backend/app/commands.py:current_command) | 103 | `getattr(db, 'info', None)` |
| current_command | isinstance (backend/app/commands.py:current_command) | 104 | `isinstance(info, dict)` |
| current_command | info.get | 104 | `info.get('command')` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `self.db.add` | `PMOwnershipService.update` | 202 |
| mutation | `self.db.add` | `PMOwnershipService.update` | 205 |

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
| step_limit | `set_agent_team_project_owner` | `first 12 steps` | 0 |

## Behavior

This flow starts at `set_agent_team_project_owner` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

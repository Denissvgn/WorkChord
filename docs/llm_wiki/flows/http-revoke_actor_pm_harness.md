# revoke_actor_pm_harness

**Entry point:** `revoke_actor_pm_harness` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_identity](../modules/models_identity.md), [not_found](../modules/not_found.md), and 4 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_identity](../modules/models_identity.md)
- [not_found](../modules/not_found.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [routers_agent](../modules/routers_agent.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as revoke_actor_pm_harness
    participant p1 as PMHarnessService.revoke
    participant p2 as _handle_agent_error
    participant p3 as PMHarnessService
    participant p4 as PMHarnessService._member
    participant p5 as PMHarnessService._installation
    participant p6 as PMHarnessService._audit
    participant p7 as lock_pm_team
    participant p8 as lock_planning
    participant p9 as internal_authority
    participant p10 as utc_now
    participant p11 as is_plain_lookup_error
    participant p12 as NotFoundError
    participant p13 as CommandAudit
    participant p14 as AuthorityError
    participant p15 as current_command
    participant p16 as PlanningConflict
    participant p17 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p18 as exc.detail
    participant p19 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p20 as str
    participant p21 as self.db.flush
    participant p22 as HTTPException
    p0->>p1: PMHarnessService.revoke
    p0->>p2: _handle_agent_error
    p0->>p3: PMHarnessService
    p1->>p4: PMHarnessService._member
    p1->>p5: PMHarnessService._installation
    p1->>p6: PMHarnessService._audit
    p4->>p7: lock_pm_team
    p7->>p8: lock_planning
    p1->>p9: internal_authority
    p1->>p10: utc_now
    p2->>p11: is_plain_lookup_error
    p5->>p12: NotFoundError
    p6->>p13: CommandAudit
    p4->>p14: AuthorityError
    p8->>p15: current_command
    p8->>p16: PlanningConflict
    p2-->>p17: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p2-->>p18: exc.detail
    p2-->>p17: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p2-->>p19: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p2-->>p20: str(exc)
    p1-->>p21: self.db.flush
    p2-->>p20: str(exc)
    p2-->>p22: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p2-->>p17: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p2-->>p22: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p18: exc.detail
    p2-->>p17: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p2-->>p22: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p18: exc.detail
```

> Call sequence diagram shows 30 of 98 interactions; 68 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 40 (30 omitted); unresolved 4 of 36 (32 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/pm_ownership_service.py:lock_pm_team` | 4 | - | unresolved | 7 |
| `backend/app/services/pm_ownership_service.py:lock_pm_team` | 4 | - | external | 3 |
| `backend/app/commands.py:current_command` | 10 | - | external | 2 |
| `backend/app/commands.py:current_command` | 10 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 9 | - | external | 2 |
| `backend/app/commands.py:lock_planning` | 9 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 15 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 9 | - | unresolved | 8 |
> Omission summary shows 8 of 21 groups; 13 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 23; effect analysis evaluated: 15, partial: 1, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 16 source steps with known totals: observed: 79, emitted: 72, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `revoke_actor_pm_harness` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `PMHarnessService.revoke` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `PMHarnessService._member` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `lock_pm_team` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `select(…).where(…).scalar_subquery` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/pm_o…ip_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.get_bind` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `lock_planning` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `getattr (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. revoke_actor_pm_harness"]
    s2["2. PMHarnessService.revoke"]
    s3["3. PMHarnessService._member"]
    s4["4. lock_pm_team"]
    s5["5. select(…).where(…).scalar_subquery"]
    s6["6. select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team)"]
    s7["7. select (backend/app/services/pm_o…ip_service.py:lock_pm_team)"]
    s8["8. db.get_bind"]
    s9["9. lock_planning"]
    s10["10. current_command"]
    s11["11. getattr (backend/app/commands.py:current_command)"]
    s12["12. isinstance (backend/app/commands.py:current_command)"]
    s1 -->|"PMHarnessService.revoke(actor_id, installation_id)"| s2
    s2 -->|"PMHarnessService._member(actor_id, locked=True, require_runtime=False)"| s3
    s3 -->|"lock_pm_team(self.db, actor_id=actor_id)"| s4
    s4 -. "select(…).where(…).scalar_subquery(data not statically known)" .-> s5
    s4 -. "select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team)(...)" .-> s6
    s4 -. "select (backend/app/services/pm_o…ip_service.py:lock_pm_team)(AgentTeamTopologyMember.topology_id)" .-> s7
    s4 -. "db.get_bind(data not statically known)" .-> s8
    s4 -->|"lock_planning(db, observe_only=True)"| s9
    s9 -->|"current_command(db)"| s10
    s10 -. "getattr (backend/app/commands.py:current_command)(db, 'info', None)" .-> s11
    s10 -. "isinstance (backend/app/commands.py:current_command)(info, dict)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/pm_harness_service.md"
    click s3 "../modules/pm_harness_service.md"
    click s4 "../modules/pm_ownership_service.md"
    click s9 "../modules/commands.md"
    click s10 "../modules/commands.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `revoke_actor_pm_harness` | `actor_id: int`, `installation_id: InstallationId`, `db: AgentRequestDB`, `operator: PMOperator` | - | - | - |
| `PMHarnessService.revoke` | `actor_id`, `installation_id` | `self.db` | `installation.revoked_at`, `installation.grant_hash` | - |
| `PMHarnessService._member` | `actor_id`, `locked`, `require_runtime` | `self.db`, `self.db`, `AgentTeamTopologyMember`, `AgentTeamTopology` | - | `(...)` |
| `lock_pm_team` | `db`, `actor_id`, `topology_key`, `exclusive` | `AgentTeamTopology`, `OperationalError`, `SQLITE_BUSY` | - | `...` |
| `select(…).where(…).scalar_subquery` | - | - | - | - |
| `select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team)` | - | - | - | - |
| `select (backend/app/services/pm_o…ip_service.py:lock_pm_team)` | - | - | - | - |
| `db.get_bind` | - | - | - | - |
| `lock_planning` | `db`, `expected`, `observe_only` | - | `state.planning_revision` | `revision` |
| `current_command` | `db` | - | - | `...` |
| `getattr (backend/app/commands.py:current_command)` | - | - | - | - |
| `isinstance (backend/app/commands.py:current_command)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| revoke_actor_pm_harness | PMHarnessService.revoke | 335 | `PMHarnessService(db).revoke(actor_id, installation_id)` |
| PMHarnessService.revoke | PMHarnessService._member | 294 | `self._member(actor_id, locked=True, require_runtime=False)` |
| PMHarnessService._member | lock_pm_team | 128 | `lock_pm_team(self.db, actor_id=actor_id)` |
| lock_pm_team | select(…).where(…).scalar_subquery | 57 | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery(data not statically known)` |
| lock_pm_team | select(…).where (backend/app/services/pm_o…ip_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id).where(...)` |
| lock_pm_team | select (backend/app/services/pm_o…ip_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id)` |
| lock_pm_team | db.get_bind | 59 | `db.get_bind(data not statically known)` |
| lock_pm_team | lock_planning | 63 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 79 | `current_command(db)` |
| current_command | getattr (backend/app/commands.py:current_command) | 103 | `getattr(db, 'info', None)` |
| current_command | isinstance (backend/app/commands.py:current_command) | 104 | `isinstance(info, dict)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery` | 57 |
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where` | 57 |
| external_call | `lock_pm_team` | `select` | 57 |
| unresolved_call | `lock_pm_team` | `db.get_bind` | 59 |
| external_call | `current_command` | `getattr` | 103 |
| external_call | `current_command` | `isinstance` | 104 |
| step_limit | `revoke_actor_pm_harness` | `first 12 steps` | 0 |

## Behavior

This flow starts at `revoke_actor_pm_harness` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

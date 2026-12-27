# list_actor_pm_harnesses

**Entry point:** `list_actor_pm_harnesses` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [not_found](../modules/not_found.md), and 5 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_pm](../modules/schemas_pm.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_actor_pm_harnesses
    participant p1 as PMHarnessService.status
    participant p2 as _handle_agent_error
    participant p3 as PMHarnessService
    participant p4 as PMHarnessService._member
    participant p5 as PMHarnessService.status_for_member
    participant p6 as lock_pm_team
    participant p7 as PMHarnessService._session
    participant p8 as PMHarnessService._current_key
    participant p9 as PMHarnessService.contract_digest
    participant p10 as lock_planning
    participant p11 as _key_fingerprint
    participant p12 as _digest
    participant p13 as is_plain_lookup_error
    participant p14 as utc_now
    participant p15 as internal_authority
    participant p16 as PMHarnessService._view
    participant p17 as PMHarnessStatus
    participant p18 as NotFoundError
    participant p19 as AuthorityError
    participant p20 as current_command
    participant p21 as PlanningConflict
    participant p22 as hash_api_key
    participant p23 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p24 as self.setup._profile_revision
    participant p25 as exc.detail
    participant p26 as self.setup._binding_revisions
    participant p27 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p28 as str
    p0->>p1: PMHarnessService.status
    p0->>p2: _handle_agent_error
    p0->>p3: PMHarnessService
    p1->>p4: PMHarnessService._member
    p1->>p5: PMHarnessService.status_for_member
    p4->>p6: lock_pm_team
    p5->>p7: PMHarnessService._session
    p5->>p8: PMHarnessService._current_key
    p5->>p9: PMHarnessService.contract_digest
    p6->>p10: lock_planning
    p7->>p11: _key_fingerprint
    p11->>p12: _digest
    p2->>p13: is_plain_lookup_error
    p5->>p14: utc_now
    p4->>p15: internal_authority
    p5->>p16: PMHarnessService._view
    p5->>p17: PMHarnessStatus
    p4->>p18: NotFoundError
    p4->>p19: AuthorityError
    p10->>p20: current_command
    p10->>p21: PlanningConflict
    p12->>p22: hash_api_key
    p2-->>p23: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p1-->>p24: self.setup._profile_revision(actor)
    p2-->>p23: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p2-->>p25: exc.detail
    p1-->>p26: self.setup._binding_revisions(actor)
    p2-->>p27: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p2-->>p28: str(exc)
    p2-->>p28: str(exc)
```

> Call sequence diagram shows 30 of 121 interactions; 91 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 47 (42 omitted); unresolved 3 of 44 (41 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 28 groups; 20 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 31; effect analysis evaluated: 25, partial: 1, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 26 source steps with known totals: observed: 110, emitted: 103, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_actor_pm_harnesses` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `PMHarnessService.status` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `PMHarnessService._member` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `lock_pm_team` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `select(…).where(…).scalar_subquery` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/pm_o…p_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.get_bind` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `lock_planning` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `getattr (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_actor_pm_harnesses"]
    s2["2. PMHarnessService.status"]
    s3["3. PMHarnessService._member"]
    s4["4. lock_pm_team"]
    s5["5. select(…).where(…).scalar_subquery"]
    s6["6. select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)"]
    s7["7. select (backend/app/services/pm_o…p_service.py:lock_pm_team)"]
    s8["8. db.get_bind"]
    s9["9. lock_planning"]
    s10["10. current_command"]
    s11["11. getattr (backend/app/commands.py:current_command)"]
    s12["12. isinstance (backend/app/commands.py:current_command)"]
    s1 -->|"PMHarnessService.status(actor_id)"| s2
    s2 -->|"PMHarnessService._member(actor_id, require_runtime=False)"| s3
    s3 -->|"lock_pm_team(self.db, actor_id=actor_id)"| s4
    s4 -. "select(…).where(…).scalar_subquery(data not statically known)" .-> s5
    s4 -. "select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)(...)" .-> s6
    s4 -. "select (backend/app/services/pm_o…p_service.py:lock_pm_team)(AgentTeamTopologyMember.topology_id)" .-> s7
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
| `list_actor_pm_harnesses` | `actor_id: int`, `db: AgentRequestDB`, `operator: PMOperator` | - | - | `...` |
| `PMHarnessService.status` | `actor_id` | - | - | `...` |
| `PMHarnessService._member` | `actor_id`, `locked`, `require_runtime` | `self.db`, `self.db`, `AgentTeamTopologyMember`, `AgentTeamTopology` | - | `(...)` |
| `lock_pm_team` | `db`, `actor_id`, `topology_key`, `exclusive` | `AgentTeamTopology`, `OperationalError`, `SQLITE_BUSY` | - | `...` |
| `select(…).where(…).scalar_subquery` | - | - | - | - |
| `select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)` | - | - | - | - |
| `select (backend/app/services/pm_o…p_service.py:lock_pm_team)` | - | - | - | - |
| `db.get_bind` | - | - | - | - |
| `lock_planning` | `db`, `expected`, `observe_only` | - | `state.planning_revision` | `revision` |
| `current_command` | `db` | - | - | `...` |
| `getattr (backend/app/commands.py:current_command)` | - | - | - | - |
| `isinstance (backend/app/commands.py:current_command)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_actor_pm_harnesses | PMHarnessService.status | 319 | `PMHarnessService(db).status(actor_id)` |
| PMHarnessService.status | PMHarnessService._member | 358 | `self._member(actor_id, require_runtime=False)` |
| PMHarnessService._member | lock_pm_team | 131 | `lock_pm_team(self.db, actor_id=actor_id)` |
| lock_pm_team | select(…).where(…).scalar_subquery | 57 | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery(data not statically known)` |
| lock_pm_team | select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id).where(...)` |
| lock_pm_team | select (backend/app/services/pm_o…p_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id)` |
| lock_pm_team | db.get_bind | 59 | `db.get_bind(data not statically known)` |
| lock_pm_team | lock_planning | 63 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 84 | `current_command(db)` |
| current_command | getattr (backend/app/commands.py:current_command) | 108 | `getattr(db, 'info', None)` |
| current_command | isinstance (backend/app/commands.py:current_command) | 109 | `isinstance(info, dict)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery` | 57 |
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where` | 57 |
| external_call | `lock_pm_team` | `select` | 57 |
| unresolved_call | `lock_pm_team` | `db.get_bind` | 59 |
| external_call | `current_command` | `getattr` | 108 |
| external_call | `current_command` | `isinstance` | 109 |
| step_limit | `list_actor_pm_harnesses` | `first 12 steps` | 0 |
| truncated_flow | `list_actor_pm_harnesses` | `depth limit` | 0 |

## Behavior

This flow starts at `list_actor_pm_harnesses` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

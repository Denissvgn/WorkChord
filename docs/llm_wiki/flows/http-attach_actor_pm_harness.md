# attach_actor_pm_harness

**Entry point:** `attach_actor_pm_harness` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_identity](../modules/models_identity.md), and 7 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_identity](../modules/models_identity.md)
- [models_pm](../modules/models_pm.md)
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
    participant p0 as attach_actor_pm_harness
    participant p1 as PMHarnessService.attach
    participant p2 as _handle_agent_error
    participant p3 as PMHarnessService
    participant p4 as PMHarnessService._member
    participant p5 as PMHarnessService._contract
    participant p6 as PMHarnessService._current_key
    participant p7 as PMHarnessService._handoff
    participant p8 as PMHarnessService._audit
    participant p9 as lock_pm_team
    participant p10 as PMHarnessService.contract_digest
    participant p11 as _key_fingerprint
    participant p12 as _digest
    participant p13 as lock_planning
    participant p14 as AuthorityError
    participant p15 as internal_authority
    participant p16 as utc_now
    participant p17 as PMHarnessInstallation
    participant p18 as is_plain_lookup_error
    participant p19 as PMHarnessHandoff
    participant p20 as CommandAudit
    participant p21 as NotFoundError
    participant p22 as current_command
    participant p23 as hash_api_key
    participant p24 as PlanningConflict
    participant p25 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p26 as exc.detail
    participant p27 as json.loads
    participant p28 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p29 as str
    p0->>p1: PMHarnessService.attach
    p0->>p2: _handle_agent_error
    p0->>p3: PMHarnessService
    p1->>p4: PMHarnessService._member
    p1->>p5: PMHarnessService._contract
    p1->>p6: PMHarnessService._current_key
    p1->>p7: PMHarnessService._handoff
    p1->>p8: PMHarnessService._audit
    p4->>p9: lock_pm_team
    p5->>p10: PMHarnessService.contract_digest
    p6->>p11: _key_fingerprint
    p10->>p12: _digest
    p9->>p13: lock_planning
    p1->>p14: AuthorityError
    p1->>p15: internal_authority
    p1->>p16: utc_now
    p1->>p17: PMHarnessInstallation
    p2->>p18: is_plain_lookup_error
    p7->>p19: PMHarnessHandoff
    p8->>p20: CommandAudit
    p4->>p21: NotFoundError
    p13->>p22: current_command
    p12->>p23: hash_api_key
    p13->>p24: PlanningConflict
    p2-->>p25: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p2-->>p26: exc.detail
    p2-->>p25: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p1-->>p27: json.loads(member.model_binding_keys)
    p2-->>p28: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p2-->>p29: str(exc)
```

> Call sequence diagram shows 30 of 130 interactions; 100 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 46 (41 omitted); unresolved 1 of 45 (44 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 29 groups; 21 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 40; effect analysis evaluated: 26, partial: 1, unavailable: 13. Counts include steps omitted from the displayed trace.

Collector observations for 27 source steps with known totals: observed: 119, emitted: 112, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `attach_actor_pm_harness` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `PMHarnessService.attach` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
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
    s1["1. attach_actor_pm_harness"]
    s2["2. PMHarnessService.attach"]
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
    s1 -->|"PMHarnessService.attach(actor_id, data)"| s2
    s2 -->|"PMHarnessService._member(actor_id, locked=True)"| s3
    s3 -->|"lock_pm_team(self.db, actor_id=actor_id)"| s4
    s4 -. "select(…).where(…).scalar_subquery(data not statically known)" .-> s5
    s4 -. "select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)(...)" .-> s6
    s4 -. "select (backend/app/services/pm_o…p_service.py:lock_pm_team)(AgentTeamTopologyMember.topology_id)" .-> s7
    s4 -. "db.get_bind(data not statically known)" .-> s8
    s4 -->|"lock_planning(db, observe_only=True)"| s9
    s9 -->|"current_command(db)"| s10
    s10 -. "getattr (backend/app/commands.py:current_command)(db, 'info', None)" .-> s11
    s10 -. "isinstance (backend/app/commands.py:current_command)(info, dict)" .-> s12
    b0["mutation self.db.add"]
    s2 -. "mutation self.db.add" .-> b0
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/pm_harness_service.md"
    click s3 "../modules/pm_harness_service.md"
    click s4 "../modules/pm_ownership_service.md"
    click s9 "../modules/commands.md"
    click s10 "../modules/commands.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `attach_actor_pm_harness` | `actor_id: int`, `data: PMHarnessAttach`, `db: AgentRequestDB`, `operator: PMOperator` | - | - | `...` |
| `PMHarnessService.attach` | `actor_id`, `data` | `self.db`, `PMHarnessInstallation`, `self.setup.credential_sink`, `GRANT_LIFETIME`, `self.db`, `CredentialDeliveryError` | - | `self._handoff(...)`, `handoff` |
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
| attach_actor_pm_harness | PMHarnessService.attach | 323 | `PMHarnessService(db).attach(actor_id, data)` |
| PMHarnessService.attach | PMHarnessService._member | 179 | `self._member(actor_id, locked=True)` |
| PMHarnessService._member | lock_pm_team | 128 | `lock_pm_team(self.db, actor_id=actor_id)` |
| lock_pm_team | select(…).where(…).scalar_subquery | 57 | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery(data not statically known)` |
| lock_pm_team | select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id).where(...)` |
| lock_pm_team | select (backend/app/services/pm_o…p_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id)` |
| lock_pm_team | db.get_bind | 59 | `db.get_bind(data not statically known)` |
| lock_pm_team | lock_planning | 63 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 79 | `current_command(db)` |
| current_command | getattr (backend/app/commands.py:current_command) | 103 | `getattr(db, 'info', None)` |
| current_command | isinstance (backend/app/commands.py:current_command) | 104 | `isinstance(info, dict)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `self.db.add` | `PMHarnessService.attach` | 208 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery` | 57 |
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where` | 57 |
| external_call | `lock_pm_team` | `select` | 57 |
| unresolved_call | `lock_pm_team` | `db.get_bind` | 59 |
| external_call | `current_command` | `getattr` | 103 |
| external_call | `current_command` | `isinstance` | 104 |
| step_limit | `attach_actor_pm_harness` | `first 12 steps` | 0 |

## Behavior

This flow starts at `attach_actor_pm_harness` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

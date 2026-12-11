# enroll_my_pm_harness

**Entry point:** `enroll_my_pm_harness` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_identity](../modules/models_identity.md), and 5 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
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
    participant p0 as enroll_my_pm_harness
    participant p1 as PMHarnessService.enroll
    participant p2 as _handle_agent_error
    participant p3 as PMHarnessService
    participant p4 as PMHarnessService._member
    participant p5 as _digest
    participant p6 as PMHarnessService._installation
    participant p7 as PMHarnessService._current_key
    participant p8 as _credential_hash
    participant p9 as PMHarnessService._contract
    participant p10 as PMHarnessService._audit
    participant p11 as lock_pm_team
    participant p12 as PMHarnessService.contract_digest
    participant p13 as _key_fingerprint
    participant p14 as lock_planning
    participant p15 as is_pm_harness_credential
    participant p16 as AuthorityError
    participant p17 as utc_now
    participant p18 as PMHarnessService._view
    participant p19 as internal_authority
    participant p20 as is_plain_lookup_error
    participant p21 as hash_api_key
    participant p22 as NotFoundError
    participant p23 as CommandAudit
    participant p24 as current_command
    participant p25 as PlanningConflict
    participant p26 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p27 as exc.detail
    participant p28 as secrets.compare_digest (backend/app/services/pm_h…y:PMHarnessService.enroll)
    participant p29 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: PMHarnessService.enroll
    p0->>p2: _handle_agent_error
    p0->>p3: PMHarnessService
    p1->>p4: PMHarnessService._member
    p1->>p5: _digest
    p1->>p6: PMHarnessService._installation
    p1->>p7: PMHarnessService._current_key
    p1->>p8: _credential_hash
    p1->>p9: PMHarnessService._contract
    p1->>p10: PMHarnessService._audit
    p4->>p11: lock_pm_team
    p9->>p12: PMHarnessService.contract_digest
    p7->>p13: _key_fingerprint
    p11->>p14: lock_planning
    p1->>p15: is_pm_harness_credential
    p1->>p16: AuthorityError
    p1->>p17: utc_now
    p1->>p18: PMHarnessService._view
    p1->>p19: internal_authority
    p2->>p20: is_plain_lookup_error
    p5->>p21: hash_api_key
    p6->>p22: NotFoundError
    p10->>p23: CommandAudit
    p14->>p24: current_command
    p14->>p25: PlanningConflict
    p2-->>p26: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p2-->>p27: exc.detail
    p2-->>p26: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p1-->>p28: secrets.compare_digest (backend/app/services/pm_h…y:PMHarnessService.enroll)(actor.api_key_hash, _digest(...))
    p2-->>p29: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
```

> Call sequence diagram shows 30 of 140 interactions; 110 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 48 (44 omitted); unresolved 1 of 48 (47 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 40 groups; 32 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 45; effect analysis evaluated: 31, partial: 1, unavailable: 13. Counts include steps omitted from the displayed trace.

Collector observations for 32 source steps with known totals: observed: 135, emitted: 128, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `enroll_my_pm_harness` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `PMHarnessService.enroll` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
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
    s1["1. enroll_my_pm_harness"]
    s2["2. PMHarnessService.enroll"]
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
    s1 -->|"PMHarnessService.enroll(actor.id, installation_id, data, raw_key=db.info[...])"| s2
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
| `enroll_my_pm_harness` | `installation_id: InstallationId`, `data: PMHarnessEnrollment`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `db: AgentRequestDB` | - | - | `...` |
| `PMHarnessService.enroll` | `actor_id`, `installation_id`, `data`, `raw_key` | `INSTALLATION_PREFIX`, `self.db`, `PMHarnessInstallation` | `installation.credential_hash`, `installation.grant_hash`, `installation.acknowledged_at`, `installation.last_seen_at` | `self._view(...)`, `self._view(...)` |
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
| enroll_my_pm_harness | PMHarnessService.enroll | 359 | `PMHarnessService(db).enroll(actor.id, installation_id, data, raw_key=db.info[...])` |
| PMHarnessService.enroll | PMHarnessService._member | 230 | `self._member(actor_id, locked=True)` |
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
| step_limit | `enroll_my_pm_harness` | `first 12 steps` | 0 |

## Behavior

This flow starts at `enroll_my_pm_harness` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

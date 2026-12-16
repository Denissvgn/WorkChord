# activate_my_pm_harness

**Entry point:** `activate_my_pm_harness` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_identity](../modules/models_identity.md), and 10 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_identity](../modules/models_identity.md)
- [models_pm](../modules/models_pm.md)
- [not_found](../modules/not_found.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [quota_coverage](../modules/quota_coverage.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_pm](../modules/schemas_pm.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as activate_my_pm_harness
    participant p1 as PMHarnessService.activate
    participant p2 as _handle_agent_error
    participant p3 as PMHarnessService
    participant p4 as PMHarnessService._member
    participant p5 as PMHarnessService._installation
    participant p6 as PMHarnessService._contract
    participant p7 as PMHarnessService._current_key
    participant p8 as require_coverage
    participant p9 as _credential_hash
    participant p10 as PMHarnessService._writer
    participant p11 as PMHarnessService._writer_conflict
    participant p12 as PMHarnessService._audit
    participant p13 as lock_pm_team
    participant p14 as PMHarnessService.contract_digest
    participant p15 as _snapshots
    participant p16 as PMHarnessService._session
    participant p17 as _key_fingerprint
    participant p18 as coverage_required
    participant p19 as _refuse
    participant p20 as teams_required
    participant p21 as _digest
    participant p22 as lock_actors
    participant p23 as lock_planning
    participant p24 as lock_supplier_account
    participant p25 as AuthorityError
    participant p26 as utc_now
    participant p27 as internal_authority
    participant p28 as PMHarnessSession
    participant p29 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p30 as self.db.info.get (backend/app/services/pm_h…PMHarnessService.activate)
    p0->>p1: PMHarnessService.activate
    p0->>p2: _handle_agent_error
    p0->>p3: PMHarnessService
    p1->>p4: PMHarnessService._member
    p1->>p5: PMHarnessService._installation
    p1->>p6: PMHarnessService._contract
    p1->>p7: PMHarnessService._current_key
    p1->>p8: require_coverage
    p1->>p9: _credential_hash
    p1->>p10: PMHarnessService._writer
    p1->>p11: PMHarnessService._writer_conflict
    p1->>p12: PMHarnessService._audit
    p4->>p13: lock_pm_team
    p6->>p14: PMHarnessService.contract_digest
    p8->>p15: _snapshots
    p11->>p16: PMHarnessService._session
    p7->>p17: _key_fingerprint
    p8->>p18: coverage_required
    p8->>p19: _refuse
    p18->>p20: teams_required
    p14->>p21: _digest
    p15->>p22: lock_actors
    p13->>p23: lock_planning
    p15->>p24: lock_supplier_account
    p1->>p25: AuthorityError
    p1->>p26: utc_now
    p1->>p27: internal_authority
    p1->>p28: PMHarnessSession
    p2-->>p29: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p1-->>p30: self.db.info.get (backend/app/services/pm_h…PMHarnessService.activate)('pm_harness_credential')
```

> Call sequence diagram shows 30 of 242 interactions; 212 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 69 (68 omitted); unresolved 1 of 115 (114 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/pm_ownership_service.py:lock_pm_team` | 6 | - | unresolved | 7 |
| `backend/app/services/pm_ownership_service.py:lock_pm_team` | 6 | - | external | 3 |
| `backend/app/commands.py:lock_planning` | 11 | [backend/app/commands.py](../modules/commands.md) | internal | 2 |
| `backend/app/commands.py:current_command` | 12 | - | external | 2 |
| `backend/app/commands.py:current_command` | 12 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 11 | - | external | 2 |
| `backend/app/commands.py:lock_planning` | 11 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 17 | - | unresolved | 1 |
> Omission summary shows 8 of 62 groups; 54 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 59; effect analysis evaluated: 42, partial: 1, unavailable: 16. Counts include steps omitted from the displayed trace.

Collector observations for 43 source steps with known totals: observed: 184, emitted: 177, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `activate_my_pm_harness` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `PMHarnessService.activate` | `available` | `evaluated` | `available` | `16` | `16` | `0` |
| `self.db.info.get (backend/app/services/pm_h…PMHarnessService.activate)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `PMHarnessService._member` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `lock_pm_team` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `select(…).where(…).scalar_subquery` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/pm_o…p_service.py:lock_pm_team)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.get_bind` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `lock_planning` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |

```mermaid
flowchart LR
    s1["1. activate_my_pm_harness"]
    s2["2. PMHarnessService.activate"]
    s3["3. self.db.info.get (backend/app/services/pm_h…PMHarnessService.activate)"]
    s4["4. AuthorityError"]
    s5["5. PMHarnessService._member"]
    s6["6. lock_pm_team"]
    s7["7. select(…).where(…).scalar_subquery"]
    s8["8. select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)"]
    s9["9. select (backend/app/services/pm_o…p_service.py:lock_pm_team)"]
    s10["10. db.get_bind"]
    s11["11. lock_planning"]
    s12["12. current_command"]
    s1 -->|"PMHarnessService.activate(actor.id, installation_id, data)"| s2
    s2 -. "self.db.info.get (backend/app/services/pm_h…PMHarnessService.activate)('pm_harness_credential')" .-> s3
    s2 -->|"AuthorityError('pm_harness_installation_required', #34;Use this installation's credential to take control.#34;)"| s4
    s2 -->|"PMHarnessService._member(actor_id, locked=True)"| s5
    s5 -->|"lock_pm_team(self.db, actor_id=actor_id)"| s6
    s6 -. "select(…).where(…).scalar_subquery(data not statically known)" .-> s7
    s6 -. "select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)(...)" .-> s8
    s6 -. "select (backend/app/services/pm_o…p_service.py:lock_pm_team)(AgentTeamTopologyMember.topology_id)" .-> s9
    s6 -. "db.get_bind(data not statically known)" .-> s10
    s6 -->|"lock_planning(db, observe_only=True)"| s11
    s11 -->|"current_command(db)"| s12
    b0["mutation self.db.add"]
    s2 -. "mutation self.db.add" .-> b0
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/pm_harness_service.md"
    click s4 "../modules/app_authority.md"
    click s5 "../modules/pm_harness_service.md"
    click s6 "../modules/pm_ownership_service.md"
    click s11 "../modules/commands.md"
    click s12 "../modules/commands.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `activate_my_pm_harness` | `installation_id: InstallationId`, `data: PMHarnessActivation`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `db: AgentRequestDB` | - | - | `...` |
| `PMHarnessService.activate` | `actor_id`, `installation_id`, `data` | `self.db`, `SESSION_PREFIX`, `self.db`, `PMHarnessSession`, `SESSION_LIFETIME`, `PMHarnessSession`, `SESSION_LIFETIME` | `actor.pm_write_generation`, `member.lifecycle_state`, `installation.last_seen_at` | `self._writer(...)`, `self._writer(...)` |
| `self.db.info.get (backend/app/services/pm_h…PMHarnessService.activate)` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `PMHarnessService._member` | `actor_id`, `locked`, `require_runtime` | `self.db`, `self.db`, `AgentTeamTopologyMember`, `AgentTeamTopology` | - | `(...)` |
| `lock_pm_team` | `db`, `actor_id`, `topology_key`, `exclusive` | `AgentTeamTopology`, `OperationalError`, `SQLITE_BUSY` | - | `...` |
| `select(…).where(…).scalar_subquery` | - | - | - | - |
| `select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team)` | - | - | - | - |
| `select (backend/app/services/pm_o…p_service.py:lock_pm_team)` | - | - | - | - |
| `db.get_bind` | - | - | - | - |
| `lock_planning` | `db`, `expected`, `observe_only` | - | `state.planning_revision` | `revision` |
| `current_command` | `db` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| activate_my_pm_harness | PMHarnessService.activate | 374 | `PMHarnessService(db).activate(actor.id, installation_id, data)` |
| PMHarnessService.activate | self.db.info.get (backend/app/services/pm_h…PMHarnessService.activate) | 260 | `self.db.info.get('pm_harness_credential')` |
| PMHarnessService.activate | AuthorityError | 262 | `AuthorityError('pm_harness_installation_required', "Use this installation's credential to take control.")` |
| PMHarnessService.activate | PMHarnessService._member | 263 | `self._member(actor_id, locked=True)` |
| PMHarnessService._member | lock_pm_team | 131 | `lock_pm_team(self.db, actor_id=actor_id)` |
| lock_pm_team | select(…).where(…).scalar_subquery | 57 | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery(data not statically known)` |
| lock_pm_team | select(…).where (backend/app/services/pm_o…p_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id).where(...)` |
| lock_pm_team | select (backend/app/services/pm_o…p_service.py:lock_pm_team) | 57 | `select(AgentTeamTopologyMember.topology_id)` |
| lock_pm_team | db.get_bind | 59 | `db.get_bind(data not statically known)` |
| lock_pm_team | lock_planning | 63 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 79 | `current_command(db)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `self.db.add` | `PMHarnessService.activate` | 289 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `PMHarnessService.activate` | `self.db.info.get` | 260 |
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where(AgentTeamTopologyMember.actor_id == actor_id).scalar_subquery` | 57 |
| unresolved_call | `lock_pm_team` | `select(AgentTeamTopologyMember.topology_id).where` | 57 |
| external_call | `lock_pm_team` | `select` | 57 |
| unresolved_call | `lock_pm_team` | `db.get_bind` | 59 |
| step_limit | `activate_my_pm_harness` | `first 12 steps` | 0 |

## Behavior

This flow starts at `activate_my_pm_harness` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

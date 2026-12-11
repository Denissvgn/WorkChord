# list_agent_team_project_owners

**Entry point:** `list_agent_team_project_owners` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [not_found](../modules/not_found.md), [pm_ownership_service](../modules/pm_ownership_service.md), [routers_agent](../modules/routers_agent.md), and 1 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [not_found](../modules/not_found.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_pm](../modules/schemas_pm.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_agent_team_project_owners
    participant p1 as PMOwnershipService.list
    participant p2 as _handle_agent_error
    participant p3 as PMOwnershipService
    participant p4 as internal_authority
    participant p5 as NotFoundError
    participant p6 as PMProjectOwnerRead
    participant p7 as is_plain_lookup_error
    participant p8 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p9 as self.db.scalar
    participant p10 as select(…).where
    participant p11 as exc.detail
    participant p12 as select
    participant p13 as getattr
    participant p14 as str
    participant p15 as (…).all
    participant p16 as self.db.execute
    participant p17 as HTTPException
    participant p18 as select(…).outerjoin(…).where(…).order_by
    participant p19 as select(…).outerjoin(…).where
    participant p20 as select(…).outerjoin
    participant p21 as tuple
    p0->>p1: PMOwnershipService.list
    p0->>p2: _handle_agent_error
    p0->>p3: PMOwnershipService
    p1->>p4: internal_authority
    p1->>p5: NotFoundError
    p1->>p6: PMProjectOwnerRead
    p2->>p7: is_plain_lookup_error
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p1-->>p9: self.db.scalar(...)
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p1-->>p10: select(…).where(...)
    p2-->>p11: exc.detail
    p1-->>p12: select(AgentTeamTopology)
    p2-->>p13: getattr(exc, 'code', 'agent_permission_denied')
    p2-->>p14: str(exc)
    p1-->>p15: (…).all
    p2-->>p14: str(exc)
    p1-->>p16: self.db.execute(...)
    p2-->>p17: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p18: select(…).outerjoin(…).where(…).order_by(PMProjectOwner.project_id)
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p19: select(…).outerjoin(…).where(...)
    p2-->>p17: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p20: select(…).outerjoin(AgentTeamTopologyMember, ...)
    p2-->>p11: exc.detail
    p1-->>p12: select(PMProjectOwner.project_id, AgentTeamTopologyMember.actor_key, PMProjectOwner.revision)
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p1-->>p21: tuple(...)
    p2-->>p17: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p11: exc.detail
```

> Call sequence diagram shows 30 of 51 interactions; 21 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 13 of 31 (18 omitted); unresolved 10 of 13 (3 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:internal_authority` | 3 | - | unresolved | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 18 | - | external | 16 |
| `backend/app/routers/agent.py:_handle_agent_error` | 18 | - | unresolved | 2 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 39 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 4, partial: 1, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 31, emitted: 24, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_agent_team_project_owners` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `PMOwnershipService.list` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.db.scalar` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `NotFoundError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `(…).all` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).outerjoin(…).where(…).order_by` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).outerjoin(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_agent_team_project_owners"]
    s2["2. PMOwnershipService.list"]
    s3["3. internal_authority"]
    s4["4. db.info.get"]
    s5["5. self.db.scalar"]
    s6["6. select(…).where"]
    s7["7. select"]
    s8["8. NotFoundError"]
    s9["9. (…).all"]
    s10["10. self.db.execute"]
    s11["11. select(…).outerjoin(…).where(…).order_by"]
    s12["12. select(…).outerjoin(…).where"]
    s1 -->|"PMOwnershipService.list(topology_key)"| s2
    s2 -->|"internal_authority(self.db)"| s3
    s3 -. "db.info.get('authority_internal', False)" .-> s4
    s2 -. "self.db.scalar(...)" .-> s5
    s2 -. "select(…).where(...)" .-> s6
    s2 -. "select(AgentTeamTopology)" .-> s7
    s2 -->|"NotFoundError('Agent team not found')"| s8
    s2 -. "(…).all(data not statically known)" .-> s9
    s2 -. "self.db.execute(...)" .-> s10
    s2 -. "select(…).outerjoin(…).where(…).order_by(PMProjectOwner.project_id)" .-> s11
    s2 -. "select(…).outerjoin(…).where(...)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/pm_ownership_service.md"
    click s3 "../modules/app_authority.md"
    click s8 "../modules/not_found.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_agent_team_project_owners` | `topology_key: str`, `db: AgentRequestDB`, `operator: PMOperator` | - | - | `...` |
| `PMOwnershipService.list` | `topology_key` | `self.db`, `AgentTeamTopology` | - | `tuple(...)` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `self.db.scalar` | - | - | - | - |
| `select(…).where` | - | - | - | - |
| `select` | - | - | - | - |
| `NotFoundError` | - | - | - | - |
| `(…).all` | - | - | - | - |
| `self.db.execute` | - | - | - | - |
| `select(…).outerjoin(…).where(…).order_by` | - | - | - | - |
| `select(…).outerjoin(…).where` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_agent_team_project_owners | PMOwnershipService.list | 383 | `PMOwnershipService(db).list(topology_key)` |
| PMOwnershipService.list | internal_authority | 154 | `internal_authority(self.db)` |
| internal_authority | db.info.get | 172 | `db.info.get('authority_internal', False)` |
| PMOwnershipService.list | self.db.scalar | 155 | `self.db.scalar(...)` |
| PMOwnershipService.list | select(…).where | 155 | `select(AgentTeamTopology).where(...)` |
| PMOwnershipService.list | select | 155 | `select(AgentTeamTopology)` |
| PMOwnershipService.list | NotFoundError | 157 | `NotFoundError('Agent team not found')` |
| PMOwnershipService.list | (…).all | 158 | `(await self.db.execute(select(PMProjectOwner.project_id, AgentTeamTopologyMember.actor_key, PMProjectOwner.revision).outerjoin(AgentTeamTopologyMember, AgentTeamTopologyMember.id == PMProjectOwner.member_id).where(PMProjectOwner.topology_id == topology.id).order_by(PMProjectOwner.project_id))).all(data not statically known)` |
| PMOwnershipService.list | self.db.execute | 158 | `self.db.execute(...)` |
| PMOwnershipService.list | select(…).outerjoin(…).where(…).order_by | 159 | `select(PMProjectOwner.project_id, AgentTeamTopologyMember.actor_key, PMProjectOwner.revision).outerjoin(AgentTeamTopologyMember, AgentTeamTopologyMember.id == PMProjectOwner.member_id).where(PMProjectOwner.topology_id == topology.id).order_by(PMProjectOwner.project_id)` |
| PMOwnershipService.list | select(…).outerjoin(…).where | 159 | `select(PMProjectOwner.project_id, AgentTeamTopologyMember.actor_key, PMProjectOwner.revision).outerjoin(AgentTeamTopologyMember, AgentTeamTopologyMember.id == PMProjectOwner.member_id).where(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `internal_authority` | `db.info.get` | 172 |
| unresolved_call | `PMOwnershipService.list` | `self.db.scalar` | 155 |
| unresolved_call | `PMOwnershipService.list` | `select(AgentTeamTopology).where` | 155 |
| external_call | `PMOwnershipService.list` | `select` | 155 |
| unresolved_call | `PMOwnershipService.list` | `(await self.db.execute(select(PMProjectOwner.project_id, AgentTeamTopologyMember.actor_key, PMProjectOwner.revision).outerjoin(AgentTeamTopologyMember, AgentTeamTopologyMember.id == PMProjectOwner.member_id).where(PMProjectOwner.topology_id == topology.id).order_by(PMProjectOwner.project_id))).all` | 158 |
| unresolved_call | `PMOwnershipService.list` | `self.db.execute` | 158 |
| unresolved_call | `PMOwnershipService.list` | `select(PMProjectOwner.project_id, AgentTeamTopologyMember.actor_key, PMProjectOwner.revision).outerjoin(AgentTeamTopologyMember, AgentTeamTopologyMember.id == PMProjectOwner.member_id).where(PMProjectOwner.topology_id == topology.id).order_by` | 159 |
| unresolved_call | `PMOwnershipService.list` | `select(PMProjectOwner.project_id, AgentTeamTopologyMember.actor_key, PMProjectOwner.revision).outerjoin(AgentTeamTopologyMember, AgentTeamTopologyMember.id == PMProjectOwner.member_id).where` | 159 |
| step_limit | `list_agent_team_project_owners` | `first 12 steps` | 0 |

## Behavior

This flow starts at `list_agent_team_project_owners` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

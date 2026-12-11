# archive_disabled_agent

**Entry point:** `archive_disabled_agent` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [agent_deletion](../modules/agent_deletion.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_agent](../modules/models_agent.md), and 2 more

**Complete modules touched:**

- [agent_deletion](../modules/agent_deletion.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [routers_team](../modules/routers_team.md)
- [schemas_team](../modules/schemas_team.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as archive_disabled_agent
    participant p1 as agent_deletion
    participant p2 as lock_planning
    participant p3 as _owned_rows
    participant p4 as _protection
    participant p5 as _count
    participant p6 as _retained_references
    participant p7 as _is_setup_receipt
    participant p8 as AgentDeletionPreview
    participant p9 as PlanningConflict
    participant p10 as TaskEvent
    participant p11 as current_command
    participant p12 as internal_authority
    participant p13 as select (backend/app/services/agen…eletion.py:agent_deletion)
    participant p14 as select(…).where (backend/app/services/agen…eletion.py:agent_deletion)
    participant p15 as db.scalar (backend/app/services/agen…eletion.py:agent_deletion)
    participant p16 as actor_query.with_for_update
    participant p17 as HTTPException
    participant p18 as ProjectMembership.principal_id.in_
    participant p19 as AgentTeamManagedObject.object_id.in_
    participant p20 as select(…).where (backend/app/services/agen…tion.py:agent_deletion, 1)
    participant p21 as TaskEvent.task_id.is_
    participant p22 as (…).one
    participant p23 as db.execute (backend/app/services/agen…eletion.py:agent_deletion)
    participant p24 as actor.created_at.isoformat
    participant p25 as blockers.append
    participant p26 as max
    participant p27 as sum
    p0->>p1: agent_deletion
    p1->>p2: lock_planning
    p1->>p3: _owned_rows
    p1->>p4: _protection
    p1->>p5: _count
    p1->>p6: _retained_references
    p1->>p7: _is_setup_receipt
    p1->>p8: AgentDeletionPreview
    p1->>p9: PlanningConflict
    p1->>p10: TaskEvent
    p2->>p11: current_command
    p2->>p12: internal_authority
    p1-->>p13: select (backend/app/services/agen…eletion.py:agent_deletion)(AgentActor)
    p1-->>p14: select(…).where (backend/app/services/agen…eletion.py:agent_deletion)(...)
    p1-->>p15: db.scalar (backend/app/services/agen…eletion.py:agent_deletion)(...)
    p1-->>p16: actor_query.with_for_update
    p1-->>p17: HTTPException(404, 'Agent no longer exists.')
    p1-->>p18: ProjectMembership.principal_id.in_(principal_ids)
    p1-->>p19: AgentTeamManagedObject.object_id.in_(...)
    p1-->>p20: select(…).where (backend/app/services/agen…tion.py:agent_deletion, 1)(binding_filter)
    p1-->>p13: select (backend/app/services/agen…eletion.py:agent_deletion)(AgentModelBinding.id)
    p1-->>p21: TaskEvent.task_id.is_(None)
    p1-->>p22: (…).one
    p1-->>p23: db.execute (backend/app/services/agen…eletion.py:agent_deletion)(select(...))
    p1-->>p13: select (backend/app/services/agen…eletion.py:agent_deletion)(_count(...), _count(...), _count(...), _count(...), _count(...), _count(...), _count(...))
    p1-->>p24: actor.created_at.isoformat
    p1-->>p25: blockers.append('task or activity history')
    p1-->>p26: max(counts)
    p1-->>p25: blockers.append('retained records')
    p1-->>p27: sum(...)
```

> Call sequence diagram shows 30 of 140 interactions; 110 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 39 (33 omitted); unresolved 12 of 75 (63 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/commands.py:current_command` | 4 | - | external | 2 |
| `backend/app/commands.py:current_command` | 4 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 3 | - | external | 2 |
| `backend/app/authority.py:internal_authority` | 9 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 3 | - | unresolved | 8 |
| `backend/app/commands.py:lock_planning` | 3 | [backend/app/commands.py](../modules/commands.md) | internal | 1 |
| `backend/app/services/agent_deletion.py:_owned_rows` | 26 | - | unresolved | 6 |
| `backend/app/services/agent_deletion.py:_owned_rows` | 26 | - | external | 2 |
> Omission summary shows 8 of 21 groups; 13 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 27; effect analysis evaluated: 20, partial: 1, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 21 source steps with known totals: observed: 124, emitted: 116, omitted: 8. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `archive_disabled_agent` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `agent_deletion` | `available` | `partial` | `available` | `34` | `26` | `8` |
| `lock_planning` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/commands.py:current_command)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `RuntimeError` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.execute (backend/app/commands.py:lock_planning)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `insert(…).values(…).on_conflict_do_nothing` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. archive_disabled_agent"]
    s2["2. agent_deletion"]
    s3["3. lock_planning"]
    s4["4. current_command"]
    s5["5. getattr"]
    s6["6. isinstance (backend/app/commands.py:current_command)"]
    s7["7. info.get"]
    s8["8. RuntimeError"]
    s9["9. internal_authority"]
    s10["10. db.info.get"]
    s11["11. db.execute (backend/app/commands.py:lock_planning)"]
    s12["12. insert(…).values(…).on_conflict_do_nothing"]
    s1 -->|"agent_deletion(db, actor_id, confirmation, operation='archive')"| s2
    s2 -->|"lock_planning(db, observe_only=True)"| s3
    s3 -->|"current_command(db)"| s4
    s4 -. "getattr(db, 'info', None)" .-> s5
    s4 -. "isinstance (backend/app/commands.py:current_command)(info, dict)" .-> s6
    s4 -. "info.get('command')" .-> s7
    s3 -. "RuntimeError('Shared planning requires a command transaction')" .-> s8
    s3 -->|"internal_authority(db)"| s9
    s9 -. "db.info.get('authority_internal', False)" .-> s10
    s3 -. "db.execute (backend/app/commands.py:lock_planning)(...)" .-> s11
    s3 -. "insert(…).values(…).on_conflict_do_nothing(data not statically known)" .-> s12
    b0["mutation blockers.append"]
    s2 -. "mutation blockers.append" .-> b0
    b1["mutation blockers.append"]
    s2 -. "mutation blockers.append" .-> b1
    b2["mutation blockers.append"]
    s2 -. "mutation blockers.append" .-> b2
    b3["mutation evidence.extend"]
    s2 -. "mutation evidence.extend" .-> b3
    b4["mutation blockers.append"]
    s2 -. "mutation blockers.append" .-> b4
    b5["mutation evidence.extend"]
    s2 -. "mutation evidence.extend" .-> b5
    b6["mutation db.add"]
    s2 -. "mutation db.add" .-> b6
    b7["mutation db.add"]
    s2 -. "mutation db.add" .-> b7
    click s1 "../modules/routers_team.md"
    click s2 "../modules/agent_deletion.md"
    click s3 "../modules/commands.md"
    click s4 "../modules/commands.md"
    click s9 "../modules/app_authority.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
    class b6 boundary
    class b7 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `archive_disabled_agent` | `actor_id: int`, `confirmation: TeamCleanupConfirmation`, `operator: Annotated[object, Depends(cleanup_operator)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | - | - | `...` |
| `agent_deletion` | `db: AsyncSession`, `actor_id: int`, `confirmation: TeamCleanupConfirmation \| None`, `operation` | `AgentActor`, `Principal`, `AgentModelBinding`, `AgentTeamTopologyMember`, `AgentTeamManagedObject`, `TaskEvent`, `TaskEvent`, `TaskEvent` | `actor.directory_archived_revision`, `event.actor_id`, `topology.revision` | `preview`, `preview`, `preview` |
| `lock_planning` | `db`, `expected`, `observe_only` | - | `state.planning_revision` | `revision` |
| `current_command` | `db` | - | - | `...` |
| `getattr` | - | - | - | - |
| `isinstance (backend/app/commands.py:current_command)` | - | - | - | - |
| `info.get` | - | - | - | - |
| `RuntimeError` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `db.execute (backend/app/commands.py:lock_planning)` | - | - | - | - |
| `insert(…).values(…).on_conflict_do_nothing` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| archive_disabled_agent | agent_deletion | 111 | `agent_deletion(db, actor_id, confirmation, operation='archive')` |
| agent_deletion | lock_planning | 85 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 79 | `current_command(db)` |
| current_command | getattr | 103 | `getattr(db, 'info', None)` |
| current_command | isinstance (backend/app/commands.py:current_command) | 104 | `isinstance(info, dict)` |
| current_command | info.get | 104 | `info.get('command')` |
| lock_planning | RuntimeError | 81 | `RuntimeError('Shared planning requires a command transaction')` |
| lock_planning | internal_authority | 88 | `internal_authority(db)` |
| internal_authority | db.info.get | 172 | `db.info.get('authority_internal', False)` |
| lock_planning | db.execute (backend/app/commands.py:lock_planning) | 89 | `db.execute(...)` |
| lock_planning | insert(…).values(…).on_conflict_do_nothing | 89 | `insert(PlanningState).values(id=1, revision=0).on_conflict_do_nothing(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `blockers.append` | `agent_deletion` | 114 |
| mutation | `blockers.append` | `agent_deletion` | 116 |
| mutation | `blockers.append` | `agent_deletion` | 132 |
| mutation | `evidence.extend` | `agent_deletion` | 133 |
| mutation | `blockers.append` | `agent_deletion` | 137 |
| mutation | `evidence.extend` | `agent_deletion` | 140 |
| mutation | `db.add` | `agent_deletion` | 153 |
| mutation | `db.add` | `agent_deletion` | 175 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `current_command` | `getattr` | 103 |
| external_call | `current_command` | `isinstance` | 104 |
| unresolved_call | `current_command` | `info.get` | 104 |
| external_call | `lock_planning` | `RuntimeError` | 81 |
| unresolved_call | `internal_authority` | `db.info.get` | 172 |
| unresolved_call | `lock_planning` | `db.execute` | 89 |
| unresolved_call | `lock_planning` | `insert(PlanningState).values(id=1, revision=0).on_conflict_do_nothing` | 89 |
| step_limit | `archive_disabled_agent` | `first 12 steps` | 0 |

## Behavior

This flow starts at `archive_disabled_agent` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

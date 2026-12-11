# apply_model_cleanup

**Entry point:** `apply_model_cleanup` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [model_catalog_cleanup](../modules/model_catalog_cleanup.md), [models_agent](../modules/models_agent.md), and 4 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [model_catalog_cleanup](../modules/model_catalog_cleanup.md)
- [models_agent](../modules/models_agent.md)
- [query_limits](../modules/query_limits.md)
- [routers_team](../modules/routers_team.md)
- [schemas_team](../modules/schemas_team.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as apply_model_cleanup
    participant p1 as model_cleanup
    participant p2 as lock_planning
    participant p3 as CollectionLimitExceededError
    participant p4 as _configuration
    participant p5 as ModelCleanupDuplicate
    participant p6 as ModelCleanupPreview
    participant p7 as PlanningConflict
    participant p8 as utc_now
    participant p9 as TaskEvent
    participant p10 as current_command
    participant p11 as internal_authority
    participant p12 as select
    participant p13 as select(…).where(…).order_by
    participant p14 as select(…).where (backend/app/services/mode…_cleanup.py:model_cleanup)
    participant p15 as AgentModelCatalogEntry.archived_at.is_
    participant p16 as query.with_for_update
    participant p17 as list
    participant p18 as db.scalars
    participant p19 as query.limit
    participant p20 as len
    participant p21 as select(…).join(…).where(…).order_by
    participant p22 as select(…).join(…).where
    participant p23 as select(…).join
    participant p24 as AgentModelBinding.model_catalog_id.in_
    participant p25 as AgentModelBinding.archived_at.is_
    participant p26 as bindings_query.with_for_update
    participant p27 as (…).all
    participant p28 as db.execute (backend/app/services/mode…_cleanup.py:model_cleanup)
    participant p29 as bindings_query.limit
    p0->>p1: model_cleanup
    p1->>p2: lock_planning
    p1->>p3: CollectionLimitExceededError
    p1->>p4: _configuration
    p1->>p5: ModelCleanupDuplicate
    p1->>p6: ModelCleanupPreview
    p1->>p7: PlanningConflict
    p1->>p8: utc_now
    p1->>p9: TaskEvent
    p2->>p10: current_command
    p2->>p11: internal_authority
    p1-->>p12: select(AgentModelCatalogEntry)
    p1-->>p13: select(…).where(…).order_by(AgentModelCatalogEntry.id)
    p1-->>p14: select(…).where (backend/app/services/mode…_cleanup.py:model_cleanup)(AgentModelCatalogEntry.archived_at.is_(...))
    p1-->>p15: AgentModelCatalogEntry.archived_at.is_(None)
    p1-->>p16: query.with_for_update
    p1-->>p17: list(...)
    p1-->>p18: db.scalars(query.limit(...))
    p1-->>p19: query.limit(...)
    p1-->>p20: len(entries)
    p1-->>p21: select(…).join(…).where(…).order_by(AgentModelBinding.id)
    p1-->>p22: select(…).join(…).where(AgentModelBinding.model_catalog_id.in_(...), AgentModelBinding.archived_at.is_(...))
    p1-->>p23: select(…).join(AgentActor, ...)
    p1-->>p12: select(AgentModelBinding, AgentActor.enabled, AgentActor.lifecycle_state)
    p1-->>p24: AgentModelBinding.model_catalog_id.in_(by_id)
    p1-->>p25: AgentModelBinding.archived_at.is_(None)
    p1-->>p26: bindings_query.with_for_update
    p1-->>p27: (…).all
    p1-->>p28: db.execute (backend/app/services/mode…_cleanup.py:model_cleanup)(bindings_query.limit(...))
    p1-->>p29: bindings_query.limit(...)
```

> Call sequence diagram shows 30 of 110 interactions; 80 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 32 (28 omitted); unresolved 15 of 63 (48 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/commands.py:current_command` | 4 | - | external | 2 |
| `backend/app/commands.py:current_command` | 4 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 3 | - | external | 2 |
| `backend/app/authority.py:internal_authority` | 9 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 3 | - | unresolved | 8 |
| `backend/app/commands.py:lock_planning` | 3 | [backend/app/commands.py](../modules/commands.md) | internal | 1 |
| `backend/app/services/model_catalog_cleanup.py:model_cleanup` | 2 | - | external | 17 |
| `backend/app/services/model_catalog_cleanup.py:model_cleanup` | 2 | [backend/app/query_limits.py](../modules/query_limits.md) | internal | 1 |
> Omission summary shows 8 of 13 groups; 5 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 16; effect analysis evaluated: 8, partial: 0, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 47, emitted: 47, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `apply_model_cleanup` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `model_cleanup` | `available` | `evaluated` | `available` | `25` | `25` | `0` |
| `lock_planning` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `RuntimeError` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.execute (backend/app/commands.py:lock_planning)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `insert(…).values(…).on_conflict_do_nothing` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. apply_model_cleanup"]
    s2["2. model_cleanup"]
    s3["3. lock_planning"]
    s4["4. current_command"]
    s5["5. getattr"]
    s6["6. isinstance"]
    s7["7. info.get"]
    s8["8. RuntimeError"]
    s9["9. internal_authority"]
    s10["10. db.info.get"]
    s11["11. db.execute (backend/app/commands.py:lock_planning)"]
    s12["12. insert(…).values(…).on_conflict_do_nothing"]
    s1 -->|"model_cleanup(db, confirmation)"| s2
    s2 -->|"lock_planning(db, observe_only=True)"| s3
    s3 -->|"current_command(db)"| s4
    s4 -. "getattr(db, 'info', None)" .-> s5
    s4 -. "isinstance(info, dict)" .-> s6
    s4 -. "info.get('command')" .-> s7
    s3 -. "RuntimeError('Shared planning requires a command transaction')" .-> s8
    s3 -->|"internal_authority(db)"| s9
    s9 -. "db.info.get('authority_internal', False)" .-> s10
    s3 -. "db.execute (backend/app/commands.py:lock_planning)(...)" .-> s11
    s3 -. "insert(…).values(…).on_conflict_do_nothing(data not statically known)" .-> s12
    b0["mutation configured.update"]
    s2 -. "mutation configured.update" .-> b0
    b1["mutation disabled.append"]
    s2 -. "mutation disabled.append" .-> b1
    b2["mutation duplicates.append"]
    s2 -. "mutation duplicates.append" .-> b2
    b3["mutation removed.add"]
    s2 -. "mutation removed.add" .-> b3
    b4["mutation blockers.append"]
    s2 -. "mutation blockers.append" .-> b4
    b5["mutation blockers.append"]
    s2 -. "mutation blockers.append" .-> b5
    b6["mutation blockers.append"]
    s2 -. "mutation blockers.append" .-> b6
    b7["mutation db.add"]
    s2 -. "mutation db.add" .-> b7
    click s1 "../modules/routers_team.md"
    click s2 "../modules/model_catalog_cleanup.md"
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
| `apply_model_cleanup` | `confirmation: TeamCleanupConfirmation`, `operator: Annotated[object, Depends(cleanup_operator)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | - | - | `...` |
| `model_cleanup` | `db: AsyncSession`, `confirmation: TeamCleanupConfirmation \| None` | `AgentModelCatalogEntry`, `MAX_BOUNDED_LIST_ITEMS`, `MAX_BOUNDED_LIST_ITEMS`, `MAX_BOUNDED_LIST_ITEMS`, `AgentModelBinding`, `MAX_BOUNDED_LIST_ITEMS`, `MAX_BOUNDED_LIST_ITEMS` | `binding.enabled`, `binding.is_default`, `binding.revision`, `entry.enabled`, `entry.archived_at`, `entry.revision` | `preview`, `preview` |
| `lock_planning` | `db`, `expected`, `observe_only` | - | `state.planning_revision` | `revision` |
| `current_command` | `db` | - | - | `...` |
| `getattr` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `info.get` | - | - | - | - |
| `RuntimeError` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `db.execute (backend/app/commands.py:lock_planning)` | - | - | - | - |
| `insert(…).values(…).on_conflict_do_nothing` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| apply_model_cleanup | model_cleanup | 130 | `model_cleanup(db, confirmation)` |
| model_cleanup | lock_planning | 32 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 79 | `current_command(db)` |
| current_command | getattr | 103 | `getattr(db, 'info', None)` |
| current_command | isinstance | 104 | `isinstance(info, dict)` |
| current_command | info.get | 104 | `info.get('command')` |
| lock_planning | RuntimeError | 81 | `RuntimeError('Shared planning requires a command transaction')` |
| lock_planning | internal_authority | 88 | `internal_authority(db)` |
| internal_authority | db.info.get | 172 | `db.info.get('authority_internal', False)` |
| lock_planning | db.execute (backend/app/commands.py:lock_planning) | 89 | `db.execute(...)` |
| lock_planning | insert(…).values(…).on_conflict_do_nothing | 89 | `insert(PlanningState).values(id=1, revision=0).on_conflict_do_nothing(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `configured.update` | `model_cleanup` | 50 |
| mutation | `disabled.append` | `model_cleanup` | 62 |
| mutation | `duplicates.append` | `model_cleanup` | 71 |
| mutation | `removed.add` | `model_cleanup` | 72 |
| mutation | `blockers.append` | `model_cleanup` | 74 |
| mutation | `blockers.append` | `model_cleanup` | 76 |
| mutation | `blockers.append` | `model_cleanup` | 85 |
| mutation | `db.add` | `model_cleanup` | 113 |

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
| step_limit | `apply_model_cleanup` | `first 12 steps` | 0 |

## Behavior

This flow starts at `apply_model_cleanup` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

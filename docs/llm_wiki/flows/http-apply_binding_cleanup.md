# apply_binding_cleanup

**Entry point:** `apply_binding_cleanup` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [model_binding_cleanup](../modules/model_binding_cleanup.md), [models_agent](../modules/models_agent.md), and 4 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [model_binding_cleanup](../modules/model_binding_cleanup.md)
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
    participant p0 as apply_binding_cleanup
    participant p1 as binding_cleanup
    participant p2 as lock_planning
    participant p3 as CollectionLimitExceededError
    participant p4 as BindingCleanupAgent
    participant p5 as BindingCleanupPreview
    participant p6 as PlanningConflict
    participant p7 as utc_now
    participant p8 as TaskEvent
    participant p9 as current_command
    participant p10 as internal_authority
    participant p11 as select
    participant p12 as select(…).join(…).join(…).where(…).order_by(…).limit
    participant p13 as select(…).join(…).join(…).where(…).order_by
    participant p14 as select(…).join(…).join(…).where
    participant p15 as select(…).join(…).join
    participant p16 as select(…).join
    participant p17 as AgentActor.enabled.is_
    participant p18 as AgentModelBinding.archived_at.is_
    participant p19 as query.with_for_update
    participant p20 as (…).all
    participant p21 as db.execute (backend/app/services/mode…cleanup.py:binding_cleanup)
    participant p22 as len
    participant p23 as int
    participant p24 as binding_ids.append
    participant p25 as evidence.append
    participant p26 as db.scalar (backend/app/services/mode…cleanup.py:binding_cleanup)
    participant p27 as select(…).where(…).limit (backend/app/services/mode…anup.py:binding_cleanup, 1)
    participant p28 as select(…).where (backend/app/services/mode…anup.py:binding_cleanup, 1)
    participant p29 as AgentTaskAssignment.model_binding_id.in_
    p0->>p1: binding_cleanup
    p1->>p2: lock_planning
    p1->>p3: CollectionLimitExceededError
    p1->>p4: BindingCleanupAgent
    p1->>p5: BindingCleanupPreview
    p1->>p6: PlanningConflict
    p1->>p7: utc_now
    p1->>p8: TaskEvent
    p2->>p9: current_command
    p2->>p10: internal_authority
    p1-->>p11: select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at)
    p1-->>p12: select(…).join(…).join(…).where(…).order_by(…).limit(...)
    p1-->>p13: select(…).join(…).join(…).where(…).order_by(AgentModelBinding.actor_id, AgentModelBinding.id)
    p1-->>p14: select(…).join(…).join(…).where(AgentActor.enabled.is_(...), ..., AgentModelBinding.archived_at.is_(...))
    p1-->>p15: select(…).join(…).join(AgentModelCatalogEntry, ...)
    p1-->>p16: select(…).join(AgentActor, ...)
    p1-->>p17: AgentActor.enabled.is_(False)
    p1-->>p18: AgentModelBinding.archived_at.is_(None)
    p1-->>p19: query.with_for_update
    p1-->>p20: (…).all
    p1-->>p21: db.execute (backend/app/services/mode…cleanup.py:binding_cleanup)(query)
    p1-->>p22: len(rows)
    p1-->>p23: int(...)
    p1-->>p24: binding_ids.append(binding.id)
    p1-->>p25: evidence.append((...))
    p1-->>p26: db.scalar (backend/app/services/mode…cleanup.py:binding_cleanup)(...)
    p1-->>p27: select(…).where(…).limit (backend/app/services/mode…anup.py:binding_cleanup, 1)(1)
    p1-->>p28: select(…).where (backend/app/services/mode…anup.py:binding_cleanup, 1)(AgentTaskAssignment.model_binding_id.in_(...), AgentTaskAssignment.state.in_(...))
    p1-->>p11: select(AgentTaskAssignment.id)
    p1-->>p29: AgentTaskAssignment.model_binding_id.in_(binding_ids)
```

> Call sequence diagram shows 30 of 64 interactions; 34 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 16 (12 omitted); unresolved 16 of 36 (20 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/commands.py:current_command` | 12 | - | external | 2 |
| `backend/app/commands.py:current_command` | 12 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 11 | - | external | 2 |
| `backend/app/authority.py:internal_authority` | 17 | - | unresolved | 1 |
| `backend/app/commands.py:lock_planning` | 11 | - | unresolved | 8 |
| `backend/app/commands.py:lock_planning` | 11 | [backend/app/commands.py](../modules/commands.md) | internal | 1 |
| `backend/app/services/model_binding_cleanup.py:binding_cleanup` | 2 | - | unresolved | 10 |
| `backend/app/services/model_binding_cleanup.py:binding_cleanup` | 2 | - | external | 7 |
> Omission summary shows 8 of 10 groups; 2 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 13; effect analysis evaluated: 6, partial: 0, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 31, emitted: 31, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `apply_binding_cleanup` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `binding_cleanup` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `select(…).join(…).join(…).where(…).order_by(…).limit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).join(…).join(…).where(…).order_by` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).join(…).join(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).join(…).join` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).join` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentActor.enabled.is_` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentModelBinding.archived_at.is_` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `lock_planning` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `current_command` | `available` | `evaluated` | `available` | `2` | `2` | `0` |

```mermaid
flowchart LR
    s1["1. apply_binding_cleanup"]
    s2["2. binding_cleanup"]
    s3["3. select(…).join(…).join(…).where(…).order_by(…).limit"]
    s4["4. select(…).join(…).join(…).where(…).order_by"]
    s5["5. select(…).join(…).join(…).where"]
    s6["6. select(…).join(…).join"]
    s7["7. select(…).join"]
    s8["8. select"]
    s9["9. AgentActor.enabled.is_"]
    s10["10. AgentModelBinding.archived_at.is_"]
    s11["11. lock_planning"]
    s12["12. current_command"]
    s1 -->|"binding_cleanup(db, confirmation)"| s2
    s2 -. "select(…).join(…).join(…).where(…).order_by(…).limit(...)" .-> s3
    s2 -. "select(…).join(…).join(…).where(…).order_by(AgentModelBinding.actor_id, AgentModelBinding.id)" .-> s4
    s2 -. "select(…).join(…).join(…).where(AgentActor.enabled.is_(...), ..., AgentModelBinding.archived_at.is_(...))" .-> s5
    s2 -. "select(…).join(…).join(AgentModelCatalogEntry, ...)" .-> s6
    s2 -. "select(…).join(AgentActor, ...)" .-> s7
    s2 -. "select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at)" .-> s8
    s2 -. "AgentActor.enabled.is_(False)" .-> s9
    s2 -. "AgentModelBinding.archived_at.is_(None)" .-> s10
    s2 -->|"lock_planning(db, observe_only=True)"| s11
    s11 -->|"current_command(db)"| s12
    b0["mutation binding_ids.append"]
    s2 -. "mutation binding_ids.append" .-> b0
    b1["mutation evidence.append"]
    s2 -. "mutation evidence.append" .-> b1
    b2["mutation db.add"]
    s2 -. "mutation db.add" .-> b2
    click s1 "../modules/routers_team.md"
    click s2 "../modules/model_binding_cleanup.md"
    click s11 "../modules/commands.md"
    click s12 "../modules/commands.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `apply_binding_cleanup` | `confirmation: TeamCleanupConfirmation`, `operator: Annotated[object, Depends(cleanup_operator)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | - | - | `...` |
| `binding_cleanup` | `db: AsyncSession`, `confirmation: TeamCleanupConfirmation \| None` | `MAX_BOUNDED_LIST_ITEMS`, `MAX_BOUNDED_LIST_ITEMS`, `MAX_BOUNDED_LIST_ITEMS` | `agents[...]`, `binding.enabled`, `binding.is_default`, `binding.archived_at`, `binding.revision` | `preview`, `preview` |
| `select(…).join(…).join(…).where(…).order_by(…).limit` | - | - | - | - |
| `select(…).join(…).join(…).where(…).order_by` | - | - | - | - |
| `select(…).join(…).join(…).where` | - | - | - | - |
| `select(…).join(…).join` | - | - | - | - |
| `select(…).join` | - | - | - | - |
| `select` | - | - | - | - |
| `AgentActor.enabled.is_` | - | - | - | - |
| `AgentModelBinding.archived_at.is_` | - | - | - | - |
| `lock_planning` | `db`, `expected`, `observe_only` | - | `state.planning_revision` | `revision` |
| `current_command` | `db` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| apply_binding_cleanup | binding_cleanup | 149 | `binding_cleanup(db, confirmation)` |
| binding_cleanup | select(…).join(…).join(…).where(…).order_by(…).limit | 19 | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join(AgentActor, AgentActor.id == AgentModelBinding.actor_id).join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id).where(AgentActor.enabled.is_(False), AgentActor.lifecycle_state == 'disabled', AgentModelBinding.archived_at.is_(None)).order_by(AgentModelBinding.actor_id, AgentModelBinding.id).limit(...)` |
| binding_cleanup | select(…).join(…).join(…).where(…).order_by | 19 | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join(AgentActor, AgentActor.id == AgentModelBinding.actor_id).join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id).where(AgentActor.enabled.is_(False), AgentActor.lifecycle_state == 'disabled', AgentModelBinding.archived_at.is_(None)).order_by(AgentModelBinding.actor_id, AgentModelBinding.id)` |
| binding_cleanup | select(…).join(…).join(…).where | 19 | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join(AgentActor, AgentActor.id == AgentModelBinding.actor_id).join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id).where(AgentActor.enabled.is_(...), ..., AgentModelBinding.archived_at.is_(...))` |
| binding_cleanup | select(…).join(…).join | 19 | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join(AgentActor, AgentActor.id == AgentModelBinding.actor_id).join(AgentModelCatalogEntry, ...)` |
| binding_cleanup | select(…).join | 19 | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join(AgentActor, ...)` |
| binding_cleanup | select | 19 | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at)` |
| binding_cleanup | AgentActor.enabled.is_ | 22 | `AgentActor.enabled.is_(False)` |
| binding_cleanup | AgentModelBinding.archived_at.is_ | 23 | `AgentModelBinding.archived_at.is_(None)` |
| binding_cleanup | lock_planning | 28 | `lock_planning(db, observe_only=True)` |
| lock_planning | current_command | 79 | `current_command(db)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `binding_ids.append` | `binding_cleanup` | 43 |
| mutation | `evidence.append` | `binding_cleanup` | 44 |
| mutation | `db.add` | `binding_cleanup` | 70 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `binding_cleanup` | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join(AgentActor, AgentActor.id == AgentModelBinding.actor_id).join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id).where(AgentActor.enabled.is_(False), AgentActor.lifecycle_state == 'disabled', AgentModelBinding.archived_at.is_(None)).order_by(AgentModelBinding.actor_id, AgentModelBinding.id).limit` | 19 |
| unresolved_call | `binding_cleanup` | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join(AgentActor, AgentActor.id == AgentModelBinding.actor_id).join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id).where(AgentActor.enabled.is_(False), AgentActor.lifecycle_state == 'disabled', AgentModelBinding.archived_at.is_(None)).order_by` | 19 |
| unresolved_call | `binding_cleanup` | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join(AgentActor, AgentActor.id == AgentModelBinding.actor_id).join(AgentModelCatalogEntry, AgentModelCatalogEntry.id == AgentModelBinding.model_catalog_id).where` | 19 |
| unresolved_call | `binding_cleanup` | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join(AgentActor, AgentActor.id == AgentModelBinding.actor_id).join` | 19 |
| unresolved_call | `binding_cleanup` | `select(AgentModelBinding, AgentActor.name, AgentModelCatalogEntry.archived_at).join` | 19 |
| external_call | `binding_cleanup` | `select` | 19 |
| unresolved_call | `binding_cleanup` | `AgentActor.enabled.is_` | 22 |
| unresolved_call | `binding_cleanup` | `AgentModelBinding.archived_at.is_` | 23 |
| step_limit | `apply_binding_cleanup` | `first 12 steps` | 0 |

## Behavior

This flow starts at `apply_binding_cleanup` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

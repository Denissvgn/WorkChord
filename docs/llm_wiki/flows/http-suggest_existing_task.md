# suggest_existing_task

**Entry point:** `suggest_existing_task` (`http`)
**Source:** [routers_llm](../modules/routers_llm.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), and 5 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [query_limits](../modules/query_limits.md)
- [routers_llm](../modules/routers_llm.md)
- [task_hierarchy_service](../modules/task_hierarchy_service.md)
- [task_service](../modules/task_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as suggest_existing_task
    participant p1 as TaskService.get_by_id
    participant p2 as _record_authoring_call
    participant p3 as TaskService
    participant p4 as _task_ai_context_pack
    participant p5 as acting_principal_id
    participant p6 as TaskService._load_iteration_tree
    participant p7 as TaskHierarchyService._load_iteration_tree
    participant p8 as local_work_profile
    participant p9 as require_identity_writes
    participant p10 as get_settings
    participant p11 as internal_authority
    participant p12 as CommandAudit
    participant p13 as TaskHierarchyService
    participant p14 as Principal
    participant p15 as IdentitySubject
    participant p16 as MaintenanceModeError
    participant p17 as CollectionLimitExceededError
    participant p18 as TaskHierarchyService._task_graph_query
    participant p19 as Settings
    participant p20 as HTTPException
    participant p21 as llm_service.suggest_task
    participant p22 as (…).first
    participant p23 as data.model_dump
    participant p24 as db.rollback
    participant p25 as self.db.execute (backend/app/services/task….py:TaskService.get_by_id)
    participant p26 as context.update
    participant p27 as db.info.get (backend/app/routers/llm.py:_record_authoring_call)
    participant p28 as select(…).where (backend/app/services/task….py:TaskService.get_by_id)
    participant p29 as db.get (backend/app/routers/llm.py:_task_ai_context_pack)
    participant p30 as select (backend/app/services/task….py:TaskService.get_by_id)
    p0->>p1: TaskService.get_by_id
    p0->>p2: _record_authoring_call
    p0->>p3: TaskService
    p0->>p4: _task_ai_context_pack
    p2->>p5: acting_principal_id
    p1->>p6: TaskService._load_iteration_tree
    p6->>p7: TaskHierarchyService._load_iteration_tree
    p5->>p8: local_work_profile
    p5->>p9: require_identity_writes
    p9->>p10: get_settings
    p2->>p11: internal_authority
    p2->>p12: CommandAudit
    p6->>p13: TaskHierarchyService
    p5->>p14: Principal
    p5->>p15: IdentitySubject
    p9->>p16: MaintenanceModeError
    p7->>p17: CollectionLimitExceededError
    p7->>p18: TaskHierarchyService._task_graph_query
    p10->>p19: Settings
    p0-->>p20: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p21: llm_service.suggest_task(context_pack)
    p1-->>p22: (…).first
    p4-->>p23: data.model_dump
    p2-->>p24: db.rollback
    p1-->>p25: self.db.execute (backend/app/services/task….py:TaskService.get_by_id)(...)
    p4-->>p26: context.update({...})
    p2-->>p27: db.info.get (backend/app/routers/llm.py:_record_authoring_call)('authority')
    p1-->>p28: select(…).where (backend/app/services/task….py:TaskService.get_by_id)(...)
    p4-->>p29: db.get (backend/app/routers/llm.py:_task_ai_context_pack)(Project, project_id)
    p1-->>p30: select (backend/app/services/task….py:TaskService.get_by_id)(Task.iteration_id, Task.project_id)
```

> Call sequence diagram shows 30 of 106 interactions; 76 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 26 (24 omitted); unresolved 9 of 57 (48 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._load_iteration_tree` | 9 | - | unresolved | 20 |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._load_iteration_tree` | 9 | - | external | 11 |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._task_graph_query` | 19 | - | unresolved | 6 |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._task_graph_query` | 19 | - | external | 8 |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._load_iteration_tree` | 9 | [backend/app/query_limits.py](../modules/query_limits.md) | internal | 1 |
| `backend/app/services/task_service.py:TaskService.get_by_id` | 3 | - | unresolved | 1 |
| `backend/app/routers/llm.py:_task_ai_context_pack` | 61 | - | unresolved | 7 |
| `backend/app/routers/llm.py:_task_ai_context_pack` | 61 | - | external | 1 |
> Omission summary shows 8 of 16 groups; 8 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 24; effect analysis evaluated: 17, partial: 0, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 17 source steps with known totals: observed: 81, emitted: 81, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `suggest_existing_task` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `TaskService` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `TaskService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `(…).first` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.db.execute (backend/app/services/task….py:TaskService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/task….py:TaskService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/task….py:TaskService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskService._load_iteration_tree` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `TaskHierarchyService._load_iteration_tree` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `select(…).where(…).limit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/task…vice._load_iteration_tree)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/task…vice._load_iteration_tree)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. suggest_existing_task"]
    s2["2. TaskService"]
    s3["3. TaskService.get_by_id"]
    s4["4. (…).first"]
    s5["5. self.db.execute (backend/app/services/task….py:TaskService.get_by_id)"]
    s6["6. select(…).where (backend/app/services/task….py:TaskService.get_by_id)"]
    s7["7. select (backend/app/services/task….py:TaskService.get_by_id)"]
    s8["8. TaskService._load_iteration_tree"]
    s9["9. TaskHierarchyService._load_iteration_tree"]
    s10["10. select(…).where(…).limit"]
    s11["11. select(…).where (backend/app/services/task…vice._load_iteration_tree)"]
    s12["12. select (backend/app/services/task…vice._load_iteration_tree)"]
    s1 -->|"TaskService(db)"| s2
    s1 -->|"TaskService.get_by_id(task_id)"| s3
    s3 -. "(…).first(data not statically known)" .-> s4
    s3 -. "self.db.execute (backend/app/services/task….py:TaskService.get_by_id)(...)" .-> s5
    s3 -. "select(…).where (backend/app/services/task….py:TaskService.get_by_id)(...)" .-> s6
    s3 -. "select (backend/app/services/task….py:TaskService.get_by_id)(Task.iteration_id, Task.project_id)" .-> s7
    s3 -->|"TaskService._load_iteration_tree(row.iteration_id, project_id=row.project_id)"| s8
    s8 -->|"TaskHierarchyService._load_iteration_tree(iteration_id, max_tasks=max_tasks, project_id=project_id)"| s9
    s9 -. "select(…).where(…).limit(...)" .-> s10
    s9 -. "select(…).where (backend/app/services/task…vice._load_iteration_tree)(..., ...)" .-> s11
    s9 -. "select (backend/app/services/task…vice._load_iteration_tree)(Task.id)" .-> s12
    b0["mutation roots.append"]
    s9 -. "mutation roots.append" .-> b0
    b1["mutation roots.sort"]
    s9 -. "mutation roots.sort" .-> b1
    click s1 "../modules/routers_llm.md"
    click s2 "../modules/task_service.md"
    click s3 "../modules/task_service.md"
    click s8 "../modules/task_service.md"
    click s9 "../modules/task_hierarchy_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `suggest_existing_task` | `task_id: int`, `data: TaskAISuggestRequest`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `llm_service: Annotated[LLMService, Depends(get_llm_service)]` | `status` | - | `...` |
| `TaskService` | `db: AsyncSession` | - | `self.db`, `self.agent_capability_slugs`, `self._status_service`, `self._import_service` | - |
| `TaskService.get_by_id` | `task_id: int` | - | - | `None`, `tasks_by_id.get(...)` |
| `(…).first` | - | - | - | - |
| `self.db.execute (backend/app/services/task….py:TaskService.get_by_id)` | - | - | - | - |
| `select(…).where (backend/app/services/task….py:TaskService.get_by_id)` | - | - | - | - |
| `select (backend/app/services/task….py:TaskService.get_by_id)` | - | - | - | - |
| `TaskService._load_iteration_tree` | `iteration_id: int`, `max_tasks: int`, `project_id: int \| None` | - | - | `...` |
| `TaskHierarchyService._load_iteration_tree` | `iteration_id: int`, `max_tasks: int`, `project_id: int \| None` | `TaskDependency` | - | `(...)` |
| `select(…).where(…).limit` | - | - | - | - |
| `select(…).where (backend/app/services/task…vice._load_iteration_tree)` | - | - | - | - |
| `select (backend/app/services/task…vice._load_iteration_tree)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| suggest_existing_task | TaskService | 281 | `TaskService(db)` |
| suggest_existing_task | TaskService.get_by_id | 282 | `task_service.get_by_id(task_id)` |
| TaskService.get_by_id | (…).first | 623 | `(await self.db.execute(select(Task.iteration_id, Task.project_id).where(Task.id == task_id))).first(data not statically known)` |
| TaskService.get_by_id | self.db.execute (backend/app/services/task….py:TaskService.get_by_id) | 623 | `self.db.execute(...)` |
| TaskService.get_by_id | select(…).where (backend/app/services/task….py:TaskService.get_by_id) | 623 | `select(Task.iteration_id, Task.project_id).where(...)` |
| TaskService.get_by_id | select (backend/app/services/task….py:TaskService.get_by_id) | 623 | `select(Task.iteration_id, Task.project_id)` |
| TaskService.get_by_id | TaskService._load_iteration_tree | 626 | `self._load_iteration_tree(row.iteration_id, project_id=row.project_id)` |
| TaskService._load_iteration_tree | TaskHierarchyService._load_iteration_tree | 614 | `TaskHierarchyService(self.db, self.load_owner_names)._load_iteration_tree(iteration_id, max_tasks=max_tasks, project_id=project_id)` |
| TaskHierarchyService._load_iteration_tree | select(…).where(…).limit | 46 | `select(Task.id).where(Task.iteration_id == iteration_id, *([Task.project_id == project_id] if iteration_id is None else [])).limit(...)` |
| TaskHierarchyService._load_iteration_tree | select(…).where (backend/app/services/task…vice._load_iteration_tree) | 46 | `select(Task.id).where(..., ...)` |
| TaskHierarchyService._load_iteration_tree | select (backend/app/services/task…vice._load_iteration_tree) | 46 | `select(Task.id)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `roots.append` | `TaskHierarchyService._load_iteration_tree` | 109 |
| mutation | `roots.sort` | `TaskHierarchyService._load_iteration_tree` | 122 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `TaskService.get_by_id` | `(await self.db.execute(select(Task.iteration_id, Task.project_id).where(Task.id == task_id))).first` | 623 |
| unresolved_call | `TaskService.get_by_id` | `self.db.execute` | 623 |
| unresolved_call | `TaskService.get_by_id` | `select(Task.iteration_id, Task.project_id).where` | 623 |
| external_call | `TaskService.get_by_id` | `select` | 623 |
| unresolved_call | `TaskHierarchyService._load_iteration_tree` | `select(Task.id).where(Task.iteration_id == iteration_id, *([Task.project_id == project_id] if iteration_id is None else [])).limit` | 46 |
| unresolved_call | `TaskHierarchyService._load_iteration_tree` | `select(Task.id).where` | 46 |
| external_call | `TaskHierarchyService._load_iteration_tree` | `select` | 46 |
| step_limit | `suggest_existing_task` | `first 12 steps` | 0 |

## Behavior

This flow starts at `suggest_existing_task` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

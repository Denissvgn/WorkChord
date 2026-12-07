# repair_hierarchy

**Entry point:** `repair_hierarchy` (`http`)
**Source:** [snapshots](../modules/snapshots.md)
**Modules touched:** [authority](../modules/authority.md), [hierarchy_repair_service](../modules/hierarchy_repair_service.md), [http_authority](../modules/http_authority.md), [query_limits](../modules/query_limits.md), and 4 more

**Complete modules touched:**

- [authority](../modules/authority.md)
- [hierarchy_repair_service](../modules/hierarchy_repair_service.md)
- [http_authority](../modules/http_authority.md)
- [query_limits](../modules/query_limits.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [snapshots](../modules/snapshots.md)
- [task_status_service](../modules/task_status_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as repair_hierarchy
    participant p1 as HierarchyRepairService.audit
    participant p2 as HierarchyRepairService
    participant p3 as require_operator
    participant p4 as scoped_metric_tasks
    participant p5 as task_signals
    participant p6 as require_workspace_admin_authority
    participant p7 as working_today
    participant p8 as TaskStatusService.derive_parent_status
    participant p9 as effective_work_flags
    participant p10 as CollectionLimitExceededError
    participant p11 as is_workspace_admin
    participant p12 as AuthorityError
    participant p13 as as_utc
    participant p14 as utc_now
    participant p15 as ValueError (backend/app/services/hier…erarchyRepairService.audit)
    participant p16 as service.repair
    participant p17 as children.setdefault(…).append
    participant p18 as children.setdefault
    participant p19 as sorted
    participant p20 as by_id.get (backend/app/services/hier…erarchyRepairService.audit)
    participant p21 as issues.append
    participant p22 as seen.add (backend/app/services/hier…erarchyRepairService.audit)
    participant p23 as children.get
    participant p24 as min
    participant p25 as any
    participant p26 as {'priority': priority, 'is_summary': True, 'effort_days': 0.0, 'effort_hours': 0.0, 'assignee_id': None}.items
    participant p27 as getattr (backend/app/services/hier…erarchyRepairService.audit)
    p0->>p1: HierarchyRepairService.audit
    p0->>p2: HierarchyRepairService
    p1->>p3: require_operator
    p1->>p4: scoped_metric_tasks
    p1->>p5: task_signals
    p3->>p6: require_workspace_admin_authority
    p5->>p7: working_today
    p1->>p8: TaskStatusService.derive_parent_status
    p1->>p9: effective_work_flags
    p4->>p10: CollectionLimitExceededError
    p6->>p11: is_workspace_admin
    p6->>p12: AuthorityError
    p7->>p13: as_utc
    p7->>p14: utc_now
    p1-->>p15: ValueError (backend/app/services/hier…erarchyRepairService.audit)('Repair limit must be between 1 and 500')
    p0-->>p16: service.repair(…)
    p1-->>p17: children.setdefault(…).append(task)
    p1-->>p18: children.setdefault(task.parent_id, [...])
    p1-->>p19: sorted(tasks, key=...)
    p1-->>p20: by_id.get (backend/app/services/hier…erarchyRepairService.audit)(task.parent_id)
    p1-->>p21: issues.append('Parent scope is missing or inconsistent operator reconciliation required')
    p1-->>p21: issues.append('Hierarchy cycle requires explicit reconciliation')
    p1-->>p22: seen.add (backend/app/services/hier…erarchyRepairService.audit)(ancestor)
    p1-->>p23: children.get(task.id, [...])
    p1-->>p24: min(...)
    p1-->>p25: any(...)
    p1-->>p21: issues.append('Closed roll-up has unknown acceptance provenance do not promote automatically')
    p1-->>p26: {'priority': priority, 'is_summary': True, 'effort_days': 0.0, 'effort_hours': 0.0, 'assignee_id': None}.items
    p1-->>p27: getattr (backend/app/services/hier…erarchyRepairService.audit)(task, field)
    p1-->>p25: any(...)
```

> Call sequence diagram shows 30 of 78 interactions; 48 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 37 (31 omitted); unresolved 10 of 25 (15 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 5 | [backend/app/authority.py](../modules/authority.md) | internal | 1 |
| `backend/app/authority.py:require_operator` | 4 | - | unresolved | 1 |
| `backend/app/services/work_metrics.py:scoped_metric_tasks` | 11 | - | external | 3 |
| `backend/app/services/work_metrics.py:scoped_metric_tasks` | 11 | - | unresolved | 6 |
| `backend/app/services/task_status_service.py:TaskStatusService.derive_parent_status` | 30 | - | external | 6 |
| `backend/app/services/work_metrics.py:working_today` | 40 | - | unresolved | 2 |
| `backend/app/utils/time.py:as_utc` | 43 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 46 | - | external | 1 |
> Omission summary shows 8 of 15 groups; 7 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 17; effect analysis evaluated: 12, partial: 1, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 13 source steps with known totals: observed: 76, emitted: 74, omitted: 2. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `repair_hierarchy` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HierarchyRepairService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `HierarchyRepairService.audit` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `require_operator` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ValueError (backend/app/services/hier…erarchyRepairService.audit)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `scoped_metric_tasks` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. repair_hierarchy"]
    s2["2. HierarchyRepairService"]
    s3["3. HierarchyRepairService.audit"]
    s4["4. require_operator"]
    s5["5. require_workspace_admin_authority"]
    s6["6. is_workspace_admin"]
    s7["7. AuthorityError"]
    s8["8. AuthorityError"]
    s9["9. db.info.get"]
    s10["10. ValueError (backend/app/services/hier…erarchyRepairService.audit)"]
    s11["11. scoped_metric_tasks"]
    s12["12. select"]
    s1 -->|"HierarchyRepairService(db)"| s2
    s1 -->|"HierarchyRepairService.audit(iteration_id, after_id=data.after_id, limit=data.limit)"| s3
    s3 -->|"require_operator(self.db)"| s4
    s4 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s5
    s5 -->|"is_workspace_admin(authority, write=write)"| s6
    s5 -->|"AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')"| s7
    s5 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s8
    s4 -. "db.info.get('authority')" .-> s9
    s3 -. "ValueError (backend/app/services/hier…erarchyRepairService.audit)('Repair limit must be between 1 and 500')" .-> s10
    s3 -->|"scoped_metric_tasks(self.db, iteration_id=iteration_id)"| s11
    s11 -. "select(Task)" .-> s12
    b0["mutation issues.append"]
    s3 -. "mutation issues.append" .-> b0
    b1["mutation issues.append"]
    s3 -. "mutation issues.append" .-> b1
    b2["mutation seen.add"]
    s3 -. "mutation seen.add" .-> b2
    b3["mutation issues.append"]
    s3 -. "mutation issues.append" .-> b3
    b4["mutation rows.append"]
    s3 -. "mutation rows.append" .-> b4
    click s1 "../modules/snapshots.md"
    click s2 "../modules/hierarchy_repair_service.md"
    click s3 "../modules/hierarchy_repair_service.md"
    click s4 "../modules/authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/http_authority.md"
    click s7 "../modules/authority.md"
    click s8 "../modules/authority.md"
    click s11 "../modules/services_work_metrics.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `repair_hierarchy` | `iteration_id: int`, `data: HierarchyRepairRequest`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `_operator: Annotated[object, Depends(require_workspace_admin)]` | - | - | `...`, `...` |
| `HierarchyRepairService` | - | - | - | - |
| `HierarchyRepairService.audit` | `iteration_id`, `after_id`, `limit` | `self.db`, `self.db` | `proposed[...]`, `proposed[...]` | `{...}` |
| `require_operator` | `db` | - | - | `require_workspace_admin_authority(...)` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get` | - | - | - | - |
| `ValueError (backend/app/services/hier…erarchyRepairService.audit)` | - | - | - | - |
| `scoped_metric_tasks` | `db`, `project_id`, `iteration_id` | - | - | `rows` |
| `select` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| repair_hierarchy | HierarchyRepairService | 264 | `HierarchyRepairService(db)` |
| repair_hierarchy | HierarchyRepairService.audit | 266 | `service.audit(iteration_id, after_id=data.after_id, limit=data.limit)` |
| HierarchyRepairService.audit | require_operator | 19 | `require_operator(self.db)` |
| require_operator | require_workspace_admin_authority | 114 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 124 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | AuthorityError | 127 | `AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')` |
| require_workspace_admin_authority | AuthorityError | 128 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| require_operator | db.info.get | 114 | `db.info.get('authority')` |
| HierarchyRepairService.audit | ValueError (backend/app/services/hier…erarchyRepairService.audit) | 21 | `ValueError('Repair limit must be between 1 and 500')` |
| HierarchyRepairService.audit | scoped_metric_tasks | 22 | `scoped_metric_tasks(self.db, iteration_id=iteration_id)` |
| scoped_metric_tasks | select | 190 | `select(Task)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `issues.append` | `HierarchyRepairService.audit` | 34 |
| mutation | `issues.append` | `HierarchyRepairService.audit` | 38 |
| mutation | `seen.add` | `HierarchyRepairService.audit` | 40 |
| mutation | `issues.append` | `HierarchyRepairService.audit` | 48 |
| mutation | `rows.append` | `HierarchyRepairService.audit` | 57 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `require_operator` | `db.info.get` | 114 |
| external_call | `HierarchyRepairService.audit` | `ValueError` | 21 |
| external_call | `scoped_metric_tasks` | `select` | 190 |
| step_limit | `repair_hierarchy` | `first 12 steps` | 0 |

## Behavior

This flow starts at `repair_hierarchy` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

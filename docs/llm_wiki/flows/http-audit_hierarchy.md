# audit_hierarchy

**Entry point:** `audit_hierarchy` (`http`)
**Source:** [snapshots](../modules/snapshots.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [hierarchy_repair_service](../modules/hierarchy_repair_service.md), [http_authority](../modules/http_authority.md), [query_limits](../modules/query_limits.md), and 4 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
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
    participant p0 as audit_hierarchy
    participant p1 as HierarchyRepairService.audit
    participant p2 as HierarchyRepairService
    participant p3 as require_operator
    participant p4 as scoped_metric_tasks
    participant p5 as task_signals
    participant p6 as require_workspace_admin_authority
    participant p7 as working_today
    participant p8 as local_integrity_refusal
    participant p9 as request_integrity_refusal
    participant p10 as TaskStatusService.derive_parent_status
    participant p11 as effective_work_flags
    participant p12 as CollectionLimitExceededError
    participant p13 as is_workspace_admin
    participant p14 as AuthorityError
    participant p15 as as_utc
    participant p16 as utc_now
    participant p17 as ValueError (backend/app/services/hier…erarchyRepairService.audit)
    participant p18 as children.setdefault(…).append
    participant p19 as children.setdefault
    participant p20 as sorted
    participant p21 as by_id.get (backend/app/services/hier…erarchyRepairService.audit)
    participant p22 as issues.append
    participant p23 as seen.add (backend/app/services/hier…erarchyRepairService.audit)
    participant p24 as children.get
    participant p25 as min
    participant p26 as any
    participant p27 as {'priority': priority, 'is_summary': True, 'effort_days': 0.0, 'effort_hours': 0.0, 'assignee_id': None}.items
    participant p28 as getattr (backend/app/services/hier…erarchyRepairService.audit)
    p0->>p1: HierarchyRepairService.audit
    p0->>p2: HierarchyRepairService
    p1->>p3: require_operator
    p1->>p4: scoped_metric_tasks
    p1->>p5: task_signals
    p3->>p6: require_workspace_admin_authority
    p5->>p7: working_today
    p6->>p8: local_integrity_refusal
    p8->>p9: request_integrity_refusal
    p1->>p10: TaskStatusService.derive_parent_status
    p1->>p11: effective_work_flags
    p4->>p12: CollectionLimitExceededError
    p6->>p13: is_workspace_admin
    p6->>p14: AuthorityError
    p7->>p15: as_utc
    p7->>p16: utc_now
    p1-->>p17: ValueError (backend/app/services/hier…erarchyRepairService.audit)('Repair limit must be between 1 and 500')
    p1-->>p18: children.setdefault(…).append(task)
    p1-->>p19: children.setdefault(task.parent_id, [...])
    p1-->>p20: sorted(tasks, key=...)
    p1-->>p21: by_id.get (backend/app/services/hier…erarchyRepairService.audit)(task.parent_id)
    p1-->>p22: issues.append('Parent scope is missing or inconsistent operator reconciliation required')
    p1-->>p22: issues.append('Hierarchy cycle requires explicit reconciliation')
    p1-->>p23: seen.add (backend/app/services/hier…erarchyRepairService.audit)(ancestor)
    p1-->>p24: children.get(task.id, [...])
    p1-->>p25: min(...)
    p1-->>p26: any(...)
    p1-->>p22: issues.append('Closed roll-up has unknown acceptance provenance do not promote automatically')
    p1-->>p27: {'priority': priority, 'is_summary': True, 'effort_days': 0.0, 'effort_hours': 0.0, 'assignee_id': None}.items
    p1-->>p28: getattr (backend/app/services/hier…erarchyRepairService.audit)(task, field)
```

> Call sequence diagram shows 30 of 80 interactions; 50 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 37 (32 omitted); unresolved 9 of 24 (15 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:request_integrity_refusal` | 7 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/authority.py:require_operator` | 3 | - | unresolved | 1 |
| `backend/app/services/work_metrics.py:scoped_metric_tasks` | 13 | - | external | 3 |
| `backend/app/services/work_metrics.py:scoped_metric_tasks` | 13 | - | unresolved | 6 |
| `backend/app/services/task_status_service.py:TaskStatusService.derive_parent_status` | 32 | - | external | 6 |
| `backend/app/services/work_metrics.py:working_today` | 42 | - | unresolved | 2 |
| `backend/app/utils/time.py:as_utc` | 45 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 48 | - | external | 1 |
> Omission summary shows 8 of 15 groups; 7 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 20; effect analysis evaluated: 14, partial: 1, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 15 source steps with known totals: observed: 86, emitted: 84, omitted: 2. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `audit_hierarchy` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `HierarchyRepairService.audit` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `require_operator` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ValueError (backend/app/services/hier…erarchyRepairService.audit)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. audit_hierarchy"]
    s2["2. HierarchyRepairService.audit"]
    s3["3. require_operator"]
    s4["4. require_workspace_admin_authority"]
    s5["5. is_workspace_admin"]
    s6["6. local_integrity_refusal"]
    s7["7. request_integrity_refusal"]
    s8["8. AuthorityError"]
    s9["9. AuthorityError"]
    s10["10. AuthorityError"]
    s11["11. db.info.get"]
    s12["12. ValueError (backend/app/services/hier…erarchyRepairService.audit)"]
    s1 -->|"HierarchyRepairService.audit(iteration_id)"| s2
    s2 -->|"require_operator(self.db)"| s3
    s3 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s4
    s4 -->|"is_workspace_admin(authority, write=write)"| s5
    s4 -->|"local_integrity_refusal(authority)"| s6
    s6 -->|"request_integrity_refusal(reason, origin, own_origin=True)"| s7
    s7 -->|"AuthorityError('request_integrity_required', ..., extra={...})"| s8
    s7 -->|"AuthorityError('request_integrity_required', #34;This change did not carry your session's request token. Reload your session before submitting it.#34;, extra={...})"| s9
    s4 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s10
    s3 -. "db.info.get('authority')" .-> s11
    s2 -. "ValueError (backend/app/services/hier…erarchyRepairService.audit)('Repair limit must be between 1 and 500')" .-> s12
    b0["mutation issues.append"]
    s2 -. "mutation issues.append" .-> b0
    b1["mutation issues.append"]
    s2 -. "mutation issues.append" .-> b1
    b2["mutation seen.add"]
    s2 -. "mutation seen.add" .-> b2
    b3["mutation issues.append"]
    s2 -. "mutation issues.append" .-> b3
    b4["mutation rows.append"]
    s2 -. "mutation rows.append" .-> b4
    click s1 "../modules/snapshots.md"
    click s2 "../modules/hierarchy_repair_service.md"
    click s3 "../modules/app_authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/http_authority.md"
    click s7 "../modules/http_authority.md"
    click s8 "../modules/app_authority.md"
    click s9 "../modules/app_authority.md"
    click s10 "../modules/app_authority.md"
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
| `audit_hierarchy` | `iteration_id: int`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `_operator: Annotated[object, Depends(require_workspace_admin)]` | - | - | `...` |
| `HierarchyRepairService.audit` | `iteration_id`, `after_id`, `limit` | `self.db`, `self.db` | `proposed[...]`, `proposed[...]` | `{...}` |
| `require_operator` | `db` | - | - | `require_workspace_admin_authority(...)` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get` | - | - | - | - |
| `ValueError (backend/app/services/hier…erarchyRepairService.audit)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| audit_hierarchy | HierarchyRepairService.audit | 260 | `HierarchyRepairService(db).audit(iteration_id)` |
| HierarchyRepairService.audit | require_operator | 19 | `require_operator(self.db)` |
| require_operator | require_workspace_admin_authority | 140 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 281 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 268 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 273 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| require_operator | db.info.get | 140 | `db.info.get('authority')` |
| HierarchyRepairService.audit | ValueError (backend/app/services/hier…erarchyRepairService.audit) | 21 | `ValueError('Repair limit must be between 1 and 500')` |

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
| unresolved_call | `require_operator` | `db.info.get` | 140 |
| external_call | `HierarchyRepairService.audit` | `ValueError` | 21 |
| step_limit | `audit_hierarchy` | `first 12 steps` | 0 |

## Behavior

This flow starts at `audit_hierarchy` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# task_migration_diagnostics

**Entry point:** `task_migration_diagnostics` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [authority](../modules/authority.md), [http_authority](../modules/http_authority.md), [routers_task_domain](../modules/routers_task_domain.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_migration_diagnostics
    participant p1 as require_operator
    participant p2 as (…).mappings().all
    participant p3 as (…).mappings
    participant p4 as db.execute
    participant p5 as select(…).where(…).order_by(…).limit
    participant p6 as select(…).where(…).order_by
    participant p7 as select(…).where
    participant p8 as select
    participant p9 as dict
    participant p10 as len
    participant p11 as require_workspace_admin_authority
    participant p12 as db.info.get
    participant p13 as is_workspace_admin
    participant p14 as AuthorityError
    p0->>p1: require_operator
    p0-->>p2: (…).mappings().all
    p0-->>p3: (…).mappings
    p0-->>p4: db.execute(...)
    p0-->>p5: select(…).where(…).order_by(…).limit(...)
    p0-->>p6: select(…).where(…).order_by(Task.id)
    p0-->>p7: select(…).where(...)
    p0-->>p8: select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate, Task.domain_backfill_version, Task.domain_migration_notes)
    p0-->>p9: dict(row)
    p0-->>p10: len(rows)
    p0-->>p10: len(rows)
    p1->>p11: require_workspace_admin_authority
    p1-->>p12: db.info.get('authority')
    p11->>p13: is_workspace_admin
    p11->>p14: AuthorityError
    p11->>p14: AuthorityError
```

> Call sequence diagram shows 16 of 16 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 7 of 7 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 4, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 15, emitted: 15, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_migration_diagnostics` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `require_operator` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).mappings().all` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).mappings` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where(…).order_by(…).limit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where(…).order_by` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_migration_diagnostics"]
    s2["2. require_operator"]
    s3["3. require_workspace_admin_authority"]
    s4["4. is_workspace_admin"]
    s5["5. AuthorityError"]
    s6["6. AuthorityError"]
    s7["7. db.info.get"]
    s8["8. (…).mappings().all"]
    s9["9. (…).mappings"]
    s10["10. db.execute"]
    s11["11. select(…).where(…).order_by(…).limit"]
    s12["12. select(…).where(…).order_by"]
    s1 -->|"require_operator(db)"| s2
    s2 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s3
    s3 -->|"is_workspace_admin(authority, write=write)"| s4
    s3 -->|"AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')"| s5
    s3 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s6
    s2 -. "db.info.get('authority')" .-> s7
    s1 -. "(…).mappings().all(data not statically known)" .-> s8
    s1 -. "(…).mappings(data not statically known)" .-> s9
    s1 -. "db.execute(...)" .-> s10
    s1 -. "select(…).where(…).order_by(…).limit(...)" .-> s11
    s1 -. "select(…).where(…).order_by(Task.id)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/authority.md"
    click s3 "../modules/http_authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/authority.md"
    click s6 "../modules/authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_migration_diagnostics` | `db: DB`, `after_id: int`, `limit: int` | - | - | `{...}` |
| `require_operator` | `db` | - | - | `require_workspace_admin_authority(...)` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get` | - | - | - | - |
| `(…).mappings().all` | - | - | - | - |
| `(…).mappings` | - | - | - | - |
| `db.execute` | - | - | - | - |
| `select(…).where(…).order_by(…).limit` | - | - | - | - |
| `select(…).where(…).order_by` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_migration_diagnostics | require_operator | 192 | `require_operator(db)` |
| require_operator | require_workspace_admin_authority | 114 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 121 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | AuthorityError | 124 | `AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')` |
| require_workspace_admin_authority | AuthorityError | 125 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| require_operator | db.info.get | 114 | `db.info.get('authority')` |
| task_migration_diagnostics | (…).mappings().all | 193 | `(await db.execute(select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate, Task.domain_backfill_version, Task.domain_migration_notes).where(Task.id > after_id).order_by(Task.id).limit(limit + 1))).mappings().all(data not statically known)` |
| task_migration_diagnostics | (…).mappings | 193 | `(await db.execute(select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate, Task.domain_backfill_version, Task.domain_migration_notes).where(Task.id > after_id).order_by(Task.id).limit(limit + 1))).mappings(data not statically known)` |
| task_migration_diagnostics | db.execute | 193 | `db.execute(...)` |
| task_migration_diagnostics | select(…).where(…).order_by(…).limit | 193 | `select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate, Task.domain_backfill_version, Task.domain_migration_notes).where(Task.id > after_id).order_by(Task.id).limit(...)` |
| task_migration_diagnostics | select(…).where(…).order_by | 193 | `select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate, Task.domain_backfill_version, Task.domain_migration_notes).where(Task.id > after_id).order_by(Task.id)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `require_operator` | `db.info.get` | 114 |
| unresolved_call | `task_migration_diagnostics` | `(await db.execute(select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate, Task.domain_backfill_version, Task.domain_migration_notes).where(Task.id > after_id).order_by(Task.id).limit(limit + 1))).mappings().all` | 193 |
| unresolved_call | `task_migration_diagnostics` | `(await db.execute(select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate, Task.domain_backfill_version, Task.domain_migration_notes).where(Task.id > after_id).order_by(Task.id).limit(limit + 1))).mappings` | 193 |
| unresolved_call | `task_migration_diagnostics` | `db.execute` | 193 |
| unresolved_call | `task_migration_diagnostics` | `select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate, Task.domain_backfill_version, Task.domain_migration_notes).where(Task.id > after_id).order_by(Task.id).limit` | 193 |
| unresolved_call | `task_migration_diagnostics` | `select(Task.id, Task.ownership_provenance, Task.estimate_provenance, Task.legacy_estimate, Task.domain_backfill_version, Task.domain_migration_notes).where(Task.id > after_id).order_by` | 193 |
| step_limit | `task_migration_diagnostics` | `first 12 steps` | 0 |

## Behavior

This flow starts at `task_migration_diagnostics` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

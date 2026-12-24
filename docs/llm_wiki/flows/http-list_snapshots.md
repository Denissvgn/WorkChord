# list_snapshots

**Entry point:** `list_snapshots` (`http`)
**Source:** [snapshots](../modules/snapshots.md)
**Modules touched:** [config](../modules/config.md), [iteration_service](../modules/iteration_service.md), [snapshot_service](../modules/snapshot_service.md), [snapshots](../modules/snapshots.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_snapshots
    participant p1 as SnapshotService.list_snapshots
    participant p2 as IterationService
    participant p3 as IterationService.get_by_id
    participant p4 as SnapshotService
    participant p5 as SnapshotService._encode
    participant p6 as get_settings
    participant p7 as SnapshotService._payload_visible
    participant p8 as Settings
    participant p9 as HTTPException
    participant p10 as self.db.execute
    participant p11 as str
    participant p12 as (…).all
    participant p13 as select(…).options(…).where(…).execution_options
    participant p14 as self.db.scalars
    participant p15 as select(…).options(…).where
    participant p16 as select(…).where(…).order_by(…).limit
    participant p17 as select(…).options
    participant p18 as select(…).where(…).order_by
    participant p19 as select (backend/app/services/iter…IterationService.get_by_id)
    participant p20 as select(…).where
    participant p21 as selectinload
    participant p22 as select (backend/app/services/snap…shotService.list_snapshots)
    participant p23 as ApplicationSnapshot.created_at.desc
    participant p24 as result.scalar_one_or_none
    participant p25 as ApplicationSnapshot.id.desc
    participant p26 as row.created_at.isoformat
    participant p27 as row.payload.get(…).get
    participant p28 as row.payload.get
    p0->>p1: SnapshotService.list_snapshots
    p0->>p2: IterationService
    p0->>p3: IterationService.get_by_id
    p0->>p4: SnapshotService
    p1->>p5: SnapshotService._encode
    p5->>p6: get_settings
    p1->>p7: SnapshotService._payload_visible
    p6->>p8: Settings
    p0-->>p9: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p3-->>p10: self.db.execute(...)
    p0-->>p9: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))
    p0-->>p11: str(exc)
    p1-->>p12: (…).all
    p3-->>p13: select(…).options(…).where(…).execution_options(populate_existing=refresh)
    p1-->>p14: self.db.scalars(...)
    p3-->>p15: select(…).options(…).where(...)
    p1-->>p16: select(…).where(…).order_by(…).limit(100)
    p3-->>p17: select(…).options(selectinload(...), selectinload(...))
    p1-->>p18: select(…).where(…).order_by(ApplicationSnapshot.created_at.desc(...), ApplicationSnapshot.id.desc(...))
    p3-->>p19: select (backend/app/services/iter…IterationService.get_by_id)(Iteration)
    p1-->>p20: select(…).where(...)
    p3-->>p21: selectinload(Iteration.calendar)
    p1-->>p22: select (backend/app/services/snap…shotService.list_snapshots)(ApplicationSnapshot)
    p3-->>p21: selectinload(Iteration.project)
    p1-->>p23: ApplicationSnapshot.created_at.desc
    p3-->>p24: result.scalar_one_or_none
    p1-->>p25: ApplicationSnapshot.id.desc
    p1-->>p26: row.created_at.isoformat
    p1-->>p27: row.payload.get(…).get('reason', 'unknown')
    p1-->>p28: row.payload.get('snapshot_info', {...})
```

> Call sequence diagram shows 30 of 43 interactions; 13 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 12 (5 omitted); unresolved 15 of 23 (8 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/snapshot_service.py:SnapshotService._payload_visible` | 23 | - | unresolved | 7 |
| `backend/app/services/snapshot_service.py:SnapshotService._payload_visible` | 23 | - | external | 1 |
| `backend/app/services/snapshot_service.py:SnapshotService.list_snapshots` | 14 | - | external | 1 |
| `backend/app/services/snapshot_service.py:SnapshotService._encode` | 36 | - | unresolved | 1 |
| `backend/app/services/snapshot_service.py:SnapshotService._encode` | 36 | - | external | 3 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 8, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 24, emitted: 24, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_snapshots` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `IterationService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/iter…IterationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `result.scalar_one_or_none` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_snapshots"]
    s2["2. IterationService"]
    s3["3. IterationService.get_by_id"]
    s4["4. self.db.execute"]
    s5["5. select(…).options(…).where(…).execution_options"]
    s6["6. select(…).options(…).where"]
    s7["7. select(…).options"]
    s8["8. select (backend/app/services/iter…IterationService.get_by_id)"]
    s9["9. selectinload"]
    s10["10. selectinload"]
    s11["11. result.scalar_one_or_none"]
    s12["12. HTTPException"]
    s1 -->|"IterationService(db)"| s2
    s1 -->|"IterationService.get_by_id(iteration_id)"| s3
    s3 -. "self.db.execute(...)" .-> s4
    s3 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s5
    s3 -. "select(…).options(…).where(...)" .-> s6
    s3 -. "select(…).options(selectinload(...), selectinload(...))" .-> s7
    s3 -. "select (backend/app/services/iter…IterationService.get_by_id)(Iteration)" .-> s8
    s3 -. "selectinload(Iteration.calendar)" .-> s9
    s3 -. "selectinload(Iteration.project)" .-> s10
    s3 -. "result.scalar_one_or_none(data not statically known)" .-> s11
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s12
    click s1 "../modules/snapshots.md"
    click s2 "../modules/iteration_service.md"
    click s3 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_snapshots` | `iteration_id: int`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status`, `SnapshotPathError`, `status` | - | `...` |
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select (backend/app/services/iter…IterationService.get_by_id)` | - | - | - | - |
| `selectinload` | - | - | - | - |
| `selectinload` | - | - | - | - |
| `result.scalar_one_or_none` | - | - | - | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_snapshots | IterationService | 193 | `IterationService(db)` |
| list_snapshots | IterationService.get_by_id | 194 | `iteration_service.get_by_id(iteration_id)` |
| IterationService.get_by_id | self.db.execute | 359 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 360 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…IterationService.get_by_id) | 360 | `select(Iteration)` |
| IterationService.get_by_id | selectinload | 362 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload | 363 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 368 | `result.scalar_one_or_none(data not statically known)` |
| list_snapshots | HTTPException | 197 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 359 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 360 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 360 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 360 |
| external_call | `IterationService.get_by_id` | `select` | 360 |
| external_call | `IterationService.get_by_id` | `selectinload` | 362 |
| external_call | `IterationService.get_by_id` | `selectinload` | 363 |
| unresolved_call | `IterationService.get_by_id` | `result.scalar_one_or_none` | 368 |
| external_call | `list_snapshots` | `HTTPException` | 197 |
| step_limit | `list_snapshots` | `first 12 steps` | 0 |

## Behavior

This flow starts at `list_snapshots` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

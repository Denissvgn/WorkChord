# preview_iteration_import

**Entry point:** `preview_iteration_import` (`http`)
**Source:** [export](../modules/export.md)
**Modules touched:** [commands](../modules/commands.md), [export](../modules/export.md), [import_planning_service](../modules/import_planning_service.md), [iteration_service](../modules/iteration_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as preview_iteration_import
    participant p1 as _validate_import_data
    participant p2 as observe_import_planning
    participant p3 as _read_json_upload
    participant p4 as IterationService.get_by_id
    participant p5 as IterationService
    participant p6 as import_file_sha256
    participant p7 as _validate_import_task_tree
    participant p8 as PlanningConflict
    participant p9 as HTTPException (backend/app/routers/expor…y:preview_iteration_import)
    participant p10 as file.read
    participant p11 as data.get
    participant p12 as self.db.execute
    participant p13 as read
    participant p14 as len (backend/app/routers/export.py:_read_json_upload)
    participant p15 as isinstance (backend/app/routers/export.py:_validate_import_data)
    participant p16 as select(…).options(…).where(…).execution_options
    participant p17 as HTTPException (backend/app/routers/export.py:_read_json_upload)
    participant p18 as HTTPException (backend/app/routers/export.py:_validate_import_data)
    participant p19 as select(…).options(…).where
    participant p20 as json.loads
    participant p21 as select(…).options
    participant p22 as content.decode
    participant p23 as select
    participant p24 as len (backend/app/services/impo…py:observe_import_planning)
    participant p25 as selectinload
    participant p26 as json.dumps(…).encode (backend/app/services/impo…py:observe_import_planning)
    p0->>p1: _validate_import_data
    p0->>p2: observe_import_planning
    p0->>p3: _read_json_upload
    p0->>p4: IterationService.get_by_id
    p0->>p5: IterationService
    p2->>p6: import_file_sha256
    p1->>p7: _validate_import_task_tree
    p2->>p8: PlanningConflict
    p0-->>p9: HTTPException (backend/app/routers/expor…y:preview_iteration_import)(404, detail='Iteration not found or inaccessible')
    p3-->>p10: file.read(...)
    p1-->>p11: data.get('tasks', [...])
    p4-->>p12: self.db.execute(...)
    p2-->>p13: read
    p3-->>p14: len (backend/app/routers/export.py:_read_json_upload)(content)
    p1-->>p15: isinstance (backend/app/routers/export.py:_validate_import_data)(tasks, list)
    p4-->>p16: select(…).options(…).where(…).execution_options(populate_existing=refresh)
    p3-->>p17: HTTPException (backend/app/routers/export.py:_read_json_upload)(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail='Import file is too large')
    p1-->>p18: HTTPException (backend/app/routers/export.py:_validate_import_data)(422, detail='Tasks must be a list')
    p4-->>p19: select(…).options(…).where(...)
    p2-->>p13: read
    p3-->>p20: json.loads(content.decode(...))
    p4-->>p21: select(…).options(selectinload(...), selectinload(...))
    p3-->>p22: content.decode('utf-8')
    p1-->>p11: data.get('team_members', [...])
    p4-->>p23: select(Iteration)
    p2-->>p24: len (backend/app/services/impo…py:observe_import_planning)(...)
    p3-->>p17: HTTPException (backend/app/routers/export.py:_read_json_upload)(status_code=status.HTTP_400_BAD_REQUEST, detail=...)
    p1-->>p15: isinstance (backend/app/routers/export.py:_validate_import_data)(members, list)
    p4-->>p25: selectinload(Iteration.calendar)
    p2-->>p26: json.dumps(…).encode (backend/app/services/impo…py:observe_import_planning)
```

> Call sequence diagram shows 30 of 56 interactions; 26 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 30 (19 omitted); unresolved 11 of 17 (6 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/export.py:_read_json_upload` | 2 | - | external | 3 |
| `backend/app/routers/export.py:_validate_import_task_tree` | 16 | - | unresolved | 3 |
| `backend/app/routers/export.py:_validate_import_task_tree` | 16 | - | external | 6 |
| `backend/app/routers/export.py:_validate_import_data` | 12 | - | external | 6 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 34 | - | external | 1 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 34 | - | unresolved | 1 |
| `backend/app/services/import_planning_service.py:import_file_sha256` | 47 | - | unresolved | 2 |
| `backend/app/services/import_planning_service.py:import_file_sha256` | 47 | - | external | 2 |
> Omission summary shows 8 of 10 groups; 2 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 10; effect analysis evaluated: 7, partial: 0, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 7 source steps with known totals: observed: 29, emitted: 29, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `preview_iteration_import` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `_read_json_upload` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `file.read` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len (backend/app/routers/export.py:_read_json_upload)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/export.py:_read_json_upload)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `json.loads` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `content.decode` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/export.py:_read_json_upload)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/export.py:_read_json_upload)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/export.py:_read_json_upload)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/export.py:_read_json_upload)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_validate_import_data` | `available` | `evaluated` | `available` | `1` | `1` | `0` |

```mermaid
flowchart LR
    s1["1. preview_iteration_import"]
    s2["2. _read_json_upload"]
    s3["3. file.read"]
    s4["4. len (backend/app/routers/export.py:_read_json_upload)"]
    s5["5. HTTPException (backend/app/routers/export.py:_read_json_upload)"]
    s6["6. json.loads"]
    s7["7. content.decode"]
    s8["8. HTTPException (backend/app/routers/export.py:_read_json_upload)"]
    s9["9. str (backend/app/routers/export.py:_read_json_upload)"]
    s10["10. isinstance (backend/app/routers/export.py:_read_json_upload)"]
    s11["11. HTTPException (backend/app/routers/export.py:_read_json_upload)"]
    s12["12. _validate_import_data"]
    s1 -->|"_read_json_upload(file)"| s2
    s2 -. "file.read(...)" .-> s3
    s2 -. "len (backend/app/routers/export.py:_read_json_upload)(content)" .-> s4
    s2 -. "HTTPException (backend/app/routers/export.py:_read_json_upload)(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail='Import file is too large')" .-> s5
    s2 -. "json.loads(content.decode(...))" .-> s6
    s2 -. "content.decode('utf-8')" .-> s7
    s2 -. "HTTPException (backend/app/routers/export.py:_read_json_upload)(status_code=status.HTTP_400_BAD_REQUEST, detail=...)" .-> s8
    s2 -. "str (backend/app/routers/export.py:_read_json_upload)(e)" .-> s9
    s2 -. "isinstance (backend/app/routers/export.py:_read_json_upload)(data, dict)" .-> s10
    s2 -. "HTTPException (backend/app/routers/export.py:_read_json_upload)(status_code=status.HTTP_400_BAD_REQUEST, detail='Import file must contain a JSON object')" .-> s11
    s1 -->|"_validate_import_data(data)"| s12
    click s1 "../modules/export.md"
    click s2 "../modules/export.md"
    click s12 "../modules/export.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `preview_iteration_import` | `file: Annotated[UploadFile, File(...)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `iteration_id: int \| None` | - | - | `...` |
| `_read_json_upload` | `file: UploadFile` | `MAX_JSON_IMPORT_BYTES`, `MAX_JSON_IMPORT_BYTES`, `status`, `json`, `status`, `status` | - | `data` |
| `file.read` | - | - | - | - |
| `len (backend/app/routers/export.py:_read_json_upload)` | - | - | - | - |
| `HTTPException (backend/app/routers/export.py:_read_json_upload)` | - | - | - | - |
| `json.loads` | - | - | - | - |
| `content.decode` | - | - | - | - |
| `HTTPException (backend/app/routers/export.py:_read_json_upload)` | - | - | - | - |
| `str (backend/app/routers/export.py:_read_json_upload)` | - | - | - | - |
| `isinstance (backend/app/routers/export.py:_read_json_upload)` | - | - | - | - |
| `HTTPException (backend/app/routers/export.py:_read_json_upload)` | - | - | - | - |
| `_validate_import_data` | `data` | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preview_iteration_import | _read_json_upload | 263 | `_read_json_upload(file)` |
| _read_json_upload | file.read | 38 | `file.read(...)` |
| _read_json_upload | len (backend/app/routers/export.py:_read_json_upload) | 39 | `len(content)` |
| _read_json_upload | HTTPException (backend/app/routers/export.py:_read_json_upload) | 40 | `HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail='Import file is too large')` |
| _read_json_upload | json.loads | 45 | `json.loads(content.decode(...))` |
| _read_json_upload | content.decode | 45 | `content.decode('utf-8')` |
| _read_json_upload | HTTPException (backend/app/routers/export.py:_read_json_upload) | 47 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=...)` |
| _read_json_upload | str (backend/app/routers/export.py:_read_json_upload) | 49 | `str(e)` |
| _read_json_upload | isinstance (backend/app/routers/export.py:_read_json_upload) | 51 | `isinstance(data, dict)` |
| _read_json_upload | HTTPException (backend/app/routers/export.py:_read_json_upload) | 52 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Import file must contain a JSON object')` |
| preview_iteration_import | _validate_import_data | 264 | `_validate_import_data(data)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_read_json_upload` | `file.read` | 38 |
| external_call | `_read_json_upload` | `HTTPException` | 40 |
| external_call | `_read_json_upload` | `json.loads` | 45 |
| unresolved_call | `_read_json_upload` | `content.decode` | 45 |
| external_call | `_read_json_upload` | `HTTPException` | 47 |
| external_call | `_read_json_upload` | `isinstance` | 51 |
| external_call | `_read_json_upload` | `HTTPException` | 52 |
| step_limit | `preview_iteration_import` | `first 12 steps` | 0 |

## Behavior

This flow starts at `preview_iteration_import` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

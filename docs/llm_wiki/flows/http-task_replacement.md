# task_replacement

**Entry point:** `task_replacement` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [manual_provenance_service](../modules/manual_provenance_service.md), [query_limits](../modules/query_limits.md), and 5 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [query_limits](../modules/query_limits.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_replacement
    participant p1 as TaskReplacementService.get
    participant p2 as domain_result
    participant p3 as TaskReplacementService
    participant p4 as require_project
    participant p5 as relation_for
    participant p6 as TaskReplacementService.projection
    participant p7 as replaced_by
    participant p8 as get_settings
    participant p9 as replacing
    participant p10 as attempt_history
    participant p11 as _contributor
    participant p12 as has_current_acceptance
    participant p13 as review_history
    participant p14 as _assignments
    participant p15 as acceptance_exists
    participant p16 as _attempt_history
    participant p17 as carried_contributors
    participant p18 as qualifying_acceptance
    participant p19 as internal_authority
    participant p20 as AuthorityError
    participant p21 as Settings
    participant p22 as attributed
    participant p23 as current_acceptance
    participant p24 as CollectionLimitExceededError
    participant p25 as _bounded_attempts
    participant p26 as _independent_verdict
    participant p27 as _run_history
    participant p28 as _recorded_contributions
    participant p29 as HTTPException
    participant p30 as self.db.scalar (backend/app/services/task…askReplacementService.get)
    p0->>p1: TaskReplacementService.get
    p0->>p2: domain_result
    p0->>p3: TaskReplacementService
    p1->>p4: require_project
    p1->>p5: relation_for
    p1->>p6: TaskReplacementService.projection
    p5->>p7: replaced_by
    p4->>p8: get_settings
    p5->>p9: replacing
    p6->>p10: attempt_history
    p6->>p11: _contributor
    p6->>p12: has_current_acceptance
    p10->>p13: review_history
    p10->>p14: _assignments
    p12->>p15: acceptance_exists
    p13->>p16: _attempt_history
    p13->>p17: carried_contributors
    p15->>p18: qualifying_acceptance
    p6->>p19: internal_authority
    p4->>p20: AuthorityError
    p8->>p21: Settings
    p11->>p22: attributed
    p15->>p23: current_acceptance
    p14->>p24: CollectionLimitExceededError
    p16->>p25: _bounded_attempts
    p18->>p26: _independent_verdict
    p16->>p27: _run_history
    p16->>p28: _recorded_contributions
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.db.scalar (backend/app/services/task…askReplacementService.get)(...)
```

> Call sequence diagram shows 30 of 144 interactions; 114 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 41 (40 omitted); unresolved 1 of 51 (50 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 3 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 9 |
| `backend/app/services/task_replacement_service.py:TaskReplacementService.get` | 16 | - | unresolved | 1 |
| `backend/app/services/task_replacement_service.py:TaskReplacementService.get` | 16 | - | external | 3 |
| `backend/app/authority.py:require_project` | 21 | - | unresolved | 3 |
| `backend/app/authority.py:require_project` | 21 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/task_replacement_service.py:replaced_by` | 30 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 31 | - | unresolved | 1 |
> Omission summary shows 8 of 41 groups; 33 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 53; effect analysis evaluated: 44, partial: 4, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 48 source steps with known totals: observed: 273, emitted: 264, omitted: 9. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_replacement` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_replacement"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. exc.detail"]
    s9["9. HTTPException"]
    s10["10. str"]
    s11["11. HTTPException"]
    s12["12. str"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail(data not statically known)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(404, detail=str(...))" .-> s11
    s2 -. "str(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_replacement` | `task_id: int`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_replacement | domain_result | 442 | `domain_result(...)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 75 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 75 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 78 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 78 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 81 | `HTTPException(422, detail=[...])` |
| domain_result | str | 81 | `str(exc)` |
| domain_result | HTTPException | 83 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 83 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 75 |
| unresolved_call | `domain_result` | `exc.detail` | 75 |
| external_call | `domain_result` | `HTTPException` | 78 |
| unresolved_call | `domain_result` | `exc.detail` | 78 |
| external_call | `domain_result` | `HTTPException` | 81 |
| external_call | `domain_result` | `HTTPException` | 83 |
| step_limit | `task_replacement` | `first 12 steps` | 0 |
| truncated_flow | `task_replacement` | `depth limit` | 0 |

## Behavior

Reads the replacement disposition of a task: its role as original or replacement, who decided and why, the carried runs, the moved dependents and releases, and the attempt history with its server-held attribution. It changes nothing.

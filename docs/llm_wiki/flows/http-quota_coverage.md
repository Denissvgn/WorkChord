# quota_coverage

**Entry point:** `quota_coverage` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [http_authority](../modules/http_authority.md), [quota_coverage](../modules/quota_coverage.md), [supplier_accounts](../modules/supplier_accounts.md), and 2 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [http_authority](../modules/http_authority.md)
- [quota_coverage](../modules/quota_coverage.md)
- [supplier_accounts](../modules/supplier_accounts.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as quota_coverage
    participant p1 as QuotaCoverageService.report
    participant p2 as QuotaCoverageService
    participant p3 as require_workspace_admin_authority
    participant p4 as _snapshots
    participant p5 as local_integrity_refusal
    participant p6 as lock_actors
    participant p7 as lock_supplier_account
    participant p8 as request_integrity_refusal
    participant p9 as internal_authority
    participant p10 as utc_now
    participant p11 as is_workspace_admin
    participant p12 as AuthorityError
    participant p13 as _Snapshot
    participant p14 as func.coalesce
    participant p15 as self.db.info.get
    participant p16 as func.julianday
    participant p17 as func.extract
    participant p18 as select(…).where(…).group_by
    participant p19 as select(…).where (backend/app/services/quot…otaCoverageService.report)
    participant p20 as select (backend/app/services/quot…otaCoverageService.report)
    participant p21 as func.count
    participant p22 as func.sum
    participant p23 as query.where (backend/app/services/quot…otaCoverageService.report)
    participant p24 as max
    participant p25 as round
    participant p26 as self.db.execute
    participant p27 as snapshot.complete
    participant p28 as totals.get
    participant p29 as snapshot.resolve
    p0->>p1: QuotaCoverageService.report
    p0->>p2: QuotaCoverageService
    p1->>p3: require_workspace_admin_authority
    p1->>p4: _snapshots
    p3->>p5: local_integrity_refusal
    p4->>p6: lock_actors
    p4->>p7: lock_supplier_account
    p5->>p8: request_integrity_refusal
    p1->>p9: internal_authority
    p1->>p10: utc_now
    p3->>p11: is_workspace_admin
    p3->>p12: AuthorityError
    p4->>p13: _Snapshot
    p1-->>p14: func.coalesce(AgentRun.ended_at, utc_now(...))
    p1-->>p15: self.db.info.get('authority')
    p1-->>p16: func.julianday(end)
    p1-->>p16: func.julianday(AgentRun.started_at)
    p1-->>p17: func.extract('epoch', ...)
    p1-->>p18: select(…).where(…).group_by(AgentRun.actor_id)
    p1-->>p19: select(…).where (backend/app/services/quot…otaCoverageService.report)(...)
    p1-->>p20: select (backend/app/services/quot…otaCoverageService.report)(AgentRun.actor_id, func.count(...), func.sum(...))
    p1-->>p21: func.count
    p1-->>p22: func.sum(elapsed)
    p1-->>p23: query.where (backend/app/services/quot…otaCoverageService.report)(...)
    p1-->>p24: max(0, round(...))
    p1-->>p25: round(seconds)
    p1-->>p26: self.db.execute(query)
    p1-->>p27: snapshot.complete
    p1-->>p28: totals.get(actor.id, (...))
    p1-->>p29: snapshot.resolve(binding.id)
```

> Call sequence diagram shows 30 of 113 interactions; 83 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 9 of 29 (20 omitted); unresolved 8 of 66 (58 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:request_integrity_refusal` | 7 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/quota_coverage.py:_snapshots` | 11 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 12 | - | unresolved | 1 |
| `backend/app/services/quota_coverage.py:_snapshots` | 11 | - | external | 10 |
| `backend/app/services/quota_coverage.py:_snapshots` | 11 | - | unresolved | 30 |
| `backend/app/services/supplier_quota_service.py:lock_actors` | 16 | - | external | 3 |
| `backend/app/services/supplier_quota_service.py:lock_actors` | 16 | - | unresolved | 13 |
| `backend/app/services/supplier_quota_service.py:lock_actors` | 16 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
> Omission summary shows 8 of 14 groups; 6 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 19; effect analysis evaluated: 15, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 15 source steps with known totals: observed: 72, emitted: 72, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `quota_coverage` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `QuotaCoverageService.report` | `available` | `evaluated` | `available` | `12` | `12` | `0` |
| `self.db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_snapshots` | `available` | `evaluated` | `available` | `14` | `14` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. quota_coverage"]
    s2["2. QuotaCoverageService.report"]
    s3["3. self.db.info.get"]
    s4["4. require_workspace_admin_authority"]
    s5["5. is_workspace_admin"]
    s6["6. local_integrity_refusal"]
    s7["7. request_integrity_refusal"]
    s8["8. AuthorityError"]
    s9["9. AuthorityError"]
    s10["10. AuthorityError"]
    s11["11. _snapshots"]
    s12["12. internal_authority"]
    s1 -->|"QuotaCoverageService.report(data not statically known)"| s2
    s2 -. "self.db.info.get('authority')" .-> s3
    s2 -->|"require_workspace_admin_authority(authority, write=False)"| s4
    s4 -->|"is_workspace_admin(authority, write=write)"| s5
    s4 -->|"local_integrity_refusal(authority)"| s6
    s6 -->|"request_integrity_refusal(reason, origin, own_origin=True)"| s7
    s7 -->|"AuthorityError('request_integrity_required', ..., extra={...})"| s8
    s7 -->|"AuthorityError('request_integrity_required', #34;This change did not carry your session's request token. Reload your session before submitting it.#34;, extra={...})"| s9
    s4 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s10
    s2 -->|"_snapshots(self.db, actor_id, directory_only=True)"| s11
    s11 -->|"internal_authority(db)"| s12
    b0["mutation bindings.append"]
    s2 -. "mutation bindings.append" .-> b0
    b1["mutation rows.append"]
    s2 -. "mutation rows.append" .-> b1
    b2["mutation ids.discard"]
    s11 -. "mutation ids.discard" .-> b2
    click s1 "../modules/supplier_accounts.md"
    click s2 "../modules/quota_coverage.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/http_authority.md"
    click s7 "../modules/http_authority.md"
    click s8 "../modules/app_authority.md"
    click s9 "../modules/app_authority.md"
    click s10 "../modules/app_authority.md"
    click s11 "../modules/quota_coverage.md"
    click s12 "../modules/app_authority.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `quota_coverage` | `db: Database` | - | - | `...` |
| `QuotaCoverageService.report` | `actor_id` | `self.db`, `self.db`, `AgentRun`, `self.db.bind.dialect.name`, `AgentRun`, `AgentRun`, `AgentRun`, `AgentRun` | - | `rows` |
| `self.db.info.get` | - | - | - | - |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `_snapshots` | `db`, `actor_id`, `lock`, `replacement`, `actor_ids`, `directory_only` | `AgentActor`, `AgentActor`, `AgentActor`, `AgentModelBinding`, `AgentActor`, `AgentModelBinding` | - | `...` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| quota_coverage | QuotaCoverageService.report | 134 | `QuotaCoverageService(db).report(data not statically known)` |
| QuotaCoverageService.report | self.db.info.get | 174 | `self.db.info.get('authority')` |
| QuotaCoverageService.report | require_workspace_admin_authority | 175 | `require_workspace_admin_authority(authority, write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 294 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 281 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 286 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| QuotaCoverageService.report | _snapshots | 176 | `_snapshots(self.db, actor_id, directory_only=True)` |
| _snapshots | internal_authority | 87 | `internal_authority(db)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `bindings.append` | `QuotaCoverageService.report` | 196 |
| mutation | `rows.append` | `QuotaCoverageService.report` | 199 |
| mutation | `ids.discard` | `_snapshots` | 102 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `QuotaCoverageService.report` | `self.db.info.get` | 174 |
| step_limit | `quota_coverage` | `first 12 steps` | 0 |

## Behavior

This flow starts at `quota_coverage` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

# coverage

**Entry point:** `coverage` (`http`)
**Source:** [routers_operating_teams](../modules/routers_operating_teams.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [http_authority](../modules/http_authority.md), [routers_operating_teams](../modules/routers_operating_teams.md), and 2 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [http_authority](../modules/http_authority.md)
- [routers_operating_teams](../modules/routers_operating_teams.md)
- [schemas_operating_teams](../modules/schemas_operating_teams.md)
- [services_operating_teams](../modules/services_operating_teams.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as coverage
    participant p1 as transition_report
    participant p2 as require_workspace_admin_authority
    participant p3 as teams_required
    participant p4 as local_integrity_refusal
    participant p5 as request_integrity_refusal
    participant p6 as TeamReviewRecord
    participant p7 as TeamTransitionReport
    participant p8 as is_workspace_admin
    participant p9 as internal_authority
    participant p10 as AuthorityError
    participant p11 as select (backend/app/services/oper…teams.py:transition_report)
    participant p12 as db.info.get (backend/app/services/oper…teams.py:transition_report)
    participant p13 as select(…).where (backend/app/services/oper…ms.py:transition_report, 2)
    participant p14 as func.substr(…).label (backend/app/services/oper…teams.py:transition_report)
    participant p15 as func.substr
    participant p16 as Initiative.team_id.is_
    participant p17 as select(…).outerjoin(…).where
    participant p18 as select(…).outerjoin (backend/app/services/oper…teams.py:transition_report)
    participant p19 as func.substr(…).label (backend/app/services/oper…ms.py:transition_report, 1)
    participant p20 as Initiative.name.label
    participant p21 as Project.effective_team_id.is_
    participant p22 as select(…).where (backend/app/services/oper…teams.py:transition_report)
    participant p23 as AgentActor.display_name.label
    participant p24 as AgentActor.name.label
    participant p25 as AgentActor.profile_id.is_
    participant p26 as select(…).where (backend/app/services/oper…ms.py:transition_report, 3)
    p0->>p1: transition_report
    p1->>p2: require_workspace_admin_authority
    p1->>p3: teams_required
    p2->>p4: local_integrity_refusal
    p4->>p5: request_integrity_refusal
    p1->>p6: TeamReviewRecord
    p1->>p7: TeamTransitionReport
    p2->>p8: is_workspace_admin
    p3->>p9: internal_authority
    p2->>p10: AuthorityError
    p1-->>p11: select (backend/app/services/oper…teams.py:transition_report)(Initiative.id, Initiative.name, ...)
    p1-->>p12: db.info.get (backend/app/services/oper…teams.py:transition_report)('authority')
    p1-->>p13: select(…).where (backend/app/services/oper…ms.py:transition_report, 2)(Initiative.team_id.is_(...))
    p1-->>p14: func.substr(…).label (backend/app/services/oper…teams.py:transition_report)('description')
    p1-->>p15: func.substr(Initiative.description, 1, 320)
    p1-->>p16: Initiative.team_id.is_(None)
    p1-->>p17: select(…).outerjoin(…).where(Project.effective_team_id.is_(...))
    p1-->>p18: select(…).outerjoin (backend/app/services/oper…teams.py:transition_report)(Initiative, ...)
    p1-->>p11: select (backend/app/services/oper…teams.py:transition_report)(Project.id, Project.name, ..., Initiative.name.label(...))
    p1-->>p19: func.substr(…).label (backend/app/services/oper…ms.py:transition_report, 1)('description')
    p1-->>p15: func.substr(Project.description, 1, 320)
    p1-->>p20: Initiative.name.label('initiative_name')
    p1-->>p21: Project.effective_team_id.is_(None)
    p1-->>p22: select(…).where (backend/app/services/oper…teams.py:transition_report)(AgentActor.profile_id.is_(...), ...)
    p1-->>p11: select (backend/app/services/oper…teams.py:transition_report)(AgentActor.id, AgentActor.display_name.label(...), AgentActor.name.label(...), AgentActor.role)
    p1-->>p23: AgentActor.display_name.label('name')
    p1-->>p24: AgentActor.name.label('description')
    p1-->>p25: AgentActor.profile_id.is_(None)
    p1-->>p26: select(…).where (backend/app/services/oper…ms.py:transition_report, 3)(Profile.id.in_(...))
    p1-->>p11: select (backend/app/services/oper…teams.py:transition_report)(Profile.id, Profile.display_name.label(...), Profile.headline.label(...))
```

> Call sequence diagram shows 30 of 72 interactions; 42 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 16 (10 omitted); unresolved 14 of 44 (30 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:request_integrity_refusal` | 6 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/operating_teams.py:transition_report` | 2 | - | unresolved | 23 |
| `backend/app/services/operating_teams.py:transition_report` | 2 | - | external | 4 |
| `backend/app/authority.py:internal_authority` | 60 | - | unresolved | 1 |
| `backend/app/services/operating_teams.py:teams_required` | 59 | - | external | 6 |
| `backend/app/services/operating_teams.py:teams_required` | 59 | - | unresolved | 6 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 13; effect analysis evaluated: 8, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 32, emitted: 32, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `coverage` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `transition_report` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/services/oper…teams.py:transition_report)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where (backend/app/services/oper…ms.py:transition_report, 2)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/oper…teams.py:transition_report)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. coverage"]
    s2["2. transition_report"]
    s3["3. require_workspace_admin_authority"]
    s4["4. is_workspace_admin"]
    s5["5. local_integrity_refusal"]
    s6["6. request_integrity_refusal"]
    s7["7. AuthorityError"]
    s8["8. AuthorityError"]
    s9["9. AuthorityError"]
    s10["10. db.info.get (backend/app/services/oper…teams.py:transition_report)"]
    s11["11. select(…).where (backend/app/services/oper…ms.py:transition_report, 2)"]
    s12["12. select (backend/app/services/oper…teams.py:transition_report)"]
    s1 -->|"transition_report(db)"| s2
    s2 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s3
    s3 -->|"is_workspace_admin(authority, write=write)"| s4
    s3 -->|"local_integrity_refusal(authority)"| s5
    s5 -->|"request_integrity_refusal(reason, origin, own_origin=True)"| s6
    s6 -->|"AuthorityError('request_integrity_required', ..., extra={...})"| s7
    s6 -->|"AuthorityError('request_integrity_required', #34;This change did not carry your session's request token. Reload your session before submitting it.#34;, extra={...})"| s8
    s3 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s9
    s2 -. "db.info.get (backend/app/services/oper…teams.py:transition_report)('authority')" .-> s10
    s2 -. "select(…).where (backend/app/services/oper…ms.py:transition_report, 2)(Initiative.team_id.is_(...))" .-> s11
    s2 -. "select (backend/app/services/oper…teams.py:transition_report)(Initiative.id, Initiative.name, ...)" .-> s12
    click s1 "../modules/routers_operating_teams.md"
    click s2 "../modules/services_operating_teams.md"
    click s3 "../modules/http_authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/http_authority.md"
    click s7 "../modules/app_authority.md"
    click s8 "../modules/app_authority.md"
    click s9 "../modules/app_authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `coverage` | `db: Session` | - | - | `...` |
| `transition_report` | `db` | `AgentActor` | `records[...]` | `TeamTransitionReport(...)` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/services/oper…teams.py:transition_report)` | - | - | - | - |
| `select(…).where (backend/app/services/oper…ms.py:transition_report, 2)` | - | - | - | - |
| `select (backend/app/services/oper…teams.py:transition_report)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| coverage | transition_report | 32 | `transition_report(db)` |
| transition_report | require_workspace_admin_authority | 335 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 294 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 281 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 286 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| transition_report | db.info.get (backend/app/services/oper…teams.py:transition_report) | 335 | `db.info.get('authority')` |
| transition_report | select(…).where (backend/app/services/oper…ms.py:transition_report, 2) | 339 | `select(Initiative.id, Initiative.name, func.substr(Initiative.description, 1, 320).label('description')).where(Initiative.team_id.is_(...))` |
| transition_report | select (backend/app/services/oper…teams.py:transition_report) | 339 | `select(Initiative.id, Initiative.name, ...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `transition_report` | `db.info.get` | 335 |
| unresolved_call | `transition_report` | `select(Initiative.id, Initiative.name, func.substr(Initiative.description, 1, 320).label('description')).where` | 339 |
| external_call | `transition_report` | `select` | 339 |
| step_limit | `coverage` | `first 12 steps` | 0 |

## Behavior

This flow starts at `coverage` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

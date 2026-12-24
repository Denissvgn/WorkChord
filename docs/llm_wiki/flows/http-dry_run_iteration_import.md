# dry_run_iteration_import

**Entry point:** `dry_run_iteration_import` (`http`)
**Source:** [routers_agent_planning](../modules/routers_agent_planning.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [config](../modules/config.md), and 13 more

**Complete modules touched:**

- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [export](../modules/export.md)
- [http_authority](../modules/http_authority.md)
- [import_parser](../modules/import_parser.md)
- [import_planning_service](../modules/import_planning_service.md)
- [import_review_service](../modules/import_review_service.md)
- [iteration_service](../modules/iteration_service.md)
- [mcp_agent_tools](../modules/mcp_agent_tools.md)
- [not_found](../modules/not_found.md)
- [planning_input_context](../modules/planning_input_context.md)
- [routers_agent_planning](../modules/routers_agent_planning.md)
- [schemas_iteration](../modules/schemas_iteration.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [team_service](../modules/team_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as dry_run_iteration_import
    participant p1 as require_scope
    participant p2 as _handle_agent_error
    participant p3 as _validate_import_data
    participant p4 as preview_iteration_import
    participant p5 as _read_json_upload
    participant p6 as actor_has_scope
    participant p7 as validate_import_payload
    participant p8 as dry_run_import
    participant p9 as _authorize_reviewer
    participant p10 as _bound_dry_run
    participant p11 as _require_readable_profiles
    participant p12 as _explicit_profile_ids
    participant p13 as import_scope_revisions
    participant p14 as _operator_authority
    participant p15 as _run_within_budget
    participant p16 as _reviewed_target
    participant p17 as changes_sha256
    participant p18 as affected_iteration_ids
    participant p19 as target_sha256
    participant p20 as teams_required
    participant p21 as _list_field
    participant p22 as _referenced_project_ids
    participant p23 as _profile_reference
    participant p24 as require_project
    participant p25 as _file_tasks
    participant p26 as run_import_with_changes
    participant p27 as _too_slow
    participant p28 as _sha256
    participant p29 as HTTPException (backend/app/routers/agent…:dry_run_iteration_import)
    participant p30 as exc.detail (backend/app/routers/agent…:dry_run_iteration_import)
    p0->>p1: require_scope
    p0->>p2: _handle_agent_error
    p0->>p3: _validate_import_data
    p0->>p4: preview_iteration_import
    p0->>p5: _read_json_upload
    p1->>p6: actor_has_scope
    p4->>p7: validate_import_payload
    p4->>p8: dry_run_import
    p8->>p9: _authorize_reviewer
    p8->>p10: _bound_dry_run
    p8->>p11: _require_readable_profiles
    p8->>p12: _explicit_profile_ids
    p8->>p13: import_scope_revisions
    p8->>p14: _operator_authority
    p8->>p15: _run_within_budget
    p8->>p16: _reviewed_target
    p8->>p17: changes_sha256
    p13->>p18: affected_iteration_ids
    p16->>p19: target_sha256
    p16->>p20: teams_required
    p10->>p21: _list_field
    p9->>p22: _referenced_project_ids
    p12->>p23: _profile_reference
    p9->>p24: require_project
    p12->>p25: _file_tasks
    p15->>p26: run_import_with_changes
    p15->>p27: _too_slow
    p19->>p28: _sha256
    p0-->>p29: HTTPException (backend/app/routers/agent…:dry_run_iteration_import)(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=exc.detail(...))
    p0-->>p30: exc.detail (backend/app/routers/agent…:dry_run_iteration_import)
```

> Call sequence diagram shows 30 of 625 interactions; 595 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 247 (246 omitted); unresolved 1 of 261 (260 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/agent_service.py:actor_has_scope` | 3 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/services/agent_service.py:actor_scopes` | 4 | - | external | 2 |
| `backend/app/services/agent_service.py:require_scope` | 2 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 8 | - | external | 23 |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 8 | - | unresolved | 3 |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 8 | [backend/app/utils/not_found.py](../modules/not_found.md) | internal | 1 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 24 | - | external | 2 |
| `backend/app/routers/export.py:_read_json_upload` | 38 | - | unresolved | 2 |
> Omission summary shows 8 of 129 groups; 121 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 118; effect analysis evaluated: 90, partial: 5, unavailable: 23. Counts include steps omitted from the displayed trace.

Collector observations for 95 source steps with known totals: observed: 467, emitted: 442, omitted: 25. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `dry_run_iteration_import` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `require_scope` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `actor_has_scope` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `actor_scopes` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `json.loads (backend/app/services/agent_service.py:actor_scopes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentPermissionError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `9` | `8` |
| `isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…ng.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent…ng.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. dry_run_iteration_import"]
    s2["2. require_scope"]
    s3["3. actor_has_scope"]
    s4["4. actor_scopes"]
    s5["5. json.loads (backend/app/services/agent_service.py:actor_scopes)"]
    s6["6. isinstance (backend/app/services/agent_service.py:actor_scopes)"]
    s7["7. AgentPermissionError"]
    s8["8. _handle_agent_error"]
    s9["9. isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)"]
    s10["10. HTTPException (backend/app/routers/agent…ng.py:_handle_agent_error)"]
    s11["11. str (backend/app/routers/agent…ng.py:_handle_agent_error)"]
    s12["12. isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)"]
    s1 -->|"require_scope(actor, 'planning:write')"| s2
    s2 -->|"actor_has_scope(actor, scope)"| s3
    s3 -->|"actor_scopes(actor)"| s4
    s4 -. "json.loads (backend/app/services/agent_service.py:actor_scopes)(actor.scopes)" .-> s5
    s4 -. "isinstance (backend/app/services/agent_service.py:actor_scopes)(scopes, list)" .-> s6
    s2 -->|"AgentPermissionError(...)"| s7
    s1 -->|"_handle_agent_error(exc)"| s8
    s8 -. "isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s9
    s8 -. "HTTPException (backend/app/routers/agent…ng.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=str(...))" .-> s10
    s8 -. "str (backend/app/routers/agent…ng.py:_handle_agent_error)(exc)" .-> s11
    s8 -. "isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)(exc, AgentRoutingConflictError)" .-> s12
    click s1 "../modules/routers_agent_planning.md"
    click s2 "../modules/agent_service.md"
    click s3 "../modules/agent_service.md"
    click s4 "../modules/agent_service.md"
    click s7 "../modules/agent_service.md"
    click s8 "../modules/routers_agent_planning.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `dry_run_iteration_import` | `file: Annotated[UploadFile, File(...)]`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `iteration_id: int \| None` | `status` | - | `...` |
| `require_scope` | `actor: AgentActor`, `scope: str` | - | - | - |
| `actor_has_scope` | `actor: AgentActor`, `scope: str` | - | - | `...` |
| `actor_scopes` | `actor: AgentActor` | `json` | - | `...` |
| `json.loads (backend/app/services/agent_service.py:actor_scopes)` | - | - | - | - |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | - | - | - | - |
| `AgentPermissionError` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception` | `AgentPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `TaskVersionConflictError`, `status`, `AgentConflictError`, `status` | - | - |
| `isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…ng.py:_handle_agent_error)` | - | - | - | - |
| `str (backend/app/routers/agent…ng.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent…ng.py:_handle_agent_error)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| dry_run_iteration_import | require_scope | 173 | `require_scope(actor, 'planning:write')` |
| require_scope | actor_has_scope | 215 | `actor_has_scope(actor, scope)` |
| actor_has_scope | actor_scopes | 154 | `actor_scopes(actor)` |
| actor_scopes | json.loads (backend/app/services/agent_service.py:actor_scopes) | 146 | `json.loads(actor.scopes)` |
| actor_scopes | isinstance (backend/app/services/agent_service.py:actor_scopes) | 149 | `isinstance(scopes, list)` |
| require_scope | AgentPermissionError | 216 | `AgentPermissionError(...)` |
| dry_run_iteration_import | _handle_agent_error | 175 | `_handle_agent_error(exc)` |
| _handle_agent_error | isinstance (backend/app/routers/agent…ng.py:_handle_agent_error) | 112 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | HTTPException (backend/app/routers/agent…ng.py:_handle_agent_error) | 113 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(...))` |
| _handle_agent_error | str (backend/app/routers/agent…ng.py:_handle_agent_error) | 113 | `str(exc)` |
| _handle_agent_error | isinstance (backend/app/routers/agent…ng.py:_handle_agent_error) | 114 | `isinstance(exc, AgentRoutingConflictError)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `actor_scopes` | `json.loads` | 146 |
| external_call | `actor_scopes` | `isinstance` | 149 |
| external_call | `_handle_agent_error` | `isinstance` | 112 |
| external_call | `_handle_agent_error` | `HTTPException` | 113 |
| external_call | `_handle_agent_error` | `isinstance` | 114 |
| step_limit | `dry_run_iteration_import` | `first 12 steps` | 0 |
| truncated_flow | `dry_run_iteration_import` | `depth limit` | 0 |

## Behavior

Shows exactly what a JSON plan import would create, change or remove, and writes nothing. The real import writer runs inside a rollback-only command and the target iteration is compared before and after, so the preview and the eventual write cannot drift. The result lists tasks, dependencies, links, dates, team members and profiles, counts them, and carries a review digest binding the canonical file, the revisions of every iteration the import reserves and the exact change set. The file is size-capped (tasks, team members, levels of subtasks, dependency references and vacations), the run is time-bounded, and only one dry run runs at a time per process; another is refused as busy.

# apply_agent_profile_preset

**Entry point:** `apply_agent_profile_preset` (`http`)
**Source:** [agent_catalog](../modules/agent_catalog.md)
**Modules touched:** [agent_catalog](../modules/agent_catalog.md), [agent_planning_service](../modules/agent_planning_service.md), [agent_service](../modules/agent_service.md), [commands](../modules/commands.md), and 4 more

**Complete modules touched:**

- [agent_catalog](../modules/agent_catalog.md)
- [agent_planning_service](../modules/agent_planning_service.md)
- [agent_service](../modules/agent_service.md)
- [commands](../modules/commands.md)
- [models_agent](../modules/models_agent.md)
- [not_found](../modules/not_found.md)
- [routers_agent_planning](../modules/routers_agent_planning.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as apply_agent_profile_preset
    participant p1 as AgentPlanningService.apply_profile_preset
    participant p2 as _handle_agent_error
    participant p3 as AgentPlanningService
    participant p4 as AgentPlanningService._execute
    participant p5 as require_scope
    participant p6 as AgentPlanningService._replay
    participant p7 as commit_or_flush
    participant p8 as actor_has_scope
    participant p9 as is_plain_lookup_error
    participant p10 as AgentPermissionError
    participant p11 as validate_idempotency_key
    participant p12 as AgentPlanningReceipt
    participant p13 as AgentIdempotencyRecord
    participant p14 as AgentPlanningService._request_hash
    participant p15 as current_command
    participant p16 as AgentConflictError
    participant p17 as actor_scopes
    participant p18 as isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p19 as TeamMemberProfileResponse.model_validate
    participant p20 as HTTPException
    participant p21 as str
    participant p22 as exc.detail
    p0->>p1: AgentPlanningService.apply_profile_preset
    p0->>p2: _handle_agent_error
    p0->>p3: AgentPlanningService
    p1->>p4: AgentPlanningService._execute
    p4->>p5: require_scope
    p4->>p6: AgentPlanningService._replay
    p4->>p7: commit_or_flush
    p5->>p8: actor_has_scope
    p2->>p9: is_plain_lookup_error
    p4->>p10: AgentPermissionError
    p4->>p11: validate_idempotency_key
    p4->>p12: AgentPlanningReceipt
    p4->>p13: AgentIdempotencyRecord
    p4->>p14: AgentPlanningService._request_hash
    p7->>p15: current_command
    p6->>p16: AgentConflictError
    p8->>p17: actor_scopes
    p2-->>p18: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentPermissionError)
    p0-->>p19: TeamMemberProfileResponse.model_validate(receipt.result)
    p2-->>p20: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(...))
    p2-->>p21: str(exc)
    p2-->>p18: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p2-->>p20: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p22: exc.detail
    p2-->>p18: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p2-->>p20: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p22: exc.detail
    p2-->>p18: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentConflictError)
    p2-->>p20: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(...))
    p2-->>p21: str(exc)
```

> Call sequence diagram shows 30 of 89 interactions; 59 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 43 (33 omitted); unresolved 3 of 22 (19 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/agent_planning_service.py:AgentPlanningService._execute` | 3 | - | external | 3 |
| `backend/app/services/agent_service.py:actor_scopes` | 7 | - | external | 2 |
| `backend/app/services/agent_service.py:require_scope` | 5 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/services/agent_planning_service.py:AgentPlanningService._execute` | 3 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/services/agent_planning_service.py:AgentPlanningService._execute` | 3 | - | unresolved | 8 |
| `backend/app/services/agent_service.py:validate_idempotency_key` | 15 | - | external | 6 |
| `backend/app/services/agent_service.py:validate_idempotency_key` | 15 | - | unresolved | 1 |
| `backend/app/services/agent_planning_service.py:AgentPlanningService._replay` | 24 | - | unresolved | 4 |
> Omission summary shows 8 of 20 groups; 12 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 25; effect analysis evaluated: 17, partial: 1, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 18 source steps with known totals: observed: 131, emitted: 123, omitted: 8. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `apply_agent_profile_preset` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `AgentPlanningService.apply_profile_preset` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `AgentPlanningService._execute` | `available` | `evaluated` | `available` | `20` | `20` | `0` |
| `isinstance (backend/app/services/agen…ntPlanningService._execute)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_scope` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `actor_has_scope` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `actor_scopes` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `json.loads (backend/app/services/agent_service.py:actor_scopes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentPermissionError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `any (backend/app/services/agen…ntPlanningService._execute)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `actor_has_scope` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. apply_agent_profile_preset"]
    s2["2. AgentPlanningService.apply_profile_preset"]
    s3["3. AgentPlanningService._execute"]
    s4["4. isinstance (backend/app/services/agen…ntPlanningService._execute)"]
    s5["5. require_scope"]
    s6["6. actor_has_scope"]
    s7["7. actor_scopes"]
    s8["8. json.loads (backend/app/services/agent_service.py:actor_scopes)"]
    s9["9. isinstance (backend/app/services/agent_service.py:actor_scopes)"]
    s10["10. AgentPermissionError"]
    s11["11. any (backend/app/services/agen…ntPlanningService._execute)"]
    s12["12. actor_has_scope"]
    s1 -->|"AgentPlanningService.apply_profile_preset(preset_key, actor, command=command)"| s2
    s2 -->|"AgentPlanningService._execute(…)"| s3
    s3 -. "isinstance (backend/app/services/agen…ntPlanningService._execute)(scope, str)" .-> s4
    s3 -->|"require_scope(actor, scope)"| s5
    s5 -->|"actor_has_scope(actor, scope)"| s6
    s6 -->|"actor_scopes(actor)"| s7
    s7 -. "json.loads (backend/app/services/agent_service.py:actor_scopes)(actor.scopes)" .-> s8
    s7 -. "isinstance (backend/app/services/agent_service.py:actor_scopes)(scopes, list)" .-> s9
    s5 -->|"AgentPermissionError(...)"| s10
    s3 -. "any (backend/app/services/agen…ntPlanningService._execute)(...)" .-> s11
    s3 -->|"actor_has_scope(actor, item)"| s12
    b0["mutation self.db.add"]
    s3 -. "mutation self.db.add" .-> b0
    click s1 "../modules/agent_catalog.md"
    click s2 "../modules/agent_planning_service.md"
    click s3 "../modules/agent_planning_service.md"
    click s5 "../modules/agent_service.md"
    click s6 "../modules/agent_service.md"
    click s7 "../modules/agent_service.md"
    click s10 "../modules/agent_service.md"
    click s12 "../modules/agent_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `apply_agent_profile_preset` | `preset_key: str`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)]` | - | - | `TeamMemberProfileResponse.model_validate(...)` |
| `AgentPlanningService.apply_profile_preset` | `preset_key: str`, `actor: AgentActor`, `command: AgentPlanningCommandContext` | - | - | `...` |
| `AgentPlanningService._execute` | `actor: AgentActor`, `scope: str \| tuple[str, ...]`, `operation: str`, `target_type: str`, `idempotency_target_id: int`, `command: AgentPlanningCommandContext`, `request_payload: dict[str, Any]`, `mutate: Mutation` | `self.db.info`, `self.db`, `IntegrityError`, `AgentConflictError` | `audited_request[...]` | `replay`, `receipt`, `receipt`, `replay`, `replay`, `replay` |
| `isinstance (backend/app/services/agen…ntPlanningService._execute)` | - | - | - | - |
| `require_scope` | `actor: AgentActor`, `scope: str` | - | - | - |
| `actor_has_scope` | `actor: AgentActor`, `scope: str` | - | - | `...` |
| `actor_scopes` | `actor: AgentActor` | `json` | - | `...` |
| `json.loads (backend/app/services/agent_service.py:actor_scopes)` | - | - | - | - |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | - | - | - | - |
| `AgentPermissionError` | - | - | - | - |
| `any (backend/app/services/agen…ntPlanningService._execute)` | - | - | - | - |
| `actor_has_scope` | `actor: AgentActor`, `scope: str` | - | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| apply_agent_profile_preset | AgentPlanningService.apply_profile_preset | 274 | `AgentPlanningService(db).apply_profile_preset(preset_key, actor, command=command)` |
| AgentPlanningService.apply_profile_preset | AgentPlanningService._execute | 703 | `self._execute(actor=actor, scope='team:write', operation='planning.profile_preset.apply', target_type='team_member_profile', idempotency_target_id=0, command=command, request_payload=payload, mutate=mutate)` |
| AgentPlanningService._execute | isinstance (backend/app/services/agen…ntPlanningService._execute) | 155 | `isinstance(scope, str)` |
| AgentPlanningService._execute | require_scope | 156 | `require_scope(actor, scope)` |
| require_scope | actor_has_scope | 215 | `actor_has_scope(actor, scope)` |
| actor_has_scope | actor_scopes | 154 | `actor_scopes(actor)` |
| actor_scopes | json.loads (backend/app/services/agent_service.py:actor_scopes) | 146 | `json.loads(actor.scopes)` |
| actor_scopes | isinstance (backend/app/services/agent_service.py:actor_scopes) | 149 | `isinstance(scopes, list)` |
| require_scope | AgentPermissionError | 216 | `AgentPermissionError(...)` |
| AgentPlanningService._execute | any (backend/app/services/agen…ntPlanningService._execute) | 157 | `any(...)` |
| AgentPlanningService._execute | actor_has_scope | 157 | `actor_has_scope(actor, item)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `self.db.add` | `AgentPlanningService._execute` | 203 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `AgentPlanningService._execute` | `isinstance` | 155 |
| external_call | `actor_scopes` | `json.loads` | 146 |
| external_call | `actor_scopes` | `isinstance` | 149 |
| external_call | `AgentPlanningService._execute` | `any` | 157 |
| step_limit | `apply_agent_profile_preset` | `first 12 steps` | 0 |

## Behavior

This flow starts at `apply_agent_profile_preset` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

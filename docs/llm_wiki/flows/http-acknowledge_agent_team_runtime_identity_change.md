# acknowledge_agent_team_runtime_identity_change

**Entry point:** `acknowledge_agent_team_runtime_identity_change` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [routers_agent](../modules/routers_agent.md), [schemas_agent_planning](../modules/schemas_agent_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as acknowledge_agent_team_runtime_identity_change
    participant p1 as AgentPlanningCommandContext
    participant p2 as service.acknowledge_runtime_identity_change
    participant p3 as _handle_agent_error
    participant p4 as isinstance
    participant p5 as getattr
    participant p6 as str
    participant p7 as HTTPException
    participant p8 as exc.detail
    p0->>p1: AgentPlanningCommandContext
    p0-->>p2: service.acknowledge_runtime_identity_change(actor, actor_key, data, command=command)
    p0->>p3: _handle_agent_error
    p3-->>p4: isinstance(exc, AgentPermissionError)
    p3-->>p5: getattr(exc, 'code', 'agent_permission_denied')
    p3-->>p6: str(exc)
    p3-->>p6: str(exc)
    p3-->>p7: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p3-->>p4: isinstance(exc, AgentRoutingConflictError)
    p3-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p8: exc.detail
    p3-->>p4: isinstance(exc, AgentTeamSetupConflictError)
    p3-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p8: exc.detail
    p3-->>p4: isinstance(exc, TaskVersionConflictError)
    p3-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p8: exc.detail
    p3-->>p4: isinstance(exc, AgentConflictError)
    p3-->>p6: str(exc)
    p3-->>p6: str(exc)
    p3-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p3-->>p4: isinstance(exc, LookupError)
    p3-->>p6: str(exc)
    p3-->>p6: str(exc)
    p3-->>p7: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p3-->>p4: isinstance(exc, ValueError)
    p3-->>p6: str(exc)
    p3-->>p6: str(exc)
    p3-->>p7: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
```

> Call sequence diagram shows 29 of 29 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 23 of 23 (0 omitted); unresolved 4 of 4 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 1, partial: 1, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 24, emitted: 20, omitted: 4. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `acknowledge_agent_team_runtime_identity_change` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `AgentPlanningCommandContext` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `service.acknowledge_runtime_identity_change` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `14` | `10` | `4` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. acknowledge_agent_team_runtime_identity_change"]
    s2["2. AgentPlanningCommandContext"]
    s3["3. service.acknowledge_runtime_identity_change"]
    s4["4. _handle_agent_error"]
    s5["5. isinstance"]
    s6["6. getattr"]
    s7["7. str"]
    s8["8. str"]
    s9["9. HTTPException"]
    s10["10. isinstance"]
    s11["11. HTTPException"]
    s12["12. exc.detail"]
    s1 -->|"AgentPlanningCommandContext(idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)"| s2
    s1 -. "service.acknowledge_runtime_identity_change(actor, actor_key, data, command=command)" .-> s3
    s1 -->|"_handle_agent_error(exc, structured=True)"| s4
    s4 -. "isinstance(exc, AgentPermissionError)" .-> s5
    s4 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s6
    s4 -. "str(exc)" .-> s7
    s4 -. "str(exc)" .-> s8
    s4 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s9
    s4 -. "isinstance(exc, AgentRoutingConflictError)" .-> s10
    s4 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s11
    s4 -. "exc.detail(data not statically known)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/schemas_agent_planning.md"
    click s4 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `acknowledge_agent_team_runtime_identity_change` | `actor_key: str`, `data: AgentTeamRuntimeIdentityChangeAcknowledgement`, `response: Response`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]`, `idempotency_key: Annotated[str, Header(alias='Idempotency-Key')]`, `rationale: Annotated[str, Header(alias='X-Agent-Rationale')]`, `correlation_id: Annotated[str, Header(alias='X-Correlation-ID')]` | - | `response.headers[...]` | `result` |
| `AgentPlanningCommandContext` | - | - | - | - |
| `service.acknowledge_runtime_identity_change` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError`, `status` | - | - |
| `isinstance` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| acknowledge_agent_team_runtime_identity_change | AgentPlanningCommandContext | 722 | `AgentPlanningCommandContext(idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)` |
| acknowledge_agent_team_runtime_identity_change | service.acknowledge_runtime_identity_change | 727 | `service.acknowledge_runtime_identity_change(actor, actor_key, data, command=command)` |
| acknowledge_agent_team_runtime_identity_change | _handle_agent_error | 731 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance | 405 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | getattr | 407 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 407 | `str(exc)` |
| _handle_agent_error | str | 409 | `str(exc)` |
| _handle_agent_error | HTTPException | 411 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance | 412 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 413 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_agent_error | exc.detail | 413 | `exc.detail(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `acknowledge_agent_team_runtime_identity_change` | `service.acknowledge_runtime_identity_change` | 727 |
| external_call | `_handle_agent_error` | `isinstance` | 405 |
| external_call | `_handle_agent_error` | `getattr` | 407 |
| external_call | `_handle_agent_error` | `HTTPException` | 411 |
| external_call | `_handle_agent_error` | `isinstance` | 412 |
| external_call | `_handle_agent_error` | `HTTPException` | 413 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 413 |
| step_limit | `acknowledge_agent_team_runtime_identity_change` | `first 12 steps` | 0 |

## Behavior

Settles a team member's changed runtime identity on an operator's word. A change is recorded when a runtime acknowledges under another instance identity than the one that held the seat; nothing the runtime sends settles it, so a takeover cannot hide itself. The route is a sensitive admin write: a signed-in admin needs a live step-up elevation (a trusted-local browser a local admin code).

The request names the topology, member, both instance identities and an idempotency key. Under the member lock it refuses a member acknowledging its own change, a member with no unsettled change (`agent_team_runtime_identity_not_changed`) and identities that differ from the change on record (`agent_team_runtime_identity_change_mismatch`, returning both identities). A repeated key replays the earlier receipt; the same key for another change is refused. On success the change fields are cleared and an `agent.team_runtime_identity_change_acknowledged` event names the member, both identities and the rationale. While a refused runtime instance is on record, contact authenticated with the member's key no longer updates its `last_seen_at`.

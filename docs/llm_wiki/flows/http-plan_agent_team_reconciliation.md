# plan_agent_team_reconciliation

**Entry point:** `plan_agent_team_reconciliation` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as plan_agent_team_reconciliation
    participant p1 as service.plan
    participant p2 as _handle_agent_error
    participant p3 as isinstance
    participant p4 as getattr
    participant p5 as str
    participant p6 as HTTPException
    participant p7 as exc.detail
    p0-->>p1: service.plan(actor, data)
    p0->>p2: _handle_agent_error
    p2-->>p3: isinstance(exc, AgentPermissionError)
    p2-->>p4: getattr(exc, 'code', 'agent_permission_denied')
    p2-->>p5: str(exc)
    p2-->>p5: str(exc)
    p2-->>p6: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p2-->>p3: isinstance(exc, AgentRoutingConflictError)
    p2-->>p6: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p7: exc.detail
    p2-->>p3: isinstance(exc, AgentTeamSetupConflictError)
    p2-->>p6: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p7: exc.detail
    p2-->>p3: isinstance(exc, TaskVersionConflictError)
    p2-->>p6: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p7: exc.detail
    p2-->>p3: isinstance(exc, AgentConflictError)
    p2-->>p5: str(exc)
    p2-->>p5: str(exc)
    p2-->>p6: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p2-->>p3: isinstance(exc, LookupError)
    p2-->>p5: str(exc)
    p2-->>p5: str(exc)
    p2-->>p6: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p2-->>p3: isinstance(exc, ValueError)
    p2-->>p5: str(exc)
    p2-->>p5: str(exc)
    p2-->>p6: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
```

> Call sequence diagram shows 28 of 28 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 23 of 23 (0 omitted); unresolved 4 of 4 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 1, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 18, emitted: 14, omitted: 4. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `plan_agent_team_reconciliation` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `service.plan` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `14` | `10` | `4` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. plan_agent_team_reconciliation"]
    s2["2. service.plan"]
    s3["3. _handle_agent_error"]
    s4["4. isinstance"]
    s5["5. getattr"]
    s6["6. str"]
    s7["7. str"]
    s8["8. HTTPException"]
    s9["9. isinstance"]
    s10["10. HTTPException"]
    s11["11. exc.detail"]
    s12["12. isinstance"]
    s1 -. "service.plan(actor, data)" .-> s2
    s1 -->|"_handle_agent_error(exc, structured=True)"| s3
    s3 -. "isinstance(exc, AgentPermissionError)" .-> s4
    s3 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s5
    s3 -. "str(exc)" .-> s6
    s3 -. "str(exc)" .-> s7
    s3 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s8
    s3 -. "isinstance(exc, AgentRoutingConflictError)" .-> s9
    s3 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s10
    s3 -. "exc.detail(data not statically known)" .-> s11
    s3 -. "isinstance(exc, AgentTeamSetupConflictError)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `plan_agent_team_reconciliation` | `data: AgentTeamPlanRequest`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]` | - | - | `...` |
| `service.plan` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError`, `status` | - | - |
| `isinstance` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `isinstance` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| plan_agent_team_reconciliation | service.plan | 590 | `service.plan(actor, data)` |
| plan_agent_team_reconciliation | _handle_agent_error | 592 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance | 405 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | getattr | 407 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 407 | `str(exc)` |
| _handle_agent_error | str | 409 | `str(exc)` |
| _handle_agent_error | HTTPException | 411 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance | 412 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 413 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_agent_error | exc.detail | 413 | `exc.detail(data not statically known)` |
| _handle_agent_error | isinstance | 414 | `isinstance(exc, AgentTeamSetupConflictError)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `plan_agent_team_reconciliation` | `service.plan` | 590 |
| external_call | `_handle_agent_error` | `isinstance` | 405 |
| external_call | `_handle_agent_error` | `getattr` | 407 |
| external_call | `_handle_agent_error` | `HTTPException` | 411 |
| external_call | `_handle_agent_error` | `isinstance` | 412 |
| external_call | `_handle_agent_error` | `HTTPException` | 413 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 413 |
| external_call | `_handle_agent_error` | `isinstance` | 414 |
| step_limit | `plan_agent_team_reconciliation` | `first 12 steps` | 0 |

## Behavior

`POST /api/agent/team-setup/plan` compares a team manifest with the stored topology and returns the reconciliation actions, blocker codes, warnings and the manifest digest. A member whose key delivery is pending or uncertain blocks only the actions that touch it: an action that changes that member, or gives another member its credential or runtime reference, is blocked with `credential_delivery_uncertain`, while a plan that leaves the member unchanged proceeds and carries a `credential_delivery_uncertain` warning naming it; that member stays disabled until its delivery is recovered.

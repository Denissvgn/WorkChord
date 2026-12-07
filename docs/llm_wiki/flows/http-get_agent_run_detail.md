# get_agent_run_detail

**Entry point:** `get_agent_run_detail` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_run_read_service](../modules/agent_run_read_service.md), [routers_agent](../modules/routers_agent.md), [schemas_agent](../modules/schemas_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_run_detail
    participant p1 as service.get_run
    participant p2 as HTTPException
    participant p3 as run_harness_sessions
    participant p4 as _run_detail_response
    participant p5 as (…).scalars().all
    participant p6 as AgentRunEventResponse
    participant p7 as (…).scalars
    participant p8 as service.event_to_payload
    participant p9 as db.execute
    participant p10 as AgentHarnessSession.model_construct
    participant p11 as select(…).where(…).order_by
    participant p12 as AgentRunDetailResponse
    participant p13 as select(…).where
    participant p14 as select
    participant p15 as service.list_to_payload
    participant p16 as AgentHarnessSession.run_id.in_
    participant p17 as sorted
    participant p18 as sessions[…].append
    p0-->>p1: service.get_run(run_id)
    p0-->>p2: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Agent run not found')
    p0->>p3: run_harness_sessions
    p0->>p4: _run_detail_response
    p3-->>p5: (…).scalars().all
    p4->>p6: AgentRunEventResponse
    p3-->>p7: (…).scalars
    p4-->>p8: service.event_to_payload(evt.payload)
    p3-->>p9: db.execute(...)
    p4-->>p10: AgentHarnessSession.model_construct(kind=kind, session_id=session_id)
    p3-->>p11: select(…).where(…).order_by(AgentHarnessSession.run_id, AgentHarnessSession.position)
    p4->>p12: AgentRunDetailResponse
    p3-->>p13: select(…).where(AgentHarnessSession.run_id.in_(...))
    p4-->>p8: service.event_to_payload(run.run_metadata)
    p3-->>p14: select(AgentHarnessSession)
    p4-->>p15: service.list_to_payload(run.artifact_links)
    p3-->>p16: AgentHarnessSession.run_id.in_(sorted(...))
    p3-->>p17: sorted(sessions)
    p3-->>p18: sessions[…].append((...))
```

> Call sequence diagram shows 19 of 19 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 3 (0 omitted); unresolved 12 of 12 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 3, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 12, emitted: 12, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_run_detail` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `service.get_run` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `run_harness_sessions` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `(…).scalars().all` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).scalars` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where(…).order_by` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentHarnessSession.run_id.in_` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `sorted` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_run_detail"]
    s2["2. service.get_run"]
    s3["3. HTTPException"]
    s4["4. run_harness_sessions"]
    s5["5. (…).scalars().all"]
    s6["6. (…).scalars"]
    s7["7. db.execute"]
    s8["8. select(…).where(…).order_by"]
    s9["9. select(…).where"]
    s10["10. select"]
    s11["11. AgentHarnessSession.run_id.in_"]
    s12["12. sorted"]
    s1 -. "service.get_run(run_id)" .-> s2
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Agent run not found')" .-> s3
    s1 -->|"run_harness_sessions(service.db, [...])"| s4
    s4 -. "(…).scalars().all(data not statically known)" .-> s5
    s4 -. "(…).scalars(data not statically known)" .-> s6
    s4 -. "db.execute(...)" .-> s7
    s4 -. "select(…).where(…).order_by(AgentHarnessSession.run_id, AgentHarnessSession.position)" .-> s8
    s4 -. "select(…).where(AgentHarnessSession.run_id.in_(...))" .-> s9
    s4 -. "select(AgentHarnessSession)" .-> s10
    s4 -. "AgentHarnessSession.run_id.in_(sorted(...))" .-> s11
    s4 -. "sorted(sessions)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s4 "../modules/agent_run_read_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_run_detail` | `run_id: int`, `service: Annotated[AgentService, Depends(get_agent_service)]`, `_: Annotated[None, Depends(require_agent_read_access)]` | `status` | - | `_run_detail_response(...)` |
| `service.get_run` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `run_harness_sessions` | `db`, `runs` | - | - | `sessions` |
| `(…).scalars().all` | - | - | - | - |
| `(…).scalars` | - | - | - | - |
| `db.execute` | - | - | - | - |
| `select(…).where(…).order_by` | - | - | - | - |
| `select(…).where` | - | - | - | - |
| `select` | - | - | - | - |
| `AgentHarnessSession.run_id.in_` | - | - | - | - |
| `sorted` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_run_detail | service.get_run | 1755 | `service.get_run(run_id)` |
| get_agent_run_detail | HTTPException | 1757 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Agent run not found')` |
| get_agent_run_detail | run_harness_sessions | 1758 | `run_harness_sessions(service.db, [...])` |
| run_harness_sessions | (…).scalars().all | 40 | `(await db.execute(select(AgentHarnessSession).where(AgentHarnessSession.run_id.in_(sorted(sessions))).order_by(AgentHarnessSession.run_id, AgentHarnessSession.position))).scalars().all(data not statically known)` |
| run_harness_sessions | (…).scalars | 40 | `(await db.execute(select(AgentHarnessSession).where(AgentHarnessSession.run_id.in_(sorted(sessions))).order_by(AgentHarnessSession.run_id, AgentHarnessSession.position))).scalars(data not statically known)` |
| run_harness_sessions | db.execute | 40 | `db.execute(...)` |
| run_harness_sessions | select(…).where(…).order_by | 41 | `select(AgentHarnessSession).where(AgentHarnessSession.run_id.in_(sorted(sessions))).order_by(AgentHarnessSession.run_id, AgentHarnessSession.position)` |
| run_harness_sessions | select(…).where | 41 | `select(AgentHarnessSession).where(AgentHarnessSession.run_id.in_(...))` |
| run_harness_sessions | select | 41 | `select(AgentHarnessSession)` |
| run_harness_sessions | AgentHarnessSession.run_id.in_ | 42 | `AgentHarnessSession.run_id.in_(sorted(...))` |
| run_harness_sessions | sorted | 42 | `sorted(sessions)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_run_detail` | `service.get_run` | 1755 |
| external_call | `get_agent_run_detail` | `HTTPException` | 1757 |
| unresolved_call | `run_harness_sessions` | `(await db.execute(select(AgentHarnessSession).where(AgentHarnessSession.run_id.in_(sorted(sessions))).order_by(AgentHarnessSession.run_id, AgentHarnessSession.position))).scalars().all` | 40 |
| unresolved_call | `run_harness_sessions` | `(await db.execute(select(AgentHarnessSession).where(AgentHarnessSession.run_id.in_(sorted(sessions))).order_by(AgentHarnessSession.run_id, AgentHarnessSession.position))).scalars` | 40 |
| unresolved_call | `run_harness_sessions` | `db.execute` | 40 |
| unresolved_call | `run_harness_sessions` | `select(AgentHarnessSession).where(AgentHarnessSession.run_id.in_(sorted(sessions))).order_by` | 41 |
| unresolved_call | `run_harness_sessions` | `select(AgentHarnessSession).where` | 41 |
| external_call | `run_harness_sessions` | `select` | 41 |
| unresolved_call | `run_harness_sessions` | `AgentHarnessSession.run_id.in_` | 42 |
| external_call | `run_harness_sessions` | `sorted` | 42 |
| step_limit | `get_agent_run_detail` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_agent_run_detail` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

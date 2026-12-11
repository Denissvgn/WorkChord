# list_agent_runs

**Entry point:** `list_agent_runs` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_run_read](../modules/agent_run_read.md), [agent_run_read_service](../modules/agent_run_read_service.md), [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), and 6 more

**Complete modules touched:**

- [agent_run_read](../modules/agent_run_read.md)
- [agent_run_read_service](../modules/agent_run_read_service.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [execution_usage_service](../modules/execution_usage_service.md)
- [not_found](../modules/not_found.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_execution_usage](../modules/schemas_execution_usage.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_agent_runs
    participant p1 as require_scope
    participant p2 as _handle_agent_error
    participant p3 as AgentRunReadService.list
    participant p4 as get_agent_actor
    participant p5 as _reads_work_as_person
    participant p6 as AgentRunReadService
    participant p7 as actor_has_scope
    participant p8 as run_identity
    participant p9 as ExecutionUsageService.response
    participant p10 as AgentPermissionError
    participant p11 as run_harness_filter
    participant p12 as run_harness_sessions
    participant p13 as internal_authority
    participant p14 as is_plain_lookup_error
    participant p15 as AgentRunReadItem
    participant p16 as AgentAssignmentActorSummary
    participant p17 as AgentRunHarness
    participant p18 as actor_scopes
    participant p19 as ExecutionUsageResponse
    participant p20 as as_utc
    participant p21 as HTTPException (backend/app/routers/agent.py:list_agent_runs)
    participant p22 as service.db.info.get (backend/app/routers/agent.py:list_agent_runs)
    participant p23 as service.db.info.get (backend/app/routers/agent.py:get_agent_actor)
    participant p24 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p25 as bool
    participant p26 as select (backend/app/services/agen…:AgentRunReadService.list)
    participant p27 as HTTPException (backend/app/routers/agent.py:get_agent_actor)
    participant p28 as query.where
    participant p29 as service.authenticate
    p0->>p1: require_scope
    p0->>p2: _handle_agent_error
    p0->>p3: AgentRunReadService.list
    p0->>p4: get_agent_actor
    p0->>p5: _reads_work_as_person
    p0->>p6: AgentRunReadService
    p1->>p7: actor_has_scope
    p3->>p8: run_identity
    p3->>p9: ExecutionUsageService.response
    p1->>p10: AgentPermissionError
    p3->>p11: run_harness_filter
    p3->>p12: run_harness_sessions
    p3->>p13: internal_authority
    p2->>p14: is_plain_lookup_error
    p3->>p15: AgentRunReadItem
    p3->>p16: AgentAssignmentActorSummary
    p3->>p17: AgentRunHarness
    p7->>p18: actor_scopes
    p9->>p19: ExecutionUsageResponse
    p8->>p20: as_utc
    p0-->>p21: HTTPException (backend/app/routers/agent.py:list_agent_runs)(status_code=status.HTTP_401_UNAUTHORIZED, detail='Sign in to read runs.')
    p0-->>p22: service.db.info.get (backend/app/routers/agent.py:list_agent_runs)('authority')
    p4-->>p23: service.db.info.get (backend/app/routers/agent.py:get_agent_actor)('agent_request_key')
    p2-->>p24: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p5-->>p25: bool(authority.projects)
    p3-->>p26: select (backend/app/services/agen…:AgentRunReadService.list)(AgentRun)
    p4-->>p27: HTTPException (backend/app/routers/agent.py:get_agent_actor)(status_code=status.HTTP_401_UNAUTHORIZED, detail='Missing X-Agent-API-Key header')
    p2-->>p24: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p3-->>p28: query.where(...)
    p4-->>p29: service.authenticate(api_key)
```

> Call sequence diagram shows 30 of 122 interactions; 92 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 46 (40 omitted); unresolved 4 of 55 (51 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/agent.py:get_agent_actor` | 2 | - | external | 1 |
| `backend/app/services/agent_service.py:actor_scopes` | 9 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 13 | - | unresolved | 5 |
| `backend/app/routers/agent.py:_handle_agent_error` | 13 | - | external | 24 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 34 | - | external | 2 |
| `backend/app/services/agent_run_read_service.py:AgentRunReadService.list` | 52 | - | unresolved | 25 |
| `backend/app/services/agent_run_read_service.py:run_harness_filter` | 56 | - | unresolved | 7 |
| `backend/app/services/agent_run_read_service.py:run_harness_filter` | 56 | - | external | 3 |
> Omission summary shows 8 of 17 groups; 9 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 22; effect analysis evaluated: 14, partial: 1, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 15 source steps with known totals: observed: 87, emitted: 80, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_agent_runs` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `get_agent_actor` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `service.db.info.get (backend/app/routers/agent.py:get_agent_actor)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:get_agent_actor)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.authenticate` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:get_agent_actor)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_scope` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `actor_has_scope` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `actor_scopes` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `json.loads` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentPermissionError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_agent_runs"]
    s2["2. get_agent_actor"]
    s3["3. service.db.info.get (backend/app/routers/agent.py:get_agent_actor)"]
    s4["4. HTTPException (backend/app/routers/agent.py:get_agent_actor)"]
    s5["5. service.authenticate"]
    s6["6. HTTPException (backend/app/routers/agent.py:get_agent_actor)"]
    s7["7. require_scope"]
    s8["8. actor_has_scope"]
    s9["9. actor_scopes"]
    s10["10. json.loads"]
    s11["11. isinstance (backend/app/services/agent_service.py:actor_scopes)"]
    s12["12. AgentPermissionError"]
    s1 -->|"get_agent_actor(service, agent_api_key)"| s2
    s2 -. "service.db.info.get (backend/app/routers/agent.py:get_agent_actor)('agent_request_key')" .-> s3
    s2 -. "HTTPException (backend/app/routers/agent.py:get_agent_actor)(status_code=status.HTTP_401_UNAUTHORIZED, detail='Missing X-Agent-API-Key header')" .-> s4
    s2 -. "service.authenticate(api_key)" .-> s5
    s2 -. "HTTPException (backend/app/routers/agent.py:get_agent_actor)(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or disabled agent API key')" .-> s6
    s1 -->|"require_scope(actor, 'planning:read')"| s7
    s7 -->|"actor_has_scope(actor, scope)"| s8
    s8 -->|"actor_scopes(actor)"| s9
    s9 -. "json.loads(actor.scopes)" .-> s10
    s9 -. "isinstance (backend/app/services/agent_service.py:actor_scopes)(scopes, list)" .-> s11
    s7 -->|"AgentPermissionError(...)"| s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/routers_agent.md"
    click s7 "../modules/agent_service.md"
    click s8 "../modules/agent_service.md"
    click s9 "../modules/agent_service.md"
    click s12 "../modules/agent_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_agent_runs` | `service: Annotated[AgentService, Depends(get_agent_service)]`, `agent_api_key: Annotated[Optional[str], Header(alias='X-Agent-API-Key')]`, `task_id: Optional[int]`, `harness_kind: Optional[str]`, `harness_session_id: Optional[str]`, `status_filter: Optional[str]`, `actor_id: Optional[int]`, `limit: int` | `AgentPermissionError`, `status` | - | `...` |
| `get_agent_actor` | `service: Annotated[AgentService, Depends(get_agent_service)]`, `api_key: Annotated[Optional[str], Header(alias='X-Agent-API-Key')]` | `status`, `status` | - | `actor` |
| `service.db.info.get (backend/app/routers/agent.py:get_agent_actor)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:get_agent_actor)` | - | - | - | - |
| `service.authenticate` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:get_agent_actor)` | - | - | - | - |
| `require_scope` | `actor: AgentActor`, `scope: str` | - | - | - |
| `actor_has_scope` | `actor: AgentActor`, `scope: str` | - | - | `...` |
| `actor_scopes` | `actor: AgentActor` | `json` | - | `...` |
| `json.loads` | - | - | - | - |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | - | - | - | - |
| `AgentPermissionError` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_agent_runs | get_agent_actor | 2267 | `get_agent_actor(service, agent_api_key)` |
| get_agent_actor | service.db.info.get (backend/app/routers/agent.py:get_agent_actor) | 231 | `service.db.info.get('agent_request_key')` |
| get_agent_actor | HTTPException (backend/app/routers/agent.py:get_agent_actor) | 233 | `HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Missing X-Agent-API-Key header')` |
| get_agent_actor | service.authenticate | 237 | `service.authenticate(api_key)` |
| get_agent_actor | HTTPException (backend/app/routers/agent.py:get_agent_actor) | 239 | `HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or disabled agent API key')` |
| list_agent_runs | require_scope | 2269 | `require_scope(actor, 'planning:read')` |
| require_scope | actor_has_scope | 215 | `actor_has_scope(actor, scope)` |
| actor_has_scope | actor_scopes | 154 | `actor_scopes(actor)` |
| actor_scopes | json.loads | 146 | `json.loads(actor.scopes)` |
| actor_scopes | isinstance (backend/app/services/agent_service.py:actor_scopes) | 149 | `isinstance(scopes, list)` |
| require_scope | AgentPermissionError | 216 | `AgentPermissionError(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_actor` | `service.db.info.get` | 231 |
| external_call | `get_agent_actor` | `HTTPException` | 233 |
| unresolved_call | `get_agent_actor` | `service.authenticate` | 237 |
| external_call | `get_agent_actor` | `HTTPException` | 239 |
| external_call | `actor_scopes` | `json.loads` | 146 |
| external_call | `actor_scopes` | `isinstance` | 149 |
| step_limit | `list_agent_runs` | `first 12 steps` | 0 |

## Behavior

Lists runs of the tasks the reader can see, newest first, filtered by task, declared harness session, status or actor. People read on the pipeline's rule, operators read all, and an agent key needs `planning:read`. Rows follow the task read scope; actors and the latest declared usage report are read internally for the visible runs. Run events, logs, artifacts, summaries and errors are not returned; run detail keeps its key requirement.

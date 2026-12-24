# list_agent_runs

**Entry point:** `list_agent_runs` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_run_read](../modules/agent_run_read.md), [agent_run_read_service](../modules/agent_run_read_service.md), [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), and 7 more

**Complete modules touched:**

- [agent_run_read](../modules/agent_run_read.md)
- [agent_run_read_service](../modules/agent_run_read_service.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [execution_usage_service](../modules/execution_usage_service.md)
- [not_found](../modules/not_found.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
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
    participant p1 as get_agent_actor
    participant p2 as require_scope
    participant p3 as _handle_agent_error
    participant p4 as refuse_person_without_role
    participant p5 as AgentRunReadService.list
    participant p6 as _reads_work_as_person
    participant p7 as AgentRunReadService
    participant p8 as actor_has_scope
    participant p9 as next_step_for
    participant p10 as refuse_person_without_agent_key
    participant p11 as run_identity
    participant p12 as ExecutionUsageService.response
    participant p13 as AgentPermissionError
    participant p14 as AuthorityError
    participant p15 as run_harness_filter
    participant p16 as run_harness_sessions
    participant p17 as internal_authority
    participant p18 as is_plain_lookup_error
    participant p19 as AgentRunReadItem
    participant p20 as AgentAssignmentActorSummary
    participant p21 as AgentRunHarness
    participant p22 as actor_scopes
    participant p23 as _fill
    participant p24 as ExecutionUsageResponse
    participant p25 as as_utc
    participant p26 as HTTPException (backend/app/routers/agent.py:list_agent_runs)
    participant p27 as service.db.info.get (backend/app/routers/agent.py:list_agent_runs)
    participant p28 as service.db.info.get (backend/app/routers/agent.py:get_agent_actor)
    participant p29 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p30 as bool
    p0->>p1: get_agent_actor
    p0->>p2: require_scope
    p0->>p3: _handle_agent_error
    p0->>p4: refuse_person_without_role
    p0->>p5: AgentRunReadService.list
    p0->>p6: _reads_work_as_person
    p0->>p7: AgentRunReadService
    p2->>p8: actor_has_scope
    p4->>p9: next_step_for
    p1->>p10: refuse_person_without_agent_key
    p5->>p11: run_identity
    p5->>p12: ExecutionUsageService.response
    p2->>p13: AgentPermissionError
    p4->>p14: AuthorityError
    p5->>p15: run_harness_filter
    p5->>p16: run_harness_sessions
    p5->>p17: internal_authority
    p3->>p18: is_plain_lookup_error
    p5->>p19: AgentRunReadItem
    p5->>p20: AgentAssignmentActorSummary
    p5->>p21: AgentRunHarness
    p8->>p22: actor_scopes
    p9->>p23: _fill
    p12->>p24: ExecutionUsageResponse
    p11->>p25: as_utc
    p0-->>p26: HTTPException (backend/app/routers/agent.py:list_agent_runs)(status_code=status.HTTP_401_UNAUTHORIZED, detail='Sign in to read runs.')
    p0-->>p27: service.db.info.get (backend/app/routers/agent.py:list_agent_runs)('authority')
    p1-->>p28: service.db.info.get (backend/app/routers/agent.py:get_agent_actor)('agent_request_key')
    p3-->>p29: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p6-->>p30: bool(authority.projects)
```

> Call sequence diagram shows 30 of 135 interactions; 105 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 48 (45 omitted); unresolved 2 of 59 (57 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:refuse_person_without_agent_key` | 4 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/routers/agent.py:get_agent_actor` | 2 | - | unresolved | 2 |
| `backend/app/routers/agent.py:get_agent_actor` | 2 | - | external | 2 |
| `backend/app/services/agent_service.py:actor_scopes` | 12 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 16 | - | external | 25 |
| `backend/app/routers/agent.py:_handle_agent_error` | 16 | - | unresolved | 5 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 37 | - | external | 2 |
| `backend/app/refusal_next_steps.py:_fill` | 56 | - | external | 2 |
> Omission summary shows 8 of 23 groups; 15 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 29; effect analysis evaluated: 20, partial: 1, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 21 source steps with known totals: observed: 113, emitted: 106, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_agent_runs` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `get_agent_actor` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `service.db.info.get (backend/app/routers/agent.py:get_agent_actor)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `refuse_person_without_agent_key` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `service.db.info.get (backend/app/routers/agent.py:get_agent_actor)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:get_agent_actor)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.authenticate` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:get_agent_actor)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_scope` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `actor_has_scope` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `actor_scopes` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. list_agent_runs"]
    s2["2. get_agent_actor"]
    s3["3. service.db.info.get (backend/app/routers/agent.py:get_agent_actor)"]
    s4["4. refuse_person_without_agent_key"]
    s5["5. AuthorityError"]
    s6["6. service.db.info.get (backend/app/routers/agent.py:get_agent_actor)"]
    s7["7. HTTPException (backend/app/routers/agent.py:get_agent_actor)"]
    s8["8. service.authenticate"]
    s9["9. HTTPException (backend/app/routers/agent.py:get_agent_actor)"]
    s10["10. require_scope"]
    s11["11. actor_has_scope"]
    s12["12. actor_scopes"]
    s1 -->|"get_agent_actor(service, agent_api_key)"| s2
    s2 -. "service.db.info.get (backend/app/routers/agent.py:get_agent_actor)('agent_request_key')" .-> s3
    s2 -->|"refuse_person_without_agent_key(service.db.info.get(...))"| s4
    s4 -->|"AuthorityError('agent_key_required', 'This request needs an agent key; signing in does not provide one.')"| s5
    s2 -. "service.db.info.get (backend/app/routers/agent.py:get_agent_actor)('authority')" .-> s6
    s2 -. "HTTPException (backend/app/routers/agent.py:get_agent_actor)(status_code=status.HTTP_401_UNAUTHORIZED, detail='Missing X-Agent-API-Key header')" .-> s7
    s2 -. "service.authenticate(api_key)" .-> s8
    s2 -. "HTTPException (backend/app/routers/agent.py:get_agent_actor)(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or disabled agent API key')" .-> s9
    s1 -->|"require_scope(actor, 'planning:read')"| s10
    s10 -->|"actor_has_scope(actor, scope)"| s11
    s11 -->|"actor_scopes(actor)"| s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/routers_agent.md"
    click s4 "../modules/app_authority.md"
    click s5 "../modules/app_authority.md"
    click s10 "../modules/agent_service.md"
    click s11 "../modules/agent_service.md"
    click s12 "../modules/agent_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_agent_runs` | `service: Annotated[AgentService, Depends(get_agent_service)]`, `agent_api_key: Annotated[Optional[str], Header(alias='X-Agent-API-Key')]`, `task_id: Optional[int]`, `harness_kind: Optional[str]`, `harness_session_id: Optional[str]`, `status_filter: Optional[str]`, `actor_id: Optional[int]`, `limit: int` | `AgentPermissionError`, `status` | - | `...` |
| `get_agent_actor` | `service: Annotated[AgentService, Depends(get_agent_service)]`, `api_key: Annotated[Optional[str], Header(alias='X-Agent-API-Key')]` | `status`, `status` | - | `actor` |
| `service.db.info.get (backend/app/routers/agent.py:get_agent_actor)` | - | - | - | - |
| `refuse_person_without_agent_key` | `authority` | - | - | `none` |
| `AuthorityError` | - | - | - | - |
| `service.db.info.get (backend/app/routers/agent.py:get_agent_actor)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:get_agent_actor)` | - | - | - | - |
| `service.authenticate` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:get_agent_actor)` | - | - | - | - |
| `require_scope` | `actor: AgentActor`, `scope: str` | - | - | - |
| `actor_has_scope` | `actor: AgentActor`, `scope: str` | - | - | `...` |
| `actor_scopes` | `actor: AgentActor` | `json` | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_agent_runs | get_agent_actor | 2327 | `get_agent_actor(service, agent_api_key)` |
| get_agent_actor | service.db.info.get (backend/app/routers/agent.py:get_agent_actor) | 235 | `service.db.info.get('agent_request_key')` |
| get_agent_actor | refuse_person_without_agent_key | 237 | `refuse_person_without_agent_key(service.db.info.get(...))` |
| refuse_person_without_agent_key | AuthorityError | 49 | `AuthorityError('agent_key_required', 'This request needs an agent key; signing in does not provide one.')` |
| get_agent_actor | service.db.info.get (backend/app/routers/agent.py:get_agent_actor) | 237 | `service.db.info.get('authority')` |
| get_agent_actor | HTTPException (backend/app/routers/agent.py:get_agent_actor) | 238 | `HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Missing X-Agent-API-Key header')` |
| get_agent_actor | service.authenticate | 242 | `service.authenticate(api_key)` |
| get_agent_actor | HTTPException (backend/app/routers/agent.py:get_agent_actor) | 244 | `HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or disabled agent API key')` |
| list_agent_runs | require_scope | 2329 | `require_scope(actor, 'planning:read')` |
| require_scope | actor_has_scope | 215 | `actor_has_scope(actor, scope)` |
| actor_has_scope | actor_scopes | 154 | `actor_scopes(actor)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_actor` | `service.db.info.get` | 235 |
| unresolved_call | `get_agent_actor` | `service.db.info.get` | 237 |
| external_call | `get_agent_actor` | `HTTPException` | 238 |
| unresolved_call | `get_agent_actor` | `service.authenticate` | 242 |
| external_call | `get_agent_actor` | `HTTPException` | 244 |
| step_limit | `list_agent_runs` | `first 12 steps` | 0 |

## Behavior

Lists runs of the tasks the reader can see, newest first, filtered by task, declared harness session, status or actor. People read on the pipeline's rule, operators read all, and an agent key needs `planning:read`. Rows follow the task read scope; actors and the latest declared usage report are read internally for the visible runs. Run events, logs, artifacts, summaries and errors are not returned; run detail keeps its key requirement.

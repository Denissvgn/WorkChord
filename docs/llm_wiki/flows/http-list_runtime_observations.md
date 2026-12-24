# list_runtime_observations

**Entry point:** `list_runtime_observations` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [refusal_next_steps](../modules/refusal_next_steps.md), [routers_agent](../modules/routers_agent.md), and 1 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [routers_agent](../modules/routers_agent.md)
- [runtime_observation_service](../modules/runtime_observation_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_runtime_observations
    participant p1 as refuse_person_without_role
    participant p2 as _refuse_agents
    participant p3 as _reads_work_as_person
    participant p4 as RuntimeObservationService.list
    participant p5 as RuntimeObservationService
    participant p6 as next_step_for
    participant p7 as AuthorityError
    participant p8 as _fill
    participant p9 as HTTPException (backend/app/routers/agent…:list_runtime_observations)
    participant p10 as db.info.get
    participant p11 as service_db.info.get
    participant p12 as bool
    participant p13 as select
    participant p14 as HTTPException (backend/app/routers/agent.py:_refuse_agents)
    participant p15 as query.where
    participant p16 as self.db.execute
    participant p17 as query.order_by(…).limit
    participant p18 as query.order_by
    participant p19 as AgentRuntimeObservation.received_at.desc
    participant p20 as AgentRuntimeObservation.id.desc
    participant p21 as list
    participant p22 as rows.scalars().all
    participant p23 as rows.scalars
    participant p24 as NEXT_STEPS.get
    participant p25 as deepcopy
    participant p26 as value.replace
    participant p27 as str
    p0->>p1: refuse_person_without_role
    p0->>p2: _refuse_agents
    p0->>p3: _reads_work_as_person
    p0->>p4: RuntimeObservationService.list
    p0->>p5: RuntimeObservationService
    p1->>p6: next_step_for
    p1->>p7: AuthorityError
    p6->>p8: _fill
    p0-->>p9: HTTPException (backend/app/routers/agent…:list_runtime_observations)(status_code=status.HTTP_401_UNAUTHORIZED, detail='Sign in to read observations.')
    p0-->>p10: db.info.get('authority')
    p2-->>p11: service_db.info.get('authority')
    p3-->>p12: bool(authority.projects)
    p4-->>p13: select(AgentRuntimeObservation)
    p2-->>p14: HTTPException (backend/app/routers/agent.py:_refuse_agents)(…)
    p4-->>p15: query.where(...)
    p4-->>p15: query.where(...)
    p4-->>p15: query.where(...)
    p4-->>p15: query.where(...)
    p4-->>p16: self.db.execute(...)
    p4-->>p17: query.order_by(…).limit(limit)
    p4-->>p18: query.order_by(AgentRuntimeObservation.received_at.desc(...), AgentRuntimeObservation.id.desc(...))
    p4-->>p19: AgentRuntimeObservation.received_at.desc
    p4-->>p20: AgentRuntimeObservation.id.desc
    p4-->>p21: list(...)
    p4-->>p22: rows.scalars().all
    p4-->>p23: rows.scalars
    p6-->>p24: NEXT_STEPS.get(...)
    p8-->>p25: deepcopy(step)
    p8-->>p26: value.replace('{task_id}', str(...))
    p8-->>p27: str(task_id)
```

> Call sequence diagram shows 30 of 32 interactions; 2 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 7 (0 omitted); unresolved 15 of 16 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/refusal_next_steps.py:_fill` | 10 | - | unresolved | 1 |
| `backend/app/refusal_next_steps.py:next_step_for` | 9 | [backend/app/refusal_next_steps.py](../modules/refusal_next_steps.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 10; effect analysis evaluated: 9, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 9 source steps with known totals: observed: 49, emitted: 49, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_runtime_observations` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `_refuse_agents` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `service_db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:_refuse_agents)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_reads_work_as_person` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `bool` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `refuse_person_without_role` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `next_step_for` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `_fill` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `deepcopy` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_runtime_observations"]
    s2["2. _refuse_agents"]
    s3["3. service_db.info.get"]
    s4["4. HTTPException (backend/app/routers/agent.py:_refuse_agents)"]
    s5["5. db.info.get"]
    s6["6. _reads_work_as_person"]
    s7["7. bool"]
    s8["8. refuse_person_without_role"]
    s9["9. next_step_for"]
    s10["10. _fill"]
    s11["11. deepcopy"]
    s12["12. value.replace"]
    s1 -->|"_refuse_agents(db, agent_api_key)"| s2
    s2 -. "service_db.info.get('authority')" .-> s3
    s2 -. "HTTPException (backend/app/routers/agent.py:_refuse_agents)(…)" .-> s4
    s1 -. "db.info.get('authority')" .-> s5
    s1 -->|"_reads_work_as_person(authority)"| s6
    s6 -. "bool(authority.projects)" .-> s7
    s1 -->|"refuse_person_without_role(authority, 'Reading runtime observations needs a project role or a workspace role.', variant='ask_for_project_or_workspace_role')"| s8
    s8 -->|"next_step_for(WORKSPACE_ROLE_REQUIRED, variant=variant)"| s9
    s9 -->|"_fill(VARIANTS[...], task_id)"| s10
    s10 -. "deepcopy(step)" .-> s11
    s10 -. "value.replace('{task_id}', str(...))" .-> s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/routers_agent.md"
    click s6 "../modules/routers_agent.md"
    click s8 "../modules/routers_agent.md"
    click s9 "../modules/refusal_next_steps.md"
    click s10 "../modules/refusal_next_steps.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_runtime_observations` | `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `agent_api_key: Annotated[Optional[str], Header(alias='X-Agent-API-Key')]`, `task_id: Optional[int]`, `run_id: Optional[int]`, `harness_kind: Optional[str]`, `harness_session_id: Optional[str]`, `limit: int` | `status` | - | `...` |
| `_refuse_agents` | `service_db`, `agent_api_key` | `status` | - | - |
| `service_db.info.get` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:_refuse_agents)` | - | - | - | - |
| `db.info.get` | - | - | - | - |
| `_reads_work_as_person` | `authority` | - | - | `...` |
| `bool` | - | - | - | - |
| `refuse_person_without_role` | `authority`, `message: str`, `variant: str` | `WORKSPACE_ROLE_REQUIRED`, `WORKSPACE_ROLE_REQUIRED`, `status` | `extra[...]` | `none` |
| `next_step_for` | `code: str \| None`, `task_id: int \| None`, `variant: str \| None` | `VARIANTS` | - | `_fill(...)`, `...` |
| `_fill` | `step: dict[str, Any]`, `task_id: int \| None` | - | `step[...]` | `step` |
| `deepcopy` | - | - | - | - |
| `value.replace` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_runtime_observations | _refuse_agents | 2431 | `_refuse_agents(db, agent_api_key)` |
| _refuse_agents | service_db.info.get | 2380 | `service_db.info.get('authority')` |
| _refuse_agents | HTTPException (backend/app/routers/agent.py:_refuse_agents) | 2382 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Runtime observations are advisory and are not available to agents.')` |
| list_runtime_observations | db.info.get | 2432 | `db.info.get('authority')` |
| list_runtime_observations | _reads_work_as_person | 2433 | `_reads_work_as_person(authority)` |
| _reads_work_as_person | bool | 579 | `bool(authority.projects)` |
| list_runtime_observations | refuse_person_without_role | 2434 | `refuse_person_without_role(authority, 'Reading runtime observations needs a project role or a workspace role.', variant='ask_for_project_or_workspace_role')` |
| refuse_person_without_role | next_step_for | 504 | `next_step_for(WORKSPACE_ROLE_REQUIRED, variant=variant)` |
| next_step_for | _fill | 499 | `_fill(VARIANTS[...], task_id)` |
| _fill | deepcopy | 485 | `deepcopy(step)` |
| _fill | value.replace | 487 | `value.replace('{task_id}', str(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `_refuse_agents` | `service_db.info.get` | 2380 |
| external_call | `_refuse_agents` | `HTTPException` | 2382 |
| unresolved_call | `list_runtime_observations` | `db.info.get` | 2432 |
| external_call | `_fill` | `deepcopy` | 485 |
| unresolved_call | `_fill` | `value.replace` | 487 |
| step_limit | `list_runtime_observations` | `first 12 steps` | 0 |

## Behavior

Lists observations for people (on the pipeline's read rule), observers and operators, newest first, filtered by task, run or harness session. The request's task read scope applies, so rows without a task are visible only to operators and trusted-local readers. Agent keys get 403, so agents cannot steer on observations.

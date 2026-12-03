# test_run_harness_sessions Module

**Path:** `backend/tests/test_run_harness_sessions.py`

## Description

A run's owner declares harness sessions after begin and on resume; run reads return and match every one.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_agent_tools` |
| `app.models.agent` | `AgentActor`, `AgentHarnessSession`, `AgentRun`, `AgentTaskAssignment` |
| `app.models.identity` | `Principal`, `ProjectMembership` |
| `app.models.task` | `Task` |
| `app.schemas.agent` | `AgentRunResponse`, `AgentRunCreate` |
| `app.server_features` | `SERVER_FEATURES` |
| `app.services` | `agent_service` |
| `app.services.agent_service` | `AgentService` |
| `app.utils.time` | `utc_now` |
| `datetime` | `timedelta` |
| `json` | `json` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_observer_sessions` | `local_store` |
| `tests.test_review_harness_sessions` | `MALFORMED` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_run_harness_sessions.py"]
    n1 --> n0
    click n1 "../modules/test_run_harness_sessions.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `seed_run` | *(async)* `(factory, scenario, *, harness = None, status = 'running', lease = timedelta(minutes=30), task_key = 'planned')` | — | An assignment-bound run of the worker, holding a live claim unless ``lease`` is negative. |
| `declare` | `(agent, run_id, body)` | — | — |
| `worker` | `(scenario)` | — | — |
| `other_actor` | `(scenario)` | — | — |
| `stored` | *(async)* `(factory)` | — | — |
| `test_a_run_without_a_session_declares_its_first_and_a_resumed_one_in_order` | *(async)* `(local_store)` | — | — |
| `test_a_begin_time_session_stays_first_and_lists_and_filters_match_any_declared_pair` | *(async)* `(local_store)` | — | — |
| `test_other_actors_terminal_runs_stale_claims_and_malformed_pairs_are_refused` | *(async)* `(local_store)` | — | — |
| `test_declaring_needs_runs_write` | *(async)* `(local_store)` | — | — |
| `test_a_run_keeps_a_bounded_number_of_sessions` | *(async)* `(local_store, monkeypatch)` | — | — |
| `test_the_mcp_tool_declares_and_run_detail_returns_the_sessions` | *(async)* `(local_store)` | — | — |
| `test_an_assigned_worker_cannot_declare_on_a_legacy_unbound_run` | *(async)* `(local_store)` | — | — |
| `test_a_managed_worker_declares_and_people_read_only_runs_of_their_projects` | *(async)* `(managed_store)` | — | — |
| `test_a_managed_worker_without_execute_role_is_refused` | *(async)* `(managed_store)` | — | — |
| `test_the_feature_is_listed_for_clients` | *(async)* `()` | — | — |
| `test_a_run_response_that_did_not_read_declarations_omits_them` | `()` | — | — |

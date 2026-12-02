# test_review_harness_sessions Module

**Path:** `backend/tests/test_review_harness_sessions.py`

## Description

An assigned verifier declares the runtime sessions of its review; assignment reads return them in order.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_agent_tools` |
| `app.commands` | `command_transaction` |
| `app.models.agent` | `AgentActor`, `AgentHarnessSession`, `AgentTaskAssignment` |
| `app.models.identity` | `Principal`, `ProjectMembership` |
| `app.models.task` | `Task` |
| `app.schemas.agent` | `AgentHarnessSession`, `AgentReviewVerdict`, `AgentTaskAssignmentResponse` |
| `app.server_features` | `SERVER_FEATURES` |
| `app.services` | `agent_work_service` |
| `app.utils.time` | `utc_now` |
| `json` | `json` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_observer_sessions` | `local_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_review_harness_sessions.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_review_harness_sessions.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `seed_review` | *(async)* `(factory, scenario, *, scopes = ('verification:read', 'verification:write', 'assignments:read'))` | — | A live verification assignment for the verifier on the resolved task, and an execution one for the worker. |
| `declare` | `(agent, assignment_id, body)` | — | — |
| `verifier` | `(scenario)` | — | — |
| `worker` | `(scenario)` | — | — |
| `test_a_malformed_path_like_or_credential_shaped_pair_is_refused` | `(body)` | `@pytest.mark.parametrize('body', MALFORMED)` | — |
| `test_the_assigned_verifier_declares_first_and_resumed_sessions_in_order` | *(async)* `(local_store)` | — | — |
| `test_other_actors_other_purposes_and_closed_reviews_are_refused` | *(async)* `(local_store)` | — | — |
| `test_a_verifier_without_verification_write_cannot_declare` | *(async)* `(local_store)` | — | — |
| `test_an_assignment_keeps_a_bounded_number_of_sessions` | *(async)* `(local_store, monkeypatch)` | — | — |
| `test_the_mcp_tool_declares_through_the_same_command` | *(async)* `(local_store)` | — | — |
| `managed_verifier` | *(async)* `(factory, scenario, role)` | — | — |
| `test_a_managed_verifier_needs_its_project_review_role_and_people_read_only_their_projects` | *(async)* `(managed_store)` | — | — |
| `test_the_feature_is_listed_for_clients` | *(async)* `()` | — | — |
| `test_an_older_verdict_payload_and_responses_without_declarations_are_unchanged` | *(async)* `()` | — | — |
| `test_a_declared_review_still_records_its_verdict_and_then_takes_no_more_sessions` | *(async)* `(local_store)` | — | — |

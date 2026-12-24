# test_agent_route_permission_matrix Module

**Path:** `backend/tests/test_agent_route_permission_matrix.py`

## Description

Every agent route answers each kind of caller as decided in the table below.

The routes come from the application's route table, so a new one fails here until it
has a decision. A 401 tells the browser that its session ended: a signed-in person or
a paired observer that merely may not use a route gets a coded 403 instead. A trusted-local
caller has no session credential, so a route only an agent key opens answers it 401.

## Imports

| Source | Symbols |
|--------|---------|
| `app.admin_read` | `ADMIN_READ_AUDIT_ACTION` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentTaskAssignment` |
| `app.models.identity` | `CommandAudit`, `Principal`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.task` | `Task` |
| `app.models.user_session` | `UserSession` |
| `app.routers.agent_skill_bundles` | `require_agent_skill_bundle_access` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.identity_service` | `digest` |
| `app.utils.time` | `utc_now` |
| `datetime` | `timedelta` |
| `fastapi` | `Header` |
| `fastapi.routing` | `APIRoute` |
| `pytest` | `pytest` |
| `re` | `re` |
| `sqlalchemy` | `func`, `select` |
| `tests.support.routes` | `api_operations` |
| `tests.test_agent_admin_session` | `create_agent`, `open_session` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_observer_sessions` | `approve_with`, `bearer`, `exchange`, `local_store`, `pair_managed`, `start` |
| `typing` | `Annotated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_agent_route_permission_matrix.py"]
    n1 --> n0
    click n1 "../modules/test_agent_route_permission_matrix.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `routes` | `(text: str) -> list[str]` | — | — |
| `answers` | `(norole, member, operator, norole_observer, member_observer, local, local_observer)` | — | — |
| `_dependency_calls` | `(dependant)` | — | — |
| `agent_operations` | `(operations) -> set[str]` | — | The operations of the route table that take an agent's credential. |
| `class_of` | `() -> dict[str, str]` | — | — |
| `test_every_agent_route_has_an_access_decision` | `()` | — | — |
| `test_a_route_added_without_a_decision_is_found` | `()` | — | — |
| `sweep` | *(async)* `(connection, scenario, operations = None, *, missing_ids = False)` | — | Send every operation once and return (status, code, detail) for each. |
| `mismatches` | `(results, caller)` | — | — |
| `add_person` | *(async)* `(factory, token, *, workspace_role = None, expired = False, revoked = False)` | — | — |
| `person` | `(token, csrf = 'csrf-matrix')` | — | — |
| `stored_state` | *(async)* `(factory)` | — | — |
| `skill_bundles_need_a_key` | `(monkeypatch)` | `@pytest.fixture(autouse=True)` | — |
| `test_each_person_gets_a_coded_refusal_that_keeps_the_session` | *(async)* `(managed_store)` | — | — |
| `test_a_refusal_does_not_say_whether_the_record_exists` | *(async)* `(managed_store)` | — | — |
| `test_the_trusted_local_browser_and_its_observer_keep_their_access` | *(async)* `(local_store)` | — | — |
| `credential_exceptions` | `(caller)` | — | — |
| `test_missing_invalid_and_ended_credentials_keep_their_401` | *(async)* `(managed_store)` | — | — |
| `add_agent` | *(async)* `(factory, scenario, name, scopes)` | — | — |
| `test_agents_are_judged_by_scope_and_role_and_never_get_a_persons_answer` | *(async)* `(managed_store)` | — | — |
| `test_an_agents_read_only_session_writes_nothing_and_gets_no_persons_answer` | *(async)* `(managed_store)` | — | — |

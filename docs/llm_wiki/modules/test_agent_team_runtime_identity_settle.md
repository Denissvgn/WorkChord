# test_agent_team_runtime_identity_settle Module

**Path:** `backend/tests/test_agent_team_runtime_identity_settle.py`

## Description

A changed runtime identity settles on an operator's acknowledgement, and a refused instance is not contact.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `TaskEvent` |
| `app.models.identity` | `CommandAudit`, `Principal`, `WorkspaceMembership` |
| `app.models.user_session` | `UserSession` |
| `app.routers.agent` | `_handle_agent_error` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.agent_team_setup` | `AgentTeamRuntimeIdentityChangeAcknowledgement` |
| `app.services.agent_service` | `AgentService`, `hash_api_key`, `AgentPermissionError` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupConflictError`, `AgentTeamSetupService`, `AgentTeamSetupPermissionError` |
| `app.services.identity_service` | `digest` |
| `app.utils.time` | `utc_now` |
| `asyncio` | `asyncio` |
| `datetime` | `timedelta` |
| `fastapi` | `HTTPException` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession`, `async_sessionmaker`, `create_async_engine` |
| `tests.test_agent_team_runtime_identity` | `WORKER`, `acknowledgement_for`, `stored`, `team`, `worker_status` |
| `tests.test_agent_team_setup` | `operator`, `example_payload`, `example_payload` |
| `tests.test_agent_team_setup_stored_contract` | `TOPOLOGY_KEY`, `operator_client` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_agent_team_runtime_identity_settle.py"]
    n1 --> n0
    click n1 "../modules/test_agent_team_runtime_identity_settle.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (17) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 1 |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `command` | `(key: str = 'settle-identity-1') -> AgentPlanningCommandContext` | — | — |
| `settle_request` | `(previous: str, acknowledged: str \| None) -> AgentTeamRuntimeIdentityChangeAcknowledgement` | — | — |
| `changed_team` | *(async)* `(db: AsyncSession)` | — | A worker whose seat was taken by a runtime without an identity after the genuine one acknowledged. |
| `backdate_contact` | *(async)* `(db: AsyncSession, actor_id: int, days: int = 30) -> None` | — | — |
| `last_seen` | *(async)* `(db: AsyncSession, actor_id: int)` | — | — |
| `test_a_change_stays_until_an_operator_names_both_identities` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_a_new_change_after_settling_is_recorded_again` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_only_an_operator_settles_a_change` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_a_member_cannot_settle_a_change_of_its_own_identity` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_the_operator_command_over_http_is_audited` | *(async)* `(db_session: AsyncSession, monkeypatch: pytest.MonkeyPatch) -> None` | — | — |
| `test_a_refused_instance_is_not_contact_and_the_member_stays_stale` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_after_a_refusal_the_accepted_instance_is_contact_again` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_a_refusal_before_the_first_acknowledgement_leaves_the_member_unobserved` | *(async)* `(db_session: AsyncSession) -> None` | — | — |
| `test_settling_and_refused_contact_on_each_database` | *(async)* `(delivery_store) -> None` | — | — |
| `settle_headers` | `(key: str) -> dict[str, str]` | — | — |
| `settle_body` | `(previous: str) -> dict[str, str \| None]` | — | — |
| `managed_client` | `(token: str \| None = None, **headers: str) -> httpx.AsyncClient` | — | — |
| `changed_member_state` | *(async)* `(factory) -> str` | — | — |
| `test_an_admin_session_confirms_admin_access_before_settling_a_change` | *(async)* `(managed_store) -> None` | — | — |
| `admin_agent` | *(async)* `(db: AsyncSession, workspace_role: str \| None) -> int` | — | An agent holding the admin scope, with the given workspace role or none; returns its principal ID. |
| `test_the_admin_key_and_an_admin_agent_key_settle_without_confirming` | *(async)* `(managed_store, credential) -> None` | `@pytest.mark.parametrize('credential', ['admin_key', 'agent_key'])` | — |
| `assert_workspace_role_refusal` | `(response: httpx.Response, principal_id: int, workspace_role: str \| None) -> None` | — | — |
| `test_an_admin_agent_key_without_the_operator_role_is_told_to_get_it` | *(async)* `(managed_store, workspace_role) -> None` | `@pytest.mark.parametrize('workspace_role', [None, 'member'])` | — |
| `test_an_admin_agent_key_without_a_workspace_role_cannot_apply_a_team` | *(async)* `(managed_store) -> None` | — | — |
| `test_an_admin_agent_key_without_a_workspace_role_cannot_plan_a_team` | *(async)* `(managed_store, monkeypatch) -> None` | — | — |
| `test_a_concurrent_duplicate_replays_the_receipt` | *(async)* `(postgres_schema_database) -> None` | `@pytest.mark.postgresql`, `@pytest.mark.allow_network` | Two requests with one idempotency key: the second waits on the member lock and replays the first's receipt. |

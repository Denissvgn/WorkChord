# test_workspace_admin_authority Module

**Path:** `backend/tests/test_workspace_admin_authority.py`

## Description

The workspace admin capability: one authority check for every admin route.

A workspace admin is a signed-in person whose workspace role is owner or
operator, or the static admin key. The matrix below walks the admin route
classes and checks each credential against them.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.database` | `request_command_mode` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor` |
| `app.models.capacity` | `PlanningState` |
| `app.models.identity` | `CommandAudit`, `Principal`, `ProjectMembership`, `WorkspaceAuthorityState`, `WorkspaceMembership` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task` |
| `app.models.user_session` | `UserSession` |
| `app.routers` | `llm` |
| `app.routers.agent` | `workspace_admin_actor` |
| `app.services.agent_service` | `acts_as_authenticated_operator`, `is_admin_key_principal`, `is_operator_principal` |
| `app.services.identity_service` | `digest` |
| `app.utils.time` | `utc_now` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `starlette.requests` | `Request` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_workspace_admin_authority.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_workspace_admin_authority.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 4 | 2 |

> All 18 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `elevated_sessions` | *(async)* `(managed_store)` | `@pytest.fixture(autouse=True)` | Both people's sessions hold a live elevation, so these tests see the admin capability alone. |
| `client` | `(token = None, csrf = None, **headers)` | — | — |
| `key_client` | `(**headers)` | — | — |
| `observer_client` | `()` | — | — |
| `set_role` | *(async)* `(factory, principal_id, role)` | — | — |
| `add_observer` | *(async)* `(factory, principal_id)` | — | — |
| `system_principal_id` | *(async)* `(factory)` | — | — |
| `admin_reads` | `(scenario)` | — | — |
| `admin_writes` | `(scenario, principal_ids)` | — | — |
| `refused` | `(response)` | — | — |
| `test_non_admin_sessions_are_refused_every_admin_route` | *(async)* `(managed_store, role)` | `@pytest.mark.parametrize('role', [None, 'member'])` | — |
| `test_admin_sessions_and_the_key_pass_every_admin_route` | *(async)* `(managed_store, credential)` | `@pytest.mark.parametrize('credential', ['owner', 'operator', 'key'])` | — |
| `test_settings_stay_readable_to_members_and_unredacted_for_admins` | *(async)* `(managed_store)` | — | — |
| `test_read_only_admin_session_reads_but_never_writes` | *(async)* `(managed_store)` | — | — |
| `test_admin_session_write_without_a_valid_csrf_token_is_refused` | *(async)* `(managed_store)` | — | — |
| `test_revoking_admin_ends_access_on_the_next_request_of_an_open_session` | *(async)* `(managed_store)` | — | — |
| `membership_audits` | *(async)* `(factory, principal_id)` | — | — |
| `test_owner_grants_and_revokes_admin_with_attributed_audit` | *(async)* `(managed_store)` | — | — |
| `test_a_non_owner_admin_cannot_grant_or_revoke_admin` | *(async)* `(managed_store, target_role)` | `@pytest.mark.parametrize('target_role', ['operator', 'owner'])` | — |
| `test_a_member_cannot_grant_admin` | *(async)* `(managed_store)` | — | — |
| `test_the_last_owner_stays_unless_the_key_changes_it` | *(async)* `(managed_store)` | — | — |
| `test_admin_writes_are_attributed_to_the_session_person_or_the_key` | *(async)* `(managed_store)` | — | — |
| `test_team_writes_by_a_person_name_that_person_not_the_key` | *(async)* `(managed_store)` | — | — |
| `test_authoring_helpers_need_project_edit_not_the_admin_key` | *(async)* `(managed_store)` | — | — |
| `test_disabling_an_admin_follows_the_grant_rules` | *(async)* `(managed_store)` | — | — |
| `test_a_member_without_a_project_role_cannot_use_the_authoring_helpers` | *(async)* `(managed_store)` | — | — |
| `test_explain_schedule_does_not_reveal_a_foreign_iteration` | *(async)* `(managed_store)` | — | — |
| `_schedule_state` | *(async)* `(factory, iteration_id)` | — | — |
| `test_explaining_a_schedule_changes_no_dates_or_revisions_and_still_audits` | *(async)* `(managed_store)` | — | — |
| `test_explaining_a_schedule_leaves_nothing_behind_without_the_audit_write` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `test_only_the_explain_schedule_route_runs_as_a_preview` | *(async)* `(method, path, mode)` | `@pytest.mark.parametrize(('method', 'path', 'mode'), [('POST', '/api/iterations/7/explain-schedule', 'preview'), ('POST', '/api/iterations/7/schedule/preview', 'preview'), ('PATCH', '/api/agent/model-cards/explain-schedule', 'apply'), ('POST', '/api/agent/model-cards/explain-schedule', 'apply'), ('POST', '/api/iterations/7/explain-schedule/extra', 'apply'), ('POST', '/api/iterations/seven/explain-schedule', 'apply')])` | — |

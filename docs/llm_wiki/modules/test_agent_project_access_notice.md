# test_agent_project_access_notice Module

**Path:** `backend/tests/test_agent_project_access_notice.py`

## Description

An agent key without a project role is told why it sees nothing; one with a role sees no notice.

On a managed workspace an agent reads only the projects its principal holds a role in.
The server reports a missing role on the agent's identity and team status reads, on
every REST response and on its refusals, lists such agents on the roster, and never
grants a role by itself.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.authority` | `Authority`, `AuthorityError` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor` |
| `app.models.identity` | `Principal`, `ProjectMembership` |
| `app.project_access` | `NOTICE_HEADER`, `actor_project_access`, `project_access_notice` |
| `app.services.system_settings_service` | `RuntimeSettingsService` |
| `app.utils.not_found` | `NotFoundError` |
| `json` | `json` |
| `mcp.server.fastmcp.exceptions` | `ToolError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/config.py"]
    n2["backend/app/mcp_server.py"]
    n3["backend/app/models/agent.py"]
    n4["backend/app/models/identity.py"]
    n5["backend/app/project_access.py"]
    n6["backend/app/services/system_settings_service.py"]
    n7["backend/app/utils/not_found.py"]
    n8["backend/tests/test_agent_project_access_notice.py"]
    n9["backend/tests/test_delivery_scenarios.py"]
    n10["backend/tests/test_managed_authority.py"]
    n0 --> n1
    n0 --> n3
    n0 --> n4
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n5
    n5 --> n0
    n5 --> n1
    n5 --> n4
    n6 --> n1
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n7
    n8 --> n9
    n8 --> n10
    n10 --> n0
    n10 --> n1
    n10 --> n3
    n10 --> n4
    n10 --> n9
    click n0 "../modules/app_authority.md"
    click n1 "../modules/config.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/models_agent.md"
    click n4 "../modules/models_identity.md"
    click n5 "../modules/app_project_access.md"
    click n6 "../modules/system_settings_service.md"
    click n7 "../modules/not_found.md"
    click n8 "../modules/test_agent_project_access_notice.md"
    click n9 "../modules/test_delivery_scenarios.md"
    click n10 "../modules/test_managed_authority.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [app_project_access](../modules/app_project_access.md) |
| Outbound | [system_settings_service](../modules/system_settings_service.md) |
| Outbound | [not_found](../modules/not_found.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `keys` | `(scenario)` | — | The worker holds an executor role in the first project; the verifier holds none. |
| `principal_of` | *(async)* `(factory, actor_id)` | — | — |
| `assert_notice` | `(notice, principal_id)` | — | — |
| `test_only_a_managed_agent_without_a_project_role_is_marked` | `()` | — | — |
| `test_me_and_capabilities_give_the_reason_and_next_step_only_without_a_role` | *(async)* `(managed_store)` | — | — |
| `test_empty_reads_carry_the_header_and_refusals_carry_the_reason` | *(async)* `(managed_store)` | — | — |
| `test_a_role_ends_the_notice_and_the_server_grants_none_itself` | *(async)* `(managed_store)` | — | — |
| `test_team_status_explains_a_missing_role` | *(async)* `(managed_store)` | — | — |
| `test_the_roster_says_which_agents_read_no_project` | *(async)* `(managed_store)` | — | — |
| `test_every_agent_reads_the_workspace_on_a_trusted_local_one` | *(async)* `(managed_store, monkeypatch)` | — | — |
| `mcp_store` | `(managed_store)` | `@pytest.fixture` | — |
| `call` | *(async)* `(name, key, **arguments)` | — | — |
| `test_mcp_capabilities_and_refusals_carry_the_same_notice` | *(async)* `(mcp_store)` | — | — |
| `test_a_missing_task_is_reported_as_not_found_over_mcp` | *(async)* `(mcp_store)` | — | — |
| `test_a_refusal_unrelated_to_reading_keeps_its_envelope` | `()` | — | — |
| `set_workspace_language` | *(async)* `(factory, language)` | — | — |
| `test_me_reports_the_workspace_language_to_every_session_and_to_nobody_signed_in` | *(async)* `(managed_store)` | — | — |

# test_release_deployments Module

**Path:** `backend/tests/test_release_deployments.py`

## Description

A release keeps a history of its deployments, written over REST and MCP within its project.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority`, `AuthorityError` |
| `app.mcp_agent_tools` | `list_release_deployments`, `record_release_deployment` |
| `app.mcp_server` | `mcp` |
| `app.models.identity` | `ProjectMembership`, `WorkspaceMembership` |
| `app.models.release` | `ReleaseDeployment` |
| `app.schemas.release` | `ReleaseDeploymentCreate` |
| `app.services.agent_service` | `AgentConflictError` |
| `datetime` | `datetime`, `timedelta`, `timezone` |
| `pydantic` | `ValidationError` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/mcp_agent_tools.py"]
    n2["backend/app/mcp_server.py"]
    n3["backend/app/models/identity.py"]
    n4["backend/app/models/release.py"]
    n5["backend/app/schemas/release.py"]
    n6["backend/app/services/agent_service.py"]
    n7["backend/tests/test_delivery_scenarios.py"]
    n8["backend/tests/test_managed_authority.py"]
    n9["backend/tests/test_release_deployments.py"]
    n0 --> n3
    n1 --> n5
    n1 --> n6
    n2 --> n0
    n2 --> n1
    n2 --> n6
    n6 --> n0
    n6 --> n3
    n7 --> n6
    n8 --> n0
    n8 --> n3
    n8 --> n7
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n6
    n9 --> n7
    n9 --> n8
    click n0 "../modules/app_authority.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/models_identity.md"
    click n4 "../modules/models_release.md"
    click n5 "../modules/schemas_release.md"
    click n6 "../modules/agent_service.md"
    click n7 "../modules/test_delivery_scenarios.md"
    click n8 "../modules/test_managed_authority.md"
    click n9 "../modules/test_release_deployments.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_release](../modules/models_release.md) |
| Outbound | [schemas_release](../modules/schemas_release.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `deployment` | `(**overrides)` | — | — |
| `editor_headers` | `(index)` | — | — |
| `agent_authority` | `(project_id, role)` | — | — |
| `create_release` | *(async)* `(tokens, project_id)` | — | — |
| `test_rest_and_mcp_deployments_appear_on_the_release_newest_first` | *(async)* `(managed_store)` | — | — |
| `test_a_repeated_deployment_is_recorded_once_and_a_distinct_one_is_added` | *(async)* `(managed_store)` | — | — |
| `test_callers_without_permission_on_the_owning_project_are_refused` | *(async)* `(managed_store)` | — | — |
| `test_only_safe_allow_listed_facts_are_accepted` | `(overrides)` | `@pytest.mark.parametrize('overrides', [{'recovery_point_reference': '/var/lib/workchord/backups/latest.dump'}, {'recovery_point_reference': 's3://bucket/backups/latest'}, {'recovery_point_reference': 'postgresql://user:pass@db/workchord'}, {'recovery_point_reference': 'backup:token-1234'}, {'recovery_point_reference': 'backup:C:\\backups\\x'}, {'environment': '../production'}, {'environment': '/srv/workchord'}, {'source_revision': 'main'}, {'receipt_digest': 'sha256:' + '1' * 64}, {'receipt_digest': None}, {'acceptance_decision': 'not_run'}, {'acceptance_decision': 'shipped'}, {'deployed_at': '2026-11-25T10:00:00'}, {'downtime_seconds': -1}, {'receipt': {'raw': 'receipt'}}, {'api_key': 'wcagent_x'}])` | — |
| `test_a_future_deployment_time_is_refused` | `()` | — | — |
| `test_a_deployment_without_acceptance_has_no_receipt` | `()` | — | — |
| `test_removing_a_project_removes_its_release_deployments` | *(async)* `(managed_store)` | — | — |
| `test_the_mcp_tools_are_registered_with_their_scopes` | *(async)* `()` | — | — |

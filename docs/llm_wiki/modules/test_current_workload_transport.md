# test_current_workload_transport Module

**Path:** `backend/tests/test_current_workload_transport.py`

## Description

Authenticated workload reads use current effort and respect project visibility.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.models.identity` | `ProjectMembership`, `WorkspaceMembership` |
| `app.models.task` | `Task` |
| `app.models.task_replacement` | `TaskReplacement` |
| `app.models.team_member` | `TeamMember` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.identity_service` | `IdentityService` |
| `datetime` | `UTC`, `datetime` |
| `httpx` | `httpx` |
| `json` | `json` |
| `tests.test_capacity_adjustments` | `client`, `managed`, `restore_settings_cache`, `shared_person` |
| `tests.test_review_provenance` | `database_engines` |
| `tests.test_team_pm_dispatch` | `db_session_factory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_server.py"]
    n1["backend/app/models/identity.py"]
    n2["backend/app/models/task.py"]
    n3["backend/app/models/task_replacement.py"]
    n4["backend/app/models/team_member.py"]
    n5["backend/app/services/agent_service.py"]
    n6["backend/app/services/identity_service.py"]
    n7["backend/tests/test_capacity_adjustments.py"]
    n8["backend/tests/test_current_workload_transport.py"]
    n9["backend/tests/test_review_provenance.py"]
    n10["backend/tests/test_team_pm_dispatch.py"]
    n0 --> n5
    n0 --> n6
    n2 --> n4
    n3 --> n2
    n4 --> n2
    n5 --> n1
    n5 --> n2
    n5 --> n4
    n6 --> n1
    n6 --> n4
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n7 --> n9
    n7 --> n10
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
    n9 --> n6
    n9 --> n10
    n10 --> n0
    n10 --> n1
    n10 --> n4
    n10 --> n6
    click n0 "../modules/mcp_server.md"
    click n1 "../modules/models_identity.md"
    click n2 "../modules/models_task.md"
    click n3 "../modules/models_task_replacement.md"
    click n4 "../modules/team_member.md"
    click n5 "../modules/agent_service.md"
    click n6 "../modules/identity_service.md"
    click n7 "../modules/test_capacity_adjustments.md"
    click n8 "../modules/test_current_workload_transport.md"
    click n9 "../modules/test_review_provenance.md"
    click n10 "../modules/test_team_pm_dispatch.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [models_task_replacement](../modules/models_task_replacement.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [agent_service](../modules/agent_service.md) |
| Outbound | [identity_service](../modules/identity_service.md) |
| Outbound | [test_capacity_adjustments](../modules/test_capacity_adjustments.md) |
| Outbound | [test_review_provenance](../modules/test_review_provenance.md) |
| Outbound | [test_team_pm_dispatch](../modules/test_team_pm_dispatch.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_authenticated_workload_reads` | *(async)* `(db_session, db_session_factory, profile_factory, team_member_factory, actor_factory, monkeypatch)` | `@database_engines` | — |

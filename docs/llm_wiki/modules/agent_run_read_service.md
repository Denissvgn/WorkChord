# agent_run_read_service Module

**Path:** `backend/app/services/agent_run_read_service.py`

## Description

List runs for readers within the task read scope.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.models.agent` | `AgentActor`, `AgentHarnessSession`, `AgentRun` |
| `app.models.execution_usage` | `ExecutionUsageRecord` |
| `app.schemas.agent` | `AgentAssignmentActorSummary` |
| `app.schemas.agent_run_read` | `AgentRunHarness`, `AgentRunReadItem` |
| `app.services.execution_usage_service` | `ExecutionUsageService`, `run_identity` |
| `sqlalchemy` | `and_`, `or_`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/authority.py"]
    n1["backend/app/mcp_agent_tools.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/models/execution_usage.py"]
    n4["backend/app/routers/agent.py"]
    n5["backend/app/schemas/agent.py"]
    n6["backend/app/schemas/agent_run_read.py"]
    n7["backend/app/services/agent_run_read_service.py"]
    n8["backend/app/services/agent_service.py"]
    n9["backend/app/services/agent_work_service.py"]
    n10["backend/app/services/execution_usage_service.py"]
    n0 --> n2
    n1 --> n2
    n1 --> n5
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n4 --> n0
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n6 --> n5
    n7 --> n0
    n7 --> n2
    n7 --> n3
    n7 --> n5
    n7 --> n6
    n7 --> n10
    n8 --> n0
    n8 --> n2
    n8 --> n5
    n8 --> n7
    n8 --> n9
    n9 --> n0
    n9 --> n2
    n9 --> n5
    n9 --> n7
    n9 --> n8
    n10 --> n0
    n10 --> n2
    n10 --> n3
    n10 --> n8
    click n0 "../modules/app_authority.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/models_execution_usage.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/schemas_agent.md"
    click n6 "../modules/agent_run_read.md"
    click n7 "../modules/agent_run_read_service.md"
    click n8 "../modules/agent_service.md"
    click n9 "../modules/agent_work_service.md"
    click n10 "../modules/execution_usage_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [routers_agent](../modules/routers_agent.md) |
| Inbound | [agent_service](../modules/agent_service.md) |
| Inbound | [agent_work_service](../modules/agent_work_service.md) |
| Outbound | [app_authority](../modules/app_authority.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_execution_usage](../modules/models_execution_usage.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [agent_run_read](../modules/agent_run_read.md) |
| Outbound | [execution_usage_service](../modules/execution_usage_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [AgentRunReadService](../entities/AgentRunReadService.md) | 50 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `run_harness_filter` | `(harness_kind = None, harness_session_id = None)` | — | Runs that declared a session matching every given field, in one declaration. |
| `run_harness_sessions` | *(async)* `(db, runs) -> dict[int, list[tuple[str, str]]]` | — | Each run's declared ``(kind, session_id)`` pairs in order: the first, then later ones. |

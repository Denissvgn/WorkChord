# AgentPipelinePage

**Location:** `backend/app/schemas/agent.py:665`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_agent](../modules/schemas_agent.md)

## Description

_Auto-generated from `AgentPipelinePage` in `backend/app/schemas/agent.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `stage` | `AgentPipelineStage` | `stage` | Yes | No | — | — | — | — |
| `items` | `list[AgentPipelineRecoveryTask]` | `items` | Yes | No | — | — | — | — |
| `next_cursor` | `str \| None` | `next_cursor` | Yes | Yes | — | — | — | — |
| `counts` | `dict[AgentPipelineStage, int]` | `counts` | Yes | No | — | — | — | — |
| `agents` | `list[str]` | `agents` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentPipelinePage (backend/app/schemas/agent.py)"]
    n1["BaseModel"]
    n2["get_agent_pipeline_page (backend/app/mcp_agent_tools.py)"]
    n3["agent_get_pipeline_page (backend/app/mcp_server.py)"]
    n4["get_agent_pipeline_page (backend/app/routers/agent.py)"]
    n5["PipelineReadService._cursor_position (backend/app/services/pipeline_read_service.py)"]
    n6["PipelineReadService.page (backend/app/services/pipeline_read_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_agent.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_server.md"
    click n4 "../modules/routers_agent.md"
    click n5 "../modules/pipeline_read_service.md"
    click n6 "../modules/pipeline_read_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_agent](../modules/schemas_agent.md) | 0 | `agents`, `counts`, `items`, `next_cursor`, `stage` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_agent_pipeline_page` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `agent_get_pipeline_page` | type_reference | [mcp_server](../modules/mcp_server.md) | — |
| `get_agent_pipeline_page` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `PipelineReadService._cursor_position` | type_reference | [pipeline_read_service](../modules/pipeline_read_service.md) | — |
| `PipelineReadService.page` | call | [pipeline_read_service](../modules/pipeline_read_service.md) | 1 |
| `PipelineReadService.page` | type_reference | [pipeline_read_service](../modules/pipeline_read_service.md) | — |

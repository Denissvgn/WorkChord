# pipeline_filters Module

**Path:** `backend/app/services/pipeline_filters.py`

## Description

Pipeline board filters applied before counting or slicing a column.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.agent` | `AgentPipelinePageQuery` |
| `app.schemas.task` | `TaskResponse` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/schemas/agent.py"]
    n1["backend/app/schemas/task.py"]
    n2["backend/app/services/pipeline_filters.py"]
    n3["backend/app/services/pipeline_read_service.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    click n0 "../modules/schemas_agent.md"
    click n1 "../modules/schemas_task.md"
    click n2 "../modules/pipeline_filters.md"
    click n3 "../modules/pipeline_read_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [pipeline_read_service](../modules/pipeline_read_service.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [schemas_task](../modules/schemas_task.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `has_task_filters` | `(query: AgentPipelinePageQuery) -> bool` | — | — |
| `_planning_issue` | `(task: TaskResponse, issue: str) -> bool` | — | — |
| `_delivery_signal` | `(task: TaskResponse) -> bool` | — | — |
| `task_matches_pipeline_filters` | `(task: TaskResponse, query: AgentPipelinePageQuery, group_slugs: set[str]) -> bool` | — | — |

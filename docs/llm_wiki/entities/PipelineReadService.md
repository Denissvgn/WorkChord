# PipelineReadService

**Location:** `backend/app/services/pipeline_read_service.py:54`
**Kind:** Class
**Bases:** —
**Module:** [pipeline_read_service](../modules/pipeline_read_service.md)

## Description

_Auto-generated from `PipelineReadService` in `backend/app/services/pipeline_read_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession, tasks: TaskService)` | — | — |
| `_eligible` | `()` | `@staticmethod` | — |
| `_task_options` | `(*, full: bool)` | `@staticmethod` | — |
| `legacy` | *(async)* `() -> dict[str, list[TaskResponse]]` | — | — |
| `page` | *(async)* `(query: AgentPipelinePageQuery) -> AgentPipelinePage` | — | — |
| `_cursor_position` | `(query: AgentPipelinePageQuery, digest: str) -> tuple[int, int] \| None` | `@staticmethod` | — |
| `_classify` | *(async)* `(tasks: list[Task], now: datetime, read: ReworkReadCache) -> list[_ColumnTask]` | — | — |
| `_responses` | *(async)* `(entries: list[_ColumnTask], models: dict[int, Task]) -> list[TaskResponse]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PipelineReadService (backend/app/services/pipeline_read_service.py)"]
    n1["get_agent_pipeline_page (backend/app/mcp_agent_tools.py)"]
    n2["get_agent_pipeline_page (backend/app/routers/agent.py)"]
    n3["AgentService.get_pipeline (backend/app/services/agent_service.py)"]
    n4["backend/tests/test_github_reads_configuration.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/pipeline_read_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/test_github_reads_configuration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [pipeline_read_service](../modules/pipeline_read_service.md) | 8 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_agent_pipeline_page` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_agent_pipeline_page` | call | [routers_agent](../modules/routers_agent.md) | 1 |
| `AgentService.get_pipeline` | call | [agent_service](../modules/agent_service.md) | 1 |
| `test_github_reads_configuration` | import | [test_github_reads_configuration](../modules/test_github_reads_configuration.md) | — |

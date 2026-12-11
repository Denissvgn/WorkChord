# InvalidPipelineCursor

**Location:** `backend/app/services/pipeline_read_service.py:37`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [pipeline_read_service](../modules/pipeline_read_service.md)

## Description

A continuation cursor belongs to a different stage or filter set.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["InvalidPipelineCursor (backend/app/services/pipeline_read_service.py)"]
    n1["ValueError"]
    n2["backend/app/routers/agent.py"]
    n3["PipelineReadService._cursor_position (backend/app/services/pipeline_read_service.py)"]
    n4["backend/tests/test_pipeline_row_cap.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/pipeline_read_service.md"
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/pipeline_read_service.md"
    click n4 "../modules/test_pipeline_row_cap.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [pipeline_read_service](../modules/pipeline_read_service.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent` | import | [routers_agent](../modules/routers_agent.md) | — |
| `PipelineReadService._cursor_position` | call | [pipeline_read_service](../modules/pipeline_read_service.md) | 1 |
| `test_pipeline_row_cap` | import | [test_pipeline_row_cap](../modules/test_pipeline_row_cap.md) | — |

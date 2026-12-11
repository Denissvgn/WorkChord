# _ColumnTask

**Location:** `backend/app/services/pipeline_read_service.py:42`
**Kind:** Class
**Bases:** —
**Module:** [pipeline_read_service](../modules/pipeline_read_service.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_ColumnTask` in `backend/app/services/pipeline_read_service.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `int` | *required* | — |
| `priority` | `int` | *required* | — |
| `stage` | `AgentPipelineStage` | *required* | — |
| `flags` | `dict[str, bool]` | *required* | — |
| `handoff` | `AgentReworkHandoff \| None` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `position` | `() -> tuple[int, int]` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_ColumnTask (backend/app/services/pipeline_read_service.py)"]
    n1["PipelineReadService._classify (backend/app/services/pipeline_read_service.py)"]
    n2["PipelineReadService._responses (backend/app/services/pipeline_read_service.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/pipeline_read_service.md"
    click n1 "../modules/pipeline_read_service.md"
    click n2 "../modules/pipeline_read_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [pipeline_read_service](../modules/pipeline_read_service.md) | 1 | `flags`, `handoff`, `id`, `priority`, `stage` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PipelineReadService._classify` | call | [pipeline_read_service](../modules/pipeline_read_service.md) | 1 |
| `PipelineReadService._classify` | type_reference | [pipeline_read_service](../modules/pipeline_read_service.md) | — |
| `PipelineReadService._responses` | type_reference | [pipeline_read_service](../modules/pipeline_read_service.md) | — |

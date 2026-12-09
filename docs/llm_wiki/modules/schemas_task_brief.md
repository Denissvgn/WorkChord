# task_brief Module

**Path:** `backend/app/schemas/task_brief.py`

## Description

Canonical brief inputs and separate execution evidence/review contracts.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.task_routing` | `TaskRouting` |
| `app.utils.url_policy` | `normalize_stored_display_url` |
| `datetime` | `datetime` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `field_validator`, `model_validator` |
| `typing` | `Literal` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/schemas/task_brief.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/schemas_task_brief.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (30) |
| Inbound | `scripts` (1) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 33 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [BriefCriterion](../entities/schemas_task_brief_BriefCriterion.md) | 12 | `BaseModel` | — |
| [TaskBrief](../entities/schemas_task_brief_TaskBrief.md) | 27 | `BaseModel` | — |
| [BriefWrite](../entities/BriefWrite.md) | 52 | `BaseModel` | — |
| [BriefConvert](../entities/BriefConvert.md) | 58 | `BaseModel` | — |
| [CriterionProgress](../entities/schemas_task_brief_CriterionProgress.md) | 64 | `BaseModel` | — |
| [ProgressWrite](../entities/ProgressWrite.md) | 72 | `BaseModel` | — |
| [TaskReviewWrite](../entities/TaskReviewWrite.md) | 88 | `BaseModel` | — |
| [OwnerAcceptanceWrite](../entities/OwnerAcceptanceWrite.md) | 98 | `BaseModel` | An owner's acceptance of one resolved task without a verified review publisher. |
| [ClosedAcceptanceWrite](../entities/ClosedAcceptanceWrite.md) | 115 | `BaseModel` | An acceptance that was given for already closed work, recorded without changing its status. |
| [TaskReviewResponse](../entities/TaskReviewResponse.md) | 133 | `BaseModel` | — |
| [CurrentTaskReviewResponse](../entities/CurrentTaskReviewResponse.md) | 149 | `BaseModel` | — |

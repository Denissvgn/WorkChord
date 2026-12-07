# ClosedAcceptanceWrite

**Location:** `backend/app/schemas/task_brief.py:111`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_task_brief](../modules/schemas_task_brief.md)

## Description

An acceptance that was given for already closed work, recorded without changing its status.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `has_content` | field | reason, evidence | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_version` | `int` | `expected_version` | Yes | No | — | ge=1 | — | — |
| `brief_revision` | `int` | `brief_revision` | Yes | No | — | ge=0 | — | — |
| `artifact_revision` | `int` | `artifact_revision` | Yes | No | — | ge=0 | — | — |
| `verdict` | `Literal['accept']` | `verdict` | Yes | No | — | — | — | Only an acceptance can be recorded; closed work is not reopened. |
| `reason` | `str` | `reason` | Yes | No | — | max_length=2000; min_length=1 | — | — |
| `evidence` | `str` | `evidence` | Yes | No | — | max_length=8000; min_length=1 | — | What shows the work was reviewed and accepted. |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `has_content` | `(value)` | `@field_validator('reason', 'evidence')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ClosedAcceptanceWrite (backend/app/schemas/task_brief.py)"]
    n1["BaseModel"]
    n2["record_closed_acceptance (backend/app/routers/task_domain.py)"]
    n3["TaskBriefService.record_closed_acceptance (backend/app/services/task_brief_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_task_brief.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/task_brief_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_task_brief](../modules/schemas_task_brief.md) | 1 | `artifact_revision`, `brief_revision`, `evidence`, `expected_version`, `reason`, `verdict` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_closed_acceptance` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `TaskBriefService.record_closed_acceptance` | type_reference | [task_brief_service](../modules/task_brief_service.md) | — |

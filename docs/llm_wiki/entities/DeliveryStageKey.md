# DeliveryStageKey

**Location:** `backend/app/schemas/delivery_time.py:43`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_time](../modules/schemas_delivery_time.md)

## Description

The identity of one reported stage: the system that did the work, not the client that reports it.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `own_source` | field | source | after | — |
| `no_credential` | field | instance, external_id | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `source` | `Label` | `source` | Yes | No | — | — | — | The system that ran the work, such as local-ci. Never the reporting client; github is reserved. |
| `instance` | `Label` | `instance` | Yes | No | — | — | — | Which installation of the source, such as a host name. |
| `external_id` | `ExternalId` | `external_id` | Yes | No | — | — | — | The source's own identifier of this job or wait. |
| `attempt` | `int` | `attempt` | No | No | `1` | ge=1; le=10000; strict=True | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `own_source` | `(value: str) -> str` | `@field_validator('source')`, `@classmethod` | — |
| `no_credential` | `(value: str) -> str` | `@field_validator('instance', 'external_id')`, `@classmethod` | — |
| `key` | `() -> tuple[str, str, str, int]` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryStageKey (backend/app/schemas/delivery_time.py)"]
    n1["BaseModel"]
    n2["DeliveryStageReport (backend/app/schemas/delivery_time.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_delivery_time.md"
    click n2 "../modules/schemas_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_time](../modules/schemas_delivery_time.md) | 3 | `attempt`, `external_id`, `instance`, `source` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `DeliveryStageReport` | [schemas_delivery_time](../modules/schemas_delivery_time.md) |

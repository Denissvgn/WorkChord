# DeliveryDeployment

**Location:** `backend/app/schemas/delivery_evidence.py:68`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)

## Description

The newest recorded deployment of exactly this delivery, from a release that holds the task.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `state` | `Literal['unknown', 'deployed']` | `state` | No | No | `'unknown'` | — | — | — |
| `acceptance_decision` | `Optional[Literal['accepted', 'blocked', 'not_run']]` | `acceptance_decision` | No | Yes | `_detail()` | — | — | — |
| `environment` | `Optional[str]` | `environment` | No | Yes | `_detail()` | — | — | — |
| `source_revision` | `Optional[str]` | `source_revision` | No | Yes | `_detail()` | — | — | — |
| `release_id` | `Optional[int]` | `release_id` | No | Yes | `_detail()` | — | — | — |
| `deployed_at` | `Optional[datetime]` | `deployed_at` | No | Yes | `_detail()` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryDeployment (backend/app/schemas/delivery_evidence.py)"]
    n1["BaseModel"]
    n2["_deployments (backend/app/services/delivery_evidence.py)"]
    n3["delivery_evidence (backend/app/services/delivery_evidence.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_delivery_evidence.md"
    click n2 "../modules/services_delivery_evidence.md"
    click n3 "../modules/services_delivery_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md) | 0 | `acceptance_decision`, `deployed_at`, `environment`, `release_id`, `source_revision`, `state` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_deployments` | call | [services_delivery_evidence](../modules/services_delivery_evidence.md) | 1 |
| `_deployments` | type_reference | [services_delivery_evidence](../modules/services_delivery_evidence.md) | — |
| `delivery_evidence` | call | [services_delivery_evidence](../modules/services_delivery_evidence.md) | 1 |

# DeliverySubmission

**Location:** `backend/app/schemas/delivery_evidence.py:20`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)

## Description

The submitted run that delivers the task's current evidence.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `actor_id` | `int` | `actor_id` | Yes | No | — | — | — | The agent actor that submitted the run. |
| `assignment_id` | `Optional[int]` | `assignment_id` | No | Yes | `_detail('The execution assignment of the run.')` | — | — | — |
| `run_id` | `int` | `run_id` | Yes | No | — | — | — | The submitted attempt. |
| `commit_sha` | `Optional[str]` | `commit_sha` | No | Yes | `_detail('The submitted commit, when the run names one.')` | — | — | — |
| `pull_request` | `Optional[str]` | `pull_request` | No | Yes | `_detail('The submitted pull request URL, if any.')` | — | — | — |
| `submitted_at` | `Optional[datetime]` | `submitted_at` | No | Yes | `_detail('When the run ended.')` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliverySubmission (backend/app/schemas/delivery_evidence.py)"]
    n1["BaseModel"]
    n2["delivery_evidence (backend/app/services/delivery_evidence.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_delivery_evidence.md"
    click n2 "../modules/services_delivery_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md) | 0 | `actor_id`, `assignment_id`, `commit_sha`, `pull_request`, `run_id`, `submitted_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `delivery_evidence` | call | [services_delivery_evidence](../modules/services_delivery_evidence.md) | 1 |

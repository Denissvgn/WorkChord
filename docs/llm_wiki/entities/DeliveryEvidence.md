# DeliveryEvidence

**Location:** `backend/app/schemas/delivery_evidence.py:79`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)

## Description

_Auto-generated from `DeliveryEvidence` in `backend/app/schemas/delivery_evidence.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `artifact_revision` | `int` | `artifact_revision` | Yes | No | — | — | — | The task evidence revision these facts describe. |
| `submission` | `Optional[DeliverySubmission]` | `submission` | No | Yes | `None` | — | — | Null when no submitted run delivers the current evidence, such as work a person resolved. |
| `review` | `DeliveryReview` | `review` | Yes | No | — | — | — | — |
| `checks` | `DeliveryChecks` | `checks` | No | No | factory: `DeliveryChecks` | — | — | — |
| `merge` | `DeliveryMerge` | `merge` | No | No | factory: `DeliveryMerge` | — | — | — |
| `deployment` | `DeliveryDeployment` | `deployment` | No | No | factory: `DeliveryDeployment` | — | — | — |
| `next_owner` | `Literal['worker', 'pm', 'reviewer', 'none']` | `next_owner` | Yes | No | — | — | — | — |
| `last_activity_at` | `Optional[datetime]` | `last_activity_at` | No | Yes | `_detail('The newest recorded time among the submission, review assignment, approval, merge, deployment and acceptance shown here.')` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryEvidence (backend/app/schemas/delivery_evidence.py)"]
    n1["BaseModel"]
    n2["backend/app/schemas/task.py"]
    n3["delivery_evidence (backend/app/services/delivery_evidence.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_delivery_evidence.md"
    click n2 "../modules/schemas_task.md"
    click n3 "../modules/services_delivery_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md) | 0 | `artifact_revision`, `checks`, `deployment`, `last_activity_at`, `merge`, `next_owner`, `review`, `submission` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `task` | import | [schemas_task](../modules/schemas_task.md) | — |
| `delivery_evidence` | call | [services_delivery_evidence](../modules/services_delivery_evidence.md) | 1 |
| `delivery_evidence` | type_reference | [services_delivery_evidence](../modules/services_delivery_evidence.md) | — |

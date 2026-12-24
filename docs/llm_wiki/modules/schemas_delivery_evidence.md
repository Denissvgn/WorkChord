# delivery_evidence Module

**Path:** `backend/app/schemas/delivery_evidence.py`

## Description

Verified review and delivery facts of submitted work, as task reads show them.

Every state starts from ``unknown`` or from a recorded WorkChord fact. A state
never follows from another one: a passed review says nothing about the merge, a
merge nothing about a deployment, and a closed status nothing about acceptance.
A detail WorkChord has no record of is left out of the response.

## Imports

| Source | Symbols |
|--------|---------|
| `datetime` | `datetime` |
| `pydantic` | `BaseModel`, `Field` |
| `typing` | `Any`, `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/schemas/delivery_evidence.py"]
    n1["backend/app/schemas/task.py"]
    n2["backend/app/services/delivery_evidence.py"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/schemas_delivery_evidence.md"
    click n1 "../modules/schemas_task.md"
    click n2 "../modules/services_delivery_evidence.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [schemas_task](../modules/schemas_task.md) |
| Inbound | [services_delivery_evidence](../modules/services_delivery_evidence.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DeliverySubmission](../entities/DeliverySubmission.md) | 20 | `BaseModel` | The submitted run that delivers the task's current evidence. |
| [DeliveryReview](../entities/DeliveryReview.md) | 31 | `BaseModel` | — |
| [DeliveryChecks](../entities/DeliveryChecks.md) | 45 | `BaseModel` | Check runs GitHub reported for exactly the submitted commit. |
| [DeliveryMerge](../entities/DeliveryMerge.md) | 53 | `BaseModel` | — |
| [DeliveryDeployment](../entities/DeliveryDeployment.md) | 68 | `BaseModel` | The newest recorded deployment of exactly this delivery, from a release that holds the task. |
| [DeliveryEvidence](../entities/DeliveryEvidence.md) | 79 | `BaseModel` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_detail` | `(description: Optional[str] = None) -> Any` | — | An optional detail that the response omits while nothing is recorded. |

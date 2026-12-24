# DeliveryReview

**Location:** `backend/app/schemas/delivery_evidence.py:31`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)

## Description

_Auto-generated from `DeliveryReview` in `backend/app/schemas/delivery_evidence.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `state` | `Literal['unassigned', 'assigned', 'stale', 'approved', 'accepted', 'unknown']` | `state` | Yes | No | — | — | — | unassigned: submitted work with no live verification assignment (a person may still review it). assigned: a live assignment covers the task as it is now. stale: the live assignment no longer covers the task, or its actor may not verify; the review must be assigned again before a verdict counts. approved: a current approval waits for the delivery merge. accepted: closed with recorded acceptance. unknown: closed without recorded acceptance. |
| `assignment_id` | `Optional[int]` | `assignment_id` | No | Yes | `_detail()` | — | — | — |
| `actor_id` | `Optional[int]` | `actor_id` | No | Yes | `_detail('The verifier actor of the assignment or approval.')` | — | — | — |
| `reviewer_name` | `Optional[str]` | `reviewer_name` | No | Yes | `_detail("The verifier agent's name; absent for a person's approval.")` | — | — | — |
| `approval_id` | `Optional[int]` | `approval_id` | No | Yes | `_detail()` | — | — | — |
| `approver_kind` | `Optional[Literal['agent', 'person', 'operator']]` | `approver_kind` | No | Yes | `_detail()` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryReview (backend/app/schemas/delivery_evidence.py)"]
    n1["BaseModel"]
    n2["_review (backend/app/services/delivery_evidence.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_delivery_evidence.md"
    click n2 "../modules/services_delivery_evidence.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md) | 0 | `actor_id`, `approval_id`, `approver_kind`, `assignment_id`, `reviewer_name`, `state` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_review` | call | [services_delivery_evidence](../modules/services_delivery_evidence.md) | 4 |
| `_review` | type_reference | [services_delivery_evidence](../modules/services_delivery_evidence.md) | — |

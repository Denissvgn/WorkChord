# DeliveryMerge

**Location:** `backend/app/schemas/delivery_evidence.py:53`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)

## Description

_Auto-generated from `DeliveryMerge` in `backend/app/schemas/delivery_evidence.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `state` | `Literal['unknown', 'draft', 'open', 'closed_unmerged', 'head_changed', 'wrong_target', 'merged']` | `state` | No | No | `'unknown'` | — | — | What GitHub showed for the submitted pull request and commit. head_changed: the pull request now has another head, so nothing is known about the submitted commit's merge. wrong_target: merged outside the project's target branch. merged: verified on the intended target. |
| `target_branch` | `Optional[str]` | `target_branch` | No | Yes | `_detail('The observed base branch of the pull request.')` | — | — | — |
| `head_sha` | `Optional[str]` | `head_sha` | No | Yes | `_detail('The observed head of the pull request.')` | — | — | — |
| `merge_commit_sha` | `Optional[str]` | `merge_commit_sha` | No | Yes | `_detail('The merge GitHub reported for the head in head_sha; with head_changed it does not deliver the submitted commit.')` | — | — | — |
| `merged_at` | `Optional[datetime]` | `merged_at` | No | Yes | `_detail()` | — | — | — |
| `observed_at` | `Optional[datetime]` | `observed_at` | No | Yes | `_detail('When GitHub last reported on the pull request; an unmerged state may have changed since.')` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryMerge (backend/app/schemas/delivery_evidence.py)"]
    n1["BaseModel"]
    n2["_merge (backend/app/services/delivery_evidence.py)"]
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
| [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md) | 0 | `head_sha`, `merge_commit_sha`, `merged_at`, `observed_at`, `state`, `target_branch` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_merge` | call | [services_delivery_evidence](../modules/services_delivery_evidence.md) | 3 |
| `_merge` | type_reference | [services_delivery_evidence](../modules/services_delivery_evidence.md) | — |
| `delivery_evidence` | call | [services_delivery_evidence](../modules/services_delivery_evidence.md) | 1 |

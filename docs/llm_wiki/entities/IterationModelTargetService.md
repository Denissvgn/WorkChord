# IterationModelTargetService

**Location:** `backend/app/services/quota_planning.py:655`
**Kind:** Class
**Bases:** —
**Module:** [quota_planning](../modules/quota_planning.md)

## Description

Read and set an iteration's target per supplier model (its share of the account's projected quota).

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `_iteration` | *(async)* `(iteration_id: int, action: str) -> Iteration` | — | — |
| `_plan` | *(async)* `(iteration: Iteration) -> QuotaPlan` | — | — |
| `list` | *(async)* `(iteration_id: int, *, catalog_key: Optional[str] = None) -> dict[str, Any]` | — | — |
| `_listing` | *(async)* `(iteration: Iteration, catalog_key: Optional[str]) -> dict[str, Any]` | — | — |
| `_item` | `(iteration_id, account_id, account_key, entry_id, entry_key, row, usage) -> dict[str, Any]` | `@staticmethod` | — |
| `_account_for` | *(async)* `(iteration: Iteration, entry: AgentModelCatalogEntry, account_id: Optional[int]) -> SupplierAccount` | — | The account the target applies to: one that serves the model, named or the only one. |
| `set` | *(async)* `(iteration_id: int, catalog_key: str, data) -> dict[str, Any]` | `@atomic_command` | Set or clear the iteration's target for one model; the change applies on the next schedule run. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationModelTargetService (backend/app/services/quota_planning.py)"]
    n1["get_iteration_model_target (backend/app/routers/iterations.py)"]
    n2["list_iteration_model_targets (backend/app/routers/iterations.py)"]
    n3["set_iteration_model_target (backend/app/routers/iterations.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/quota_planning.md"
    click n1 "../modules/iterations.md"
    click n2 "../modules/iterations.md"
    click n3 "../modules/iterations.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_planning](../modules/quota_planning.md) | 8 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_iteration_model_target` | call | [iterations](../modules/iterations.md) | 1 |
| `list_iteration_model_targets` | call | [iterations](../modules/iterations.md) | 1 |
| `set_iteration_model_target` | call | [iterations](../modules/iterations.md) | 1 |

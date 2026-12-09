# RouteEnumerationError

**Location:** `backend/tests/support/routes.py:51`
**Kind:** Class
**Bases:** `AssertionError`
**Module:** [routes](../modules/routes.md)

## Description

The route walk found fewer entries than the minimum it was asked for.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RouteEnumerationError (backend/tests/support/routes.py)"]
    n1["AssertionError"]
    n2["api_mutation_operations (backend/tests/support/routes.py)"]
    n3["api_operations (backend/tests/support/routes.py)"]
    n4["api_routes (backend/tests/support/routes.py)"]
    n5["backend/tests/test_support_routes.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/routes.md"
    click n2 "../modules/routes.md"
    click n3 "../modules/routes.md"
    click n4 "../modules/routes.md"
    click n5 "../modules/test_support_routes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [routes](../modules/routes.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AssertionError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `api_mutation_operations` | call | [routes](../modules/routes.md) | 1 |
| `api_operations` | call | [routes](../modules/routes.md) | 1 |
| `api_routes` | call | [routes](../modules/routes.md) | 1 |
| `test_support_routes` | import | [test_support_routes](../modules/test_support_routes.md) | — |

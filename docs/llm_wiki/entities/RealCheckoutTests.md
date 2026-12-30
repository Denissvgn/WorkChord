# RealCheckoutTests

**Location:** `scripts/ci/tests/test_select_backend_tests.py:453`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_select_backend_tests](../modules/test_select_backend_tests.md)

## Description

The rules against the files that are tracked here.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `setUpClass` | `() -> None` | `@classmethod` | — |
| `selected` | `(path: str) -> set[str]` | — | — |
| `test_shared_inputs_select_full` | `() -> None` | — | — |
| `test_every_tracked_file_is_in_a_known_area` | `() -> None` | — | — |
| `test_known_areas_stay_selected` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RealCheckoutTests (scripts/ci/tests/test_select_backend_tests.py)"]
    n1["unittest.TestCase"]
    n0 --> n1
    click n0 "../modules/test_select_backend_tests.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_select_backend_tests](../modules/test_select_backend_tests.md) | 5 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |

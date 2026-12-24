# Request

**Location:** `backend/tests/test_team_revision_headers.py:232`
**Kind:** Class
**Bases:** —
**Module:** [test_team_revision_headers](../modules/test_team_revision_headers.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `Request` in `backend/tests/test_team_revision_headers.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `method` | `str` | *required* | — |
| `url` | `str` | *required* | — |
| `body` | `dict \| None` | *required* | — |
| `scope` | `tuple[int, ...]` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Request (backend/tests/test_team_revision_headers.py)"]
    n1["build (backend/tests/test_team_revision_headers.py)"]
    n2["cleanup_of (backend/tests/test_team_revision_headers.py)"]
    n3["reviewed_mapping (backend/tests/test_team_revision_headers.py)"]
    n4["test_a_cleanup_refuses_a_wrong_revision_or_an_iteration_outside_the_profile (backend/tests/test_team_revision_headers.py)"]
    n5["test_a_dry_run_compares_a_header_the_same_way (backend/tests/test_team_revision_headers.py)"]
    n6["test_a_linked_capacity_row_compares_the_revision_the_header_names (backend/tests/test_team_revision_headers.py)"]
    n7["World.call (backend/tests/test_team_revision_headers.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/test_team_revision_headers.md"
    click n1 "../modules/test_team_revision_headers.md"
    click n2 "../modules/test_team_revision_headers.md"
    click n3 "../modules/test_team_revision_headers.md"
    click n4 "../modules/test_team_revision_headers.md"
    click n5 "../modules/test_team_revision_headers.md"
    click n6 "../modules/test_team_revision_headers.md"
    click n7 "../modules/test_team_revision_headers.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_team_revision_headers](../modules/test_team_revision_headers.md) | 0 | `body`, `method`, `scope`, `url` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `build` | type_reference | [test_team_revision_headers](../modules/test_team_revision_headers.md) | — |
| `cleanup_of` | call | [test_team_revision_headers](../modules/test_team_revision_headers.md) | 1 |
| `cleanup_of` | type_reference | [test_team_revision_headers](../modules/test_team_revision_headers.md) | — |
| `reviewed_mapping` | call | [test_team_revision_headers](../modules/test_team_revision_headers.md) | 1 |
| `reviewed_mapping` | type_reference | [test_team_revision_headers](../modules/test_team_revision_headers.md) | — |
| `test_a_cleanup_refuses_a_wrong_revision_or_an_iteration_outside_the_profile` | call | [test_team_revision_headers](../modules/test_team_revision_headers.md) | 1 |
| `test_a_dry_run_compares_a_header_the_same_way` | call | [test_team_revision_headers](../modules/test_team_revision_headers.md) | 1 |
| `test_a_linked_capacity_row_compares_the_revision_the_header_names` | call | [test_team_revision_headers](../modules/test_team_revision_headers.md) | 1 |
| `World.call` | type_reference | [test_team_revision_headers](../modules/test_team_revision_headers.md) | — |

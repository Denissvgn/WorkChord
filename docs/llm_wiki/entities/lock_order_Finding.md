# Finding

**Location:** `backend/tests/support/lock_order.py:155`
**Kind:** Class
**Bases:** —
**Module:** [lock_order](../modules/lock_order.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Finding` in `backend/tests/support/lock_order.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `rule` | `str` | *required* | — |
| `row` | `str` | *required* | — |
| `route` | `str` | *required* | — |
| `statement` | `str` | *required* | — |
| `place` | `str` | *required* | — |
| `earlier` | `str` | *required* | — |
| `database` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__str__` | `() -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Finding (backend/tests/support/lock_order.py)"]
    n1["_note (backend/tests/support/lock_order.py)"]
    n2["expected_findings (backend/tests/support/lock_order.py)"]
    n3["take_findings (backend/tests/support/lock_order.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/lock_order.md"
    click n1 "../modules/lock_order.md"
    click n2 "../modules/lock_order.md"
    click n3 "../modules/lock_order.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [lock_order](../modules/lock_order.md) | 1 | `database`, `earlier`, `place`, `route`, `row`, `rule`, `statement` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_note` | call | [lock_order](../modules/lock_order.md) | 2 |
| `expected_findings` | type_reference | [lock_order](../modules/lock_order.md) | — |
| `take_findings` | type_reference | [lock_order](../modules/lock_order.md) | — |

# Conversion

**Location:** `backend/app/services/supplier_run_service.py:80`
**Kind:** Class
**Bases:** —
**Module:** [supplier_run_service](../modules/supplier_run_service.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `Conversion` in `backend/app/services/supplier_run_service.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `amount` | `Optional[Decimal]` | *required* | — |
| `basis` | `Optional[str]` | `None` | — |
| `estimate` | `bool` | `False` | — |
| `price_snapshot` | `Optional[dict[str, Any]]` | `None` | — |
| `reasons` | `list[str]` | `field(default_factory=list)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Conversion (backend/app/services/supplier_run_service.py)"]
    n1["SupplierRunService._book_report (backend/app/services/supplier_run_service.py)"]
    n2["SupplierRunService._bounded (backend/app/services/supplier_run_service.py)"]
    n3["SupplierRunService.convert (backend/app/services/supplier_run_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/supplier_run_service.md"
    click n1 "../modules/supplier_run_service.md"
    click n2 "../modules/supplier_run_service.md"
    click n3 "../modules/supplier_run_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplier_run_service](../modules/supplier_run_service.md) | 0 | `amount`, `basis`, `estimate`, `price_snapshot`, `reasons` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `SupplierRunService._book_report` | call | [supplier_run_service](../modules/supplier_run_service.md) | 2 |
| `SupplierRunService._bounded` | call | [supplier_run_service](../modules/supplier_run_service.md) | 1 |
| `SupplierRunService._bounded` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `SupplierRunService.convert` | call | [supplier_run_service](../modules/supplier_run_service.md) | 4 |
| `SupplierRunService.convert` | type_reference | [supplier_run_service](../modules/supplier_run_service.md) | — |

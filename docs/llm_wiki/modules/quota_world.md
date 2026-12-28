# quota_world Module

**Path:** `backend/tests/support/quota_world.py`

## Description

A subscription of two agents on the real quota service, with the quota check of one of them.

The provider is a stand-in and the clock is simulated. Only the way between the
check and the service is replaced: it can lose a request or its answer.
``run`` calls the check itself. ``command`` runs the command line, here or in a
process of its own, against the real application.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_limits` |
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_limits` | `SubscriptionGate` |
| `app.models.agent` | `AgentActor` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierQuotaLedgerEntry`, `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.schemas.supplier_quota` | `SupplierAccountCreate`, `SupplierAccountUpdate`, `SupplierActorLink`, `SupplierCapacityRead`, `SupplierLedgerPage`, `SupplierQuotaMeasurement`, `SupplierResolution`, `SupplierWindowUpdate` |
| `app.services.supplier_capacity_service` | `SupplierCapacityService` |
| `app.services.supplier_quota_service` | `SupplierQuotaService` |
| `app.utils.time` | `as_utc` |
| `asyncio` | `asyncio` |
| `collections` | `Counter` |
| `datetime` | `datetime`, `timedelta` |
| `decimal` | `Decimal` |
| `httpx` | `httpx` |
| `json` | `json` |
| `multiprocessing` | `multiprocessing` |
| `pathlib` | `Path` |
| `sqlalchemy` | `select` |
| `tests.support` | `quota_check_child` |
| `tests.test_iteration_limits` | `snapshot` |
| `tests.test_supplier_quota` | `PM_KEY`, `_client` |
| `types` | `SimpleNamespace` |
| `urllib.parse` | `parse_qsl` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/support/quota_world.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/quota_world.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (11) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [NoAnswer](../entities/NoAnswer.md) | 67 | `Exception` | — |
| [World](../entities/quota_world_World.md) | 71 | — | — |
| [Child](../entities/Child.md) | 354 | — | The command in a process of its own. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `clock_time` | `(hour: int, minute: int = 0) -> datetime` | — | A time on the first day. |
| `_time` | `(value: str) -> datetime` | — | — |
| `_same_time` | `(entry, report) -> bool` | — | — |
| `_same_figures` | `(entry, report) -> bool` | — | — |

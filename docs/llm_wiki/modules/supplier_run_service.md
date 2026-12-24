# supplier_run_service Module

**Path:** `backend/app/services/supplier_run_service.py`

## Description

Turn each agent run into exactly one change of its supplier account's quota.

Every run of an agent linked to a supplier account gets one charge row, keyed
by the run's identity (the same identity its usage reports carry), so a run is
counted once however often it is reported, resent or reconciled.

Subscription accounts are measured by the agent itself. A run carries an
estimate (the model's weight × the task's remaining effort, at most 8 hours,
else the account's ``default_run_percent``) on every window that applies
to its model from its start until a measurement taken after it ends replaces
the estimate. The run is linked to the measurements before and after it, and a
run with independently reviewed activity can inform the rate. A run with no measurement within 30 minutes of its end is flagged
``unmeasured`` and keeps its estimate until the next measurement.

API accounts are billed by cost. A run carries its expected charge (the
model's weight × remaining effort, else the account's ``default_run_charge``)
as an estimate until its usage report is converted to the account's currency (reported cost, else the single active
model card's list prices, else the report's own pricing basis) and booked.
A correction books only the difference to what was booked before; a report
that cannot be converted, or none within 30 minutes of the run's end, books the
expected charge as provisional and flags the run.

Late work is lazy: open runs are swept on run starts, usage reports,
measurements and run reads, a bounded batch at a time. Everything here runs
under the account lock and inside the caller's transaction.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.commands` | `atomic_command` |
| `app.models.agent` | `AgentActor`, `AgentHarnessSession`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentRun` |
| `app.models.model_card` | `ModelCard`, `ModelCardCatalogLink` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierQuotaLedgerEntry`, `SupplierQuotaWindow`, `SupplierQuotaWindowState`, `SupplierRunCharge`, `SupplierWeightSample` |
| `app.schemas.supplier_quota` | `SupplierRunAttribution` |
| `app.services.execution_usage_service` | `run_identity`, `estimate_cost`, `run_identity`, `run_identity` |
| `app.services.quota_coverage` | `require_coverage` |
| `app.services.supplier_capacity_service` | `SupplierCapacityService`, `SupplierCapacityService`, `SupplierCapacityService` |
| `app.services.supplier_limit_service` | `SupplierLimitService`, `SupplierLimitService` |
| `app.services.supplier_quota_service` | `API_WINDOW`, `FULL`, `PERCENT`, `SUBSCRIPTION_WINDOW`, `ZERO`, `SupplierQuotaError`, `SupplierQuotaService`, `_amount`, `_json`, `lock_supplier_account`, `require_admin` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `dataclasses` | `dataclass`, `field` |
| `datetime` | `date`, `datetime`, `timedelta` |
| `decimal` | `Decimal`, `localcontext` |
| `sqlalchemy` | `func`, `or_`, `select` |
| `sqlalchemy.exc` | `DBAPIError` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/supplier_run_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/supplier_run_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (9) |
| Outbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 19 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Conversion](../entities/Conversion.md) | 82 | — | — |
| [SupplierRunService](../entities/SupplierRunService.md) | 167 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `linked_model_card` | *(async)* `(db, catalog_entry_id: Optional[int]) -> tuple[Optional[Any], Optional[str]]` | — | The single active model card linked to a catalog entry, or why there is none. |
| `card_estimate` | `(card, quantities: dict[str, Optional[Decimal]], currency: str, started_on: Optional[date] = None) -> tuple[Optional[Decimal], Optional[dict], Optional[str]]` | — | Σ canonical token quantities × the card's list price per million, in the card's currency. |
| `_observed_at` | `(entry: SupplierQuotaLedgerEntry) -> datetime` | — | — |

# supplier_capacity_service Module

**Path:** `backend/app/services/supplier_capacity_service.py`

## Description

Model capacity: how much planned work a catalog model, and each agent bound to it, can still take.

A model's consumption weight on an account is the quota units one hour of
planned work uses (subscription: percent of the weekly window per hour; API:
money per hour). It is learned from recorded usage: the median of the model's
last 10 samples once at least 3 exist (``weight_source: measured``). A weight a
person enters wins until it is cleared (``weight_source: person``); the
measured median stays visible beside it as the suggested weight. Until a weight
exists the model is ``learning``.

Subscription samples are the weight samples written when a run is measured on
its own. API samples are settled runs: booked cost ÷ run hours.

Available capacity follows the approved formula: the account's remaining units
now (the smallest remainder of the windows that apply to the model), capped by
the agent's allocation where one exists, divided by the weight. A missing
account or measurement reads as ``unknown`` and a missing weight as
``learning``, never as zero. Reads write nothing.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.commands` | `atomic_command` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentRun` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierModelSetting`, `SupplierQuotaWindow`, `SupplierQuotaWindowState`, `SupplierRunCharge`, `SupplierWeightSample` |
| `app.models.task` | `Task` |
| `app.schemas.supplier_quota` | `SupplierModelSettingUpdate` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.supplier_quota_service` | `API_WINDOW`, `FULL`, `PERCENT`, `WORKER`, `ZERO`, `SupplierQuotaError`, `SupplierQuotaService`, `_amount`, `lock_supplier_account`, `require_admin` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `datetime` | `datetime` |
| `decimal` | `Decimal` |
| `sqlalchemy` | `func`, `select` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/supplier_capacity_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/supplier_capacity_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (7) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SupplierCapacityService](../entities/SupplierCapacityService.md) | 88 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `median` | `(values: list[Decimal]) -> Decimal` | — | — |
| `_applies` | `(window: SupplierQuotaWindow, catalog_key: Optional[str]) -> bool` | — | — |

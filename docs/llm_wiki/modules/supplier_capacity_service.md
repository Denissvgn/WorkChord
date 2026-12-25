# supplier_capacity_service Module

**Path:** `backend/app/services/supplier_capacity_service.py`

## Description

Model capacity: how much planned work a catalog model, and each agent bound to it, can still take.

A model's consumption weight on an account is the quota units one hour of
planned work uses (subscription: percent of the weekly window per hour; API:
money per hour). Subscription rates need enough independently reviewed active
time and meter precision. API rates use the median of settled costs per hour.
The last ten samples inform a suggestion. An explicit person weight wins until
cleared and is shown alongside the suggestion.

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
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierModelSetting`, `SupplierQuotaWindow`, `SupplierQuotaWindowState`, `SupplierRunCharge` |
| `app.models.task` | `Task` |
| `app.schemas.supplier_quota` | `SupplierModelSettingUpdate` |
| `app.services` | `supplier_limit_service` |
| `app.services.quota_coverage` | `runs_free_locally` |
| `app.services.retained_work` | `recovery_hours` |
| `app.services.subscription_learning` | `Estimate`, `SAMPLE_WINDOW`, `SAMPLES_REQUIRED`, `estimate`, `recent_intervals` |
| `app.services.supplier_limit_service` | `SupplierLimitService`, `SupplierLimitService` |
| `app.services.supplier_quota_service` | `API_WINDOW`, `FULL`, `PERCENT`, `WORKER`, `ZERO`, `SupplierQuotaError`, `SupplierQuotaService`, `_amount`, `lock_supplier_account`, `observe_window`, `quota_observation`, `require_admin`, `worst_observation` |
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
| Inbound | `backend` (13) |
| Outbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 25 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SupplierCapacityService](../entities/SupplierCapacityService.md) | 108 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `median` | `(values: list[Decimal]) -> Decimal` | — | — |
| `_applies` | `(window: SupplierQuotaWindow, catalog_key: Optional[str]) -> bool` | — | — |
| `planning_weights` | *(async)* `(db, account_ids, catalog_entry_id: int \| None = None) -> dict[tuple[int, int], Decimal \| None]` | — | Resolve all settings in one batch, including previously learned rates now lacking evidence. |

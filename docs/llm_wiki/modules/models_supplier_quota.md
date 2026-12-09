# supplier_quota Module

**Path:** `backend/app/models/supplier_quota.py`

## Description

Supplier accounts: one shared quota per way agents are paid, and the ledger of what changed it.

A supplier account is a secret-free record of how agents are paid: a
subscription whose weekly windows the connected agent measures (percent used
and the reset time its harness shows), or an API account billed by cost in one
monthly window whose limit a person sets. It is never a credential and stores
none. Every agent actor linked to an account draws on the same windows.

Each window keeps one state row per instance (from ``starts_at`` to
``resets_at``). The ledger is append-only: every change to a window state, and
every configuration change of an account, adds one entry naming the principal.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `datetime` |
| `decimal` | `Decimal`, `ROUND_HALF_EVEN` |
| `sqlalchemy` | `Boolean`, `CheckConstraint`, `ForeignKey`, `Index`, `Integer`, `JSON`, `Numeric`, `String`, `Text`, `UniqueConstraint`, `event`, `false`, `text` |
| `sqlalchemy.engine.interfaces` | `Dialect` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column` |
| `sqlalchemy.types` | `TypeDecorator` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/models/supplier_quota.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/models_supplier_quota.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (13) |
| Outbound | `backend` (2) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Amount](../entities/models_supplier_quota_Amount.md) | 55 | `TypeDecorator[Decimal]` | An exact decimal amount (percent of a window or money), six decimal places. |
| [SupplierAccount](../entities/models_supplier_quota_SupplierAccount.md) | 84 | `Base` | — |
| [SupplierQuotaWindow](../entities/SupplierQuotaWindow.md) | 129 | `Base` | A window of an account: ``weekly`` (and weekly sub-limits) for subscriptions, ``month`` for API. |
| [SupplierQuotaWindowState](../entities/SupplierQuotaWindowState.md) | 151 | `Base` | One instance of a window, from ``starts_at`` until ``resets_at``. |
| [SupplierQuotaLedgerEntry](../entities/SupplierQuotaLedgerEntry.md) | 178 | `Base` | An append-only record of one change; ``source_ref`` makes each change idempotent per account and kind. |
| [SupplierRunCharge](../entities/SupplierRunCharge.md) | 223 | `Base` | What one agent run charged to its supplier account, keyed by the run's identity. |
| [SupplierWeightSample](../entities/SupplierWeightSample.md) | 275 | `Base` | Percent of a weekly window one run consumed per hour, from the measurements around it. |
| [SupplierModelSetting](../entities/SupplierModelSetting.md) | 303 | `Base` | How fast one catalog model (and effort) consumes an account's quota, per hour of planned work. |
| [SupplierCostAllocation](../entities/SupplierCostAllocation.md) | 345 | `Base` | An API agent's share of its account's month total, set by a person; the shares never sum above the total. |
| [SupplierDispatchHold](../entities/models_supplier_quota_SupplierDispatchHold.md) | 370 | `Base` | No new work for a subscription account's agents while a weekly window is used up, until it resets. |
| [SupplierLimitNotice](../entities/SupplierLimitNotice.md) | 393 | `Base` | One notice per window instance and limit reached, naming whom it was sent to. |
| [IterationModelTarget](../entities/models_supplier_quota_IterationModelTarget.md) | 417 | `Base` | An iteration's planning target for one catalog model on one supplier account, set by a planner. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_quoted` | `(values: tuple[str, ...]) -> str` | — | — |
| `immutable_ledger` | `(*_args)` | — | — |

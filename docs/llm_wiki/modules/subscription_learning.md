# subscription_learning Module

**Path:** `backend/app/services/subscription_learning.py`

## Description

Subscription estimates use only reviewed, isolated meter intervals.

Each rounded endpoint can differ by half a display step. Across a pair, the
difference can be off by a full step. Add these errors conservatively even
when two runs share an endpoint. This is a resolution bound, not a statistical
confidence interval. Retain flat intervals as exposure without asserting zero.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentModelCatalogEntry` |
| `app.models.supplier_quota` | `SupplierRunCharge` |
| `app.services.supplier_quota_service` | `ZERO`, `_amount` |
| `collections` | `defaultdict` |
| `dataclasses` | `dataclass` |
| `decimal` | `Decimal` |
| `sqlalchemy` | `func`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/models/supplier_quota.py"]
    n2["backend/app/services/subscription_learning.py"]
    n3["backend/app/services/supplier_capacity_service.py"]
    n4["backend/app/services/supplier_quota_service.py"]
    n5["backend/tests/test_subscription_learning.py"]
    n2 --> n0
    n2 --> n1
    n2 --> n4
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n0
    n4 --> n1
    n5 --> n2
    n5 --> n3
    click n0 "../modules/models_agent.md"
    click n1 "../modules/models_supplier_quota.md"
    click n2 "../modules/subscription_learning.md"
    click n3 "../modules/supplier_capacity_service.md"
    click n4 "../modules/supplier_quota_service.md"
    click n5 "../modules/test_subscription_learning.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [supplier_capacity_service](../modules/supplier_capacity_service.md) |
| Inbound | [test_subscription_learning](../modules/test_subscription_learning.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_supplier_quota](../modules/models_supplier_quota.md) |
| Outbound | [supplier_quota_service](../modules/supplier_quota_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Interval](../entities/Interval.md) | 26 | — | — |
| [Estimate](../entities/Estimate.md) | 33 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `estimate` | `(intervals: list[Interval]) -> Estimate` | — | Combine the latest evidence by exposure. One interval must not decide the rate. |
| `recent_intervals` | *(async)* `(db, accounts: set[int], catalog_entry_id: int \| None = None)` | — | Bounded per model and account, ordered by when the run ended, even for late reviews. |

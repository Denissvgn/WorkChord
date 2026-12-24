# supplier_limit_service Module

**Path:** `backend/app/services/supplier_limit_service.py`

## Description

Limits on what agents may draw from their supplier account, and where work is refused because of them.

API accounts are billed by cost. Their month window's limit is the total a
person sets; each agent gets an allocation out of that total, and the
allocations never sum above it. Work is handed to an API agent only while both
its allocation and the total have at least ``min_reservation`` left (the
account field, else 1% of the total):

* at assignment creation and task lease (claim) the check runs without
  reserving anything;
* at run start it runs under the account lock and reserves
  ``min(expected charge, allocation remaining, total remaining)``. Parallel
  starts of one account serialize on that lock, so the only overshoot is a run
  whose actual cost exceeds its reservation. The reservation is released when
  the run's usage report is booked, or becomes its provisional charge.

Subscription accounts are measured by the agent. When a weekly window is
measured at 100% or more, the account gets a dispatch hold until the window's
measured reset: no new assignment, lease or run for its agents whose model the
window applies to. The hold ends by itself at the reset.

Reaching a limit is noticed once per window instance and limit: a notice names
the amounts and the PM actors and admins it is for, shows on the account, and
is sent as an ``agent.supplier_limit_reached`` event.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.commands` | `atomic_command` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.autonomy` | `AgentAutonomyTopologyMember` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierCostAllocation`, `SupplierDispatchHold`, `SupplierLimitNotice`, `SupplierQuotaWindow`, `SupplierQuotaWindowState`, `SupplierRunCharge` |
| `app.services.agent_routing_service` | `AgentRoutingConflictError` |
| `app.services.outbound_webhook_service` | `emit_outbound_webhook_event` |
| `app.services.quota_coverage` | `resolve_coverage`, `require_coverage`, `coverage_required`, `resolve_coverage` |
| `app.services.supplier_quota_service` | `API_WINDOW`, `FULL`, `HUNDRED`, `PERCENT`, `ZERO`, `SupplierQuotaError`, `SupplierQuotaService`, `_amount`, `_json`, `lock_actors`, `lock_supplier_account`, `month_bounds`, `require_admin` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `dataclasses` | `dataclass` |
| `datetime` | `datetime` |
| `decimal` | `Decimal` |
| `sqlalchemy` | `func`, `select` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/supplier_limit_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/supplier_limit_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (14) |
| Outbound | `backend` (10) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 22 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [CostPosition](../entities/CostPosition.md) | 91 | — | Where an API account (and one of its agents) stands in the current month, read fresh from the database. |
| [SupplierLimitService](../entities/SupplierLimitService.md) | 148 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `require_person_admin` | `(authority) -> None` | — | Limits and allocations are set by a person with admin authority, never by an agent key. |
| `default_min_reservation` | `(account: SupplierAccount, total: Decimal) -> Decimal` | — | — |
| `_refusal` | `(code: str, message: str, **context: Any)` | — | — |
| `_public_notice` | `(notice: SupplierLimitNotice, amounts: bool) -> dict[str, Any]` | — | PM agents see amounts but not whom else a notice went to; planning readers see neither. |
| `_allocation_view` | `(allocation: SupplierCostAllocation, name: str, agent: Optional[CostPosition], total: Decimal, amounts: bool) -> dict[str, Any]` | — | — |
| `allocation_remaining` | *(async)* `(db, account_id: int, actor_id: int, *, now: Optional[datetime] = None) -> Optional[Decimal]` | — | What an API agent may still spend this month: allocation − spent − reserved; None without an allocation. |

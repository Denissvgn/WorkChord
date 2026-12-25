# SupplierLimitService

**Location:** `backend/app/services/supplier_limit_service.py:148`
**Kind:** Class
**Bases:** —
**Module:** [supplier_limit_service](../modules/supplier_limit_service.md)

## Description

_Auto-generated from `SupplierLimitService` in `backend/app/services/supplier_limit_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db, quota: Optional[SupplierQuotaService] = None)` | — | — |
| `_authority` | `()` | `@property` | — |
| `_month_window` | *(async)* `(account_id: int) -> Optional[tuple[int, Decimal]]` | — | — |
| `position` | *(async)* `(account: SupplierAccount, actor_id: Optional[int] = None, *, now: Optional[datetime] = None) -> Optional[CostPosition]` | — | The account's month (and the agent's share of it), as it stands at ``now``. |
| `_actor_account` | *(async)* `(actor: AgentActor) -> Optional[SupplierAccount]` | — | — |
| `_catalog_key` | *(async)* `(actor_id: int) -> Optional[str]` | — | — |
| `active_holds` | *(async)* `(account: SupplierAccount, *, catalog_key: Optional[str] = None, any_model: bool = True, now: Optional[datetime] = None) -> list[dict[str, Any]]` | — | Weekly-exhausted holds in force; with ``any_model`` off, only those whose window applies to the model. |
| `hold_ends` | *(async)* `(window_ids) -> dict[int, datetime]` | — | The latest end of each window's dispatch holds that nothing lifted; one that lies ahead is in force. |
| `_cost_refusal` | `(position: CostPosition, requested: Decimal)` | — | — |
| `_hold_refusal` | `(account: SupplierAccount, actor_id: int, holds: list[dict[str, Any]])` | — | — |
| `refusal_for` | *(async)* `(actor: AgentActor, *, now: Optional[datetime] = None, binding_id = None, decision = None)` | — | Why no work may be handed to this agent now, as a refusal, or None. Reserves nothing. |
| `require_dispatchable` | *(async)* `(actor: AgentActor, *, now: Optional[datetime] = None, binding_id = None) -> None` | — | — |
| `binding_blockers` | *(async)* `(coverage, *, now = None)` | — | Check each reviewed binding against its own source and model-specific holds. |
| `blockers` | *(async)* `(actor_ids, *, now: Optional[datetime] = None) -> dict[int, Optional[str]]` | — | The refusal code (or None) for each agent, read in a fixed number of queries however many agents. |
| `_api_blockers` | *(async)* `(api: list[int], links: dict[int, int], accounts: dict[int, SupplierAccount], now: datetime, result: dict[int, Optional[str]]) -> None` | — | — |
| `agent_positions` | *(async)* `(agents: dict[int, SupplierAccount], *, now: Optional[datetime] = None) -> dict[int, CostPosition]` | — | Each API agent's month position on its account, in a fixed number of queries however many agents. |
| `blocker` | *(async)* `(actor: AgentActor, *, now: Optional[datetime] = None, cache: Optional[dict] = None, binding_id = None) -> Optional[str]` | — | One agent's refusal code; ``cache`` keeps the answers of one queue read, filled in a batch. |
| `reserve` | *(async)* `(account: SupplierAccount, actor_id: int, expected: Decimal, *, now: datetime, catalog_key = None) -> tuple[Decimal, dict[str, Any]]` | — | Check and size a run's reservation. Call with the actor and then the account locked. |
| `_pm_recipients` | *(async)* `(actor_ids: list[int]) -> list[int]` | — | PM actors of the autonomy topologies containing these agents; every active PM when there are none. |
| `_notice` | *(async)* `(account: SupplierAccount, state_id: int, kind: str, ref: str, *, actor_id: Optional[int], actors: list[int], details: dict[str, Any]) -> Optional[SupplierLimitNotice]` | — | Record and send a notice once per window instance and limit. Call under the account lock. |
| `after_change` | *(async)* `(account: SupplierAccount, *, now: Optional[datetime] = None) -> None` | — | Bring holds and notices up to date after the account's quota changed. Call under the account lock. |
| `_sync_holds` | *(async)* `(account: SupplierAccount, now: datetime) -> None` | — | — |
| `_cost_notices` | *(async)* `(account: SupplierAccount, now: datetime) -> None` | — | — |
| `view` | *(async)* `(account: SupplierAccount, *, access: str = FULL, now: Optional[datetime] = None) -> dict[str, Any]` | — | The account's limits for its read: cost limits (API), holds (subscription) and recent notices. |
| `_cost_view` | *(async)* `(account: SupplierAccount, amounts: bool, now: datetime) -> Optional[dict[str, Any]]` | — | — |
| `list_allocations` | *(async)* `(account_id: int, *, access: str = FULL) -> dict[str, Any]` | — | — |
| `_allocated_except` | *(async)* `(account_id: int, actor_id: Optional[int]) -> Decimal` | — | — |
| `set_allocation` | *(async)* `(account_id: int, actor_id: int, data) -> dict[str, Any]` | `@atomic_command` | Set an API agent's share of the total; raising it needs a reason; the shares never exceed the total. |
| `remove_allocation` | *(async)* `(account_id: int, actor_id: int, data) -> dict[str, Any]` | `@atomic_command` | — |
| `drop_allocations` | *(async)* `(account: SupplierAccount, actor_ids, *, reason: Optional[str], cause: str) -> None` | — | Remove the allocations of agents leaving the account, so their share of the total is free again. |
| `check_total_change` | *(async)* `(account: SupplierAccount, previous: Decimal, total: Decimal, reason: Optional[str]) -> None` | — | A new month total: only a person sets it, raising it needs a reason, and it never drops below the shares. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierLimitService (backend/app/services/supplier_limit_service.py)"]
    n1["list_supplier_allocations (backend/app/routers/supplier_accounts.py)"]
    n2["remove_supplier_allocation (backend/app/routers/supplier_accounts.py)"]
    n3["set_supplier_allocation (backend/app/routers/supplier_accounts.py)"]
    n4["AgentRoutingService._build_preview (backend/app/services/agent_routing_service.py)"]
    n5["AgentService.claim_task (backend/app/services/agent_service.py)"]
    n6["AgentService.list_ready_tasks (backend/app/services/agent_service.py)"]
    n7["AgentWorkService._start_blockers (backend/app/services/agent_work_service.py)"]
    n8["AgentWorkService.begin (backend/app/services/agent_work_service.py)"]
    n9["AgentWorkService.create_assignment (backend/app/services/agent_work_service.py)"]
    n10["AgentWorkService.get_work (backend/app/services/agent_work_service.py)"]
    n11["AgentWorkService.requeue_recovery (backend/app/services/agent_work_service.py)"]
    n12["AgentWorkService.update_assignment (backend/app/services/agent_work_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/supplier_limit_service.md"
    click n1 "../modules/supplier_accounts.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_accounts.md"
    click n4 "../modules/agent_routing_service.md"
    click n5 "../modules/agent_service.md"
    click n6 "../modules/agent_service.md"
    click n7 "../modules/agent_work_service.md"
    click n8 "../modules/agent_work_service.md"
    click n9 "../modules/agent_work_service.md"
    click n10 "../modules/agent_work_service.md"
    click n11 "../modules/agent_work_service.md"
    click n12 "../modules/agent_work_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplier_limit_service](../modules/supplier_limit_service.md) | 31 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_supplier_allocations` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `remove_supplier_allocation` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `set_supplier_allocation` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `AgentRoutingService._build_preview` | call | [agent_routing_service](../modules/agent_routing_service.md) | 1 |
| `AgentService.claim_task` | call | [agent_service](../modules/agent_service.md) | 1 |
| `AgentService.list_ready_tasks` | call | [agent_service](../modules/agent_service.md) | 1 |
| `AgentWorkService._start_blockers` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.begin` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.create_assignment` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.get_work` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.requeue_recovery` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `AgentWorkService.update_assignment` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |

> References: showing 12 of 36 logical references; 24 omitted by the 12-row generated summary limit.

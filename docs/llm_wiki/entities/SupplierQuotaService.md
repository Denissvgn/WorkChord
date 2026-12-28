# SupplierQuotaService

**Location:** `backend/app/services/supplier_quota_service.py:310`
**Kind:** Class
**Bases:** —
**Module:** [supplier_quota_service](../modules/supplier_quota_service.md)

## Description

_Auto-generated from `SupplierQuotaService` in `backend/app/services/supplier_quota_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `_authority` | `()` | `@property` | — |
| `_principal_id` | `() -> Optional[int]` | — | — |
| `_touch` | `(account: SupplierAccount) -> None` | — | — |
| `_entry` | `(account: SupplierAccount, kind: str, amount: Decimal = ZERO, *, state: Optional[SupplierQuotaWindowState] = None, used_after: Optional[Decimal] = None, source_ref: Optional[str] = None, actor_id: Optional[int] = None, run_id: Optional[int] = None, reason: Optional[str] = None, details: Optional[dict[str, Any]] = None) -> SupplierQuotaLedgerEntry` | — | — |
| `_account` | *(async)* `(account_id: int) -> SupplierAccount` | — | — |
| `_windows` | *(async)* `(account_id: int) -> list[SupplierQuotaWindow]` | — | — |
| `_window` | *(async)* `(account: SupplierAccount, key: str) -> SupplierQuotaWindow` | — | — |
| `_window_capacity` | *(async)* `(account: SupplierAccount) -> None` | — | Refuse a new window key once the account has the most windows it may keep. |
| `_latest_state` | *(async)* `(window_id: int) -> Optional[SupplierQuotaWindowState]` | — | — |
| `_new_state` | *(async)* `(window: SupplierQuotaWindow, starts_at: datetime, resets_at: datetime, *, source: str, observed_at: Optional[datetime], used: Decimal = ZERO, reserved: Decimal = ZERO) -> SupplierQuotaWindowState` | — | — |
| `_close` | *(async)* `(account: SupplierAccount, window: SupplierQuotaWindow, closed: SupplierQuotaWindowState, starts_at: datetime, resets_at: datetime, *, actor_id: Optional[int] = None, details: Optional[dict[str, Any]] = None) -> SupplierQuotaWindowState` | — | — |
| `current_state` | *(async)* `(account: SupplierAccount, window: SupplierQuotaWindow, at: datetime, *, actor_id: Optional[int] = None) -> Optional[SupplierQuotaWindowState]` | — | The window's instance containing ``at``, materializing a passed reset. Call under the account lock. |
| `_set_actor` | *(async)* `(actor_id: int, **values: Any) -> None` | — | Change only the supplier columns of an actor; callers check who may. |
| `_state_view` | `(account: SupplierAccount, window: SupplierQuotaWindow, state: Optional[SupplierQuotaWindowState], now: datetime, amounts: bool) -> Optional[dict]` | — | — |
| `account_view` | *(async)* `(account: SupplierAccount, *, access: str = FULL, now: Optional[datetime] = None, viewer: Optional[AgentActor] = None) -> dict[str, Any]` | — | — |
| `_worker_view` | *(async)* `(account: SupplierAccount, view: dict[str, Any], viewer: Optional[AgentActor], now: datetime) -> dict[str, Any]` | — | What a worker sees of its account: itself, the windows for its models, its own allocation and refusals. |
| `session_limit` | `(actor: AgentActor, now: Optional[datetime] = None) -> Optional[datetime]` | `@staticmethod` | The reported session limit while it lasts; a passed limit reads as cleared. |
| `list_accounts` | *(async)* `(*, access: str = FULL) -> list[dict[str, Any]]` | — | — |
| `get_account` | *(async)* `(account_id: int, *, access: str = FULL) -> dict[str, Any]` | — | — |
| `ledger` | *(async)* `(account_id: int, *, access: str = FULL, before_id: Optional[int] = None, limit: int = 50) -> dict[str, Any]` | — | — |
| `resolve` | *(async)* `(*, actor_id: Optional[int] = None, catalog_key: Optional[str] = None) -> dict[str, Any]` | — | Which single account an actor or a catalog model draws on, or why there is none. |
| `_unassigned_measurement_reason` | *(async)* `(actor: AgentActor, harness: Optional[str]) -> str` | — | Explain why an unassigned agent cannot update a quota window. |
| `record_measurement` | *(async)* `(actor: AgentActor, data: SupplierQuotaMeasurement) -> dict[str, Any]` | `@atomic_command` | Record what the authenticated agent's harness shows against its saved account. |
| `_reset_assumed` | *(async)* `(state: SupplierQuotaWindowState) -> bool` | — | Whether the instance's reset only follows from a passed one: nobody measured or entered it since. |
| `_move_reset` | *(async)* `(state: SupplierQuotaWindowState, resets_at: datetime) -> bool` | — | Set the instance's reset. One at or before its start moves the start too, up to the instance before it. |
| `_apply_measured_window` | *(async)* `(account: SupplierAccount, measured, observed_at: datetime, actor_id: int) -> tuple[Optional[SupplierQuotaLedgerEntry], Optional[str]]` | — | Set the window from the measurement. |
| `_check_revision` | `(account: SupplierAccount, expected: Optional[int]) -> None` | — | — |
| `_key_free` | *(async)* `(key: str, account_id: Optional[int] = None) -> None` | — | — |
| `create_account` | *(async)* `(data: SupplierAccountCreate) -> dict[str, Any]` | `@atomic_command` | — |
| `update_account` | *(async)* `(account_id: int, data: SupplierAccountUpdate) -> dict[str, Any]` | `@atomic_command` | — |
| `_limits_changed` | *(async)* `(account: SupplierAccount) -> None` | — | — |
| `update_window` | *(async)* `(account_id: int, key: str, data: SupplierWindowUpdate) -> dict[str, Any]` | `@atomic_command` | — |
| `record_observation` | *(async)* `(account_id: int, data: SupplierObservationCreate) -> dict[str, Any]` | `@atomic_command` | A person's observation of a window: it sets the state like a measurement does. |
| `_lock_ended_session_limits` | *(async)* `(account_id: int, ended_by: datetime) -> list[int]` | — | Lock the account's agents whose session limit was over by then, before the account as every path does. |
| `_clear_session_limits` | *(async)* `(actor_ids: list[int], window: SupplierQuotaWindow) -> None` | — | A person's reading answers for the agents that can use a model of its window. |
| `record_correction` | *(async)* `(account_id: int, data: SupplierCorrectionCreate) -> dict[str, Any]` | `@atomic_command` | — |
| `_actor` | *(async)* `(actor_id: int, *, fresh: bool = False) -> AgentActor` | — | — |
| `link_actor` | *(async)* `(account_id: int, actor_id: int, data: SupplierActorLink) -> dict[str, Any]` | `@atomic_command` | — |
| `unlink_actor` | *(async)* `(account_id: int, actor_id: int, data: SupplierActorLink) -> dict[str, Any]` | `@atomic_command` | Record that this agent was deliberately unlinked. |
| `_drop_allocations` | *(async)* `(account: SupplierAccount, actor_ids, reason: Optional[str], cause: str) -> None` | — | An agent leaving an account gives its cost allocation back to the account's total. |
| `merge_accounts` | *(async)* `(account_id: int, data: SupplierAccountMerge) -> dict[str, Any]` | `@atomic_command` | Move every actor of the source account to this one and disable the source. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaService (backend/app/services/supplier_quota_service.py)"]
    n1["_seed_team (backend/app/cli/demo_workspace.py)"]
    n2["get_supplier_quota (backend/app/mcp_agent_tools.py)"]
    n3["report_supplier_quota (backend/app/mcp_agent_tools.py)"]
    n4["create_supplier_account (backend/app/routers/supplier_accounts.py)"]
    n5["get_supplier_account (backend/app/routers/supplier_accounts.py)"]
    n6["link_supplier_actor (backend/app/routers/supplier_accounts.py)"]
    n7["list_supplier_accounts (backend/app/routers/supplier_accounts.py)"]
    n8["list_supplier_ledger (backend/app/routers/supplier_accounts.py)"]
    n9["merge_supplier_accounts (backend/app/routers/supplier_accounts.py)"]
    n10["record_supplier_correction (backend/app/routers/supplier_accounts.py)"]
    n11["record_supplier_observation (backend/app/routers/supplier_accounts.py)"]
    n12["record_supplier_quota_measurement (backend/app/routers/supplier_accounts.py)"]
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
    click n0 "../modules/supplier_quota_service.md"
    click n1 "../modules/demo_workspace.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/supplier_accounts.md"
    click n5 "../modules/supplier_accounts.md"
    click n6 "../modules/supplier_accounts.md"
    click n7 "../modules/supplier_accounts.md"
    click n8 "../modules/supplier_accounts.md"
    click n9 "../modules/supplier_accounts.md"
    click n10 "../modules/supplier_accounts.md"
    click n11 "../modules/supplier_accounts.md"
    click n12 "../modules/supplier_accounts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplier_quota_service](../modules/supplier_quota_service.md) | 42 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_team` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `get_supplier_quota` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `report_supplier_quota` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `create_supplier_account` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `get_supplier_account` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `link_supplier_actor` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `list_supplier_accounts` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `list_supplier_ledger` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `merge_supplier_accounts` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `record_supplier_correction` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `record_supplier_observation` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `record_supplier_quota_measurement` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |

> References: showing 12 of 76 logical references; 64 omitted by the 12-row generated summary limit.

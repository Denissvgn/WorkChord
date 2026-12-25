# SupplierCapacityService

**Location:** `backend/app/services/supplier_capacity_service.py:108`
**Kind:** Class
**Bases:** —
**Module:** [supplier_capacity_service](../modules/supplier_capacity_service.md)

## Description

_Auto-generated from `SupplierCapacityService` in `backend/app/services/supplier_capacity_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db, quota: Optional[SupplierQuotaService] = None)` | — | — |
| `_setting` | *(async)* `(account_id: int, catalog_entry_id: int) -> Optional[SupplierModelSetting]` | — | — |
| `samples` | *(async)* `(account: SupplierAccount, catalog_entry_id: int) -> list[Decimal]` | — | The latest point samples. Flat subscription intervals only contribute to exposure and bounds. |
| `_apply_weight` | `(setting: SupplierModelSetting) -> None` | `@staticmethod` | — |
| `_measure` | *(async)* `(account: SupplierAccount, setting: SupplierModelSetting) -> None` | — | — |
| `refresh_weight` | *(async)* `(account: SupplierAccount, catalog_entry_id: Optional[int]) -> None` | — | Recalculate the model's measured weight after a new sample. Call under the account lock. |
| `weight` | *(async)* `(account_id: int, catalog_entry_id: Optional[int]) -> Optional[Decimal]` | — | — |
| `expected_charge` | *(async)* `(account: SupplierAccount, run: AgentRun, catalog_entry_id: Optional[int]) -> tuple[Decimal, dict[str, Any]]` | — | Weight × the task's remaining effort (at most 8 h) when both are known, else the account default. |
| `_entry` | *(async)* `(catalog_key: str) -> AgentModelCatalogEntry` | — | — |
| `set_model` | *(async)* `(account_id: int, catalog_key: str, data: SupplierModelSettingUpdate) -> dict[str, Any]` | `@atomic_command` | Set or clear a person weight and the model's target utilization on one account. |
| `_load` | *(async)* `(account_ids) -> None` | — | — |
| `_window_view` | `(view: Optional[dict], window: SupplierQuotaWindow) -> dict[str, Any]` | — | — |
| `_unknown` | `(reason: str, **values: Any) -> dict[str, Any]` | `@staticmethod` | — |
| `_compute` | `(account: Optional[SupplierAccount], entry: Optional[AgentModelCatalogEntry], *, actor: Optional[AgentActor], reason: Optional[str], now: datetime, access: str) -> dict[str, Any]` | — | One capacity from loaded rows; call ``_load`` for the account first. |
| `_observe` | `(account, entry, *, actor, reason, now) -> dict[str, Any]` | — | Whether the recorded quota evidence of this model, and of this agent, allows a start. |
| `_observe_allocation` | `(account: SupplierAccount, actor: AgentActor, found: dict[str, Any]) -> dict[str, Any]` | — | An API agent also needs its own share of the total, by the same rule that refuses its work. |
| `observe_account` | `(account: SupplierAccount, catalog_key: Optional[str], now: datetime) -> dict[str, Any]` | — | The deciding observation of the windows that apply to the model; call ``_load`` for the account first. |
| `observe_window` | `(account: SupplierAccount, window: SupplierQuotaWindow, now: datetime) -> dict[str, Any]` | — | — |
| `_model_windows` | `(account: SupplierAccount, catalog_key: Optional[str]) -> list[SupplierQuotaWindow]` | — | A window whose catalog keys exclude the model is not an input of its capacity. |
| `_calculate` | `(account, entry, *, actor, reason, now) -> dict[str, Any]` | — | — |
| `_own_allocation` | `(result: dict[str, Any]) -> dict[str, Any]` | `@staticmethod` | A worker's available units and hours come from its own allocation only. |
| `_mask` | `(result: dict[str, Any], own: bool = False) -> dict[str, Any]` | `@staticmethod` | Planning readers see hours and percentages, never money or weights. |
| `capacity` | *(async)* `(account: Optional[SupplierAccount], entry: Optional[AgentModelCatalogEntry], *, actor: Optional[AgentActor] = None, reason: Optional[str] = None, access: str = FULL, now: Optional[datetime] = None) -> dict[str, Any]` | — | The capacity of one model on one account, for one agent when ``actor`` is given. |
| `_actor_account` | `(actor: AgentActor) -> tuple[Optional[SupplierAccount], Optional[str]]` | — | — |
| `agent_capacities` | *(async)* `(pairs: list[tuple[AgentActor, Optional[AgentModelCatalogEntry]]], *, access: str = FULL, now: Optional[datetime] = None) -> list[dict[str, Any]]` | — | Each agent's capacity on the given model, or on its default catalog model when none is given. |
| `agent_capacity` | *(async)* `(actor: AgentActor, entry: Optional[AgentModelCatalogEntry] = None, *, access: str = FULL, now: Optional[datetime] = None) -> dict[str, Any]` | — | An agent's capacity on its default catalog model (or ``entry``, e.g. one of its bindings). |
| `binding_capacities` | *(async)* `(bindings: list[AgentModelBinding], *, access: str = FULL) -> list[Optional[dict[str, Any]]]` | — | Each bound agent's capacity on the binding's model; None for a binding without its model. |
| `_resolve_entries` | *(async)* `(entries: list[AgentModelCatalogEntry]) -> dict[int, tuple[Optional[int], Optional[str]]]` | — | The one active account whose enabled agents are bound to each model, as ``resolve`` decides it. |
| `model_capacities` | *(async)* `(entries: list[AgentModelCatalogEntry], *, access: str = FULL, now: Optional[datetime] = None) -> list[dict[str, Any]]` | — | Each catalog model's capacity on the one account its agents draw on, or why there is none. |
| `model_capacity` | *(async)* `(entry: AgentModelCatalogEntry, *, access: str = FULL, now: Optional[datetime] = None) -> dict[str, Any]` | — | — |
| `read` | *(async)* `(*, account_id: Optional[int] = None, catalog_key: Optional[str] = None, actor_id: Optional[int] = None, access: str = FULL, viewer_id: Optional[int] = None) -> dict[str, Any]` | — | Capacity per model and per agent, narrowed by account, catalog model or agent. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCapacityService (backend/app/services/supplier_capacity_service.py)"]
    n1["get_model_capacity (backend/app/mcp_agent_tools.py)"]
    n2["read_supplier_capacity (backend/app/routers/supplier_accounts.py)"]
    n3["set_supplier_model (backend/app/routers/supplier_accounts.py)"]
    n4["AgentModelCatalogService._with_binding_capacity (backend/app/services/agent_model_catalog_service.py)"]
    n5["AgentModelCatalogService._with_model_capacity (backend/app/services/agent_model_catalog_service.py)"]
    n6["CapacityService.capacity_basis (backend/app/services/capacity_service.py)"]
    n7["QuotaPlanner.__init__ (backend/app/services/quota_planning.py)"]
    n8["SupplierRunService._book_report (backend/app/services/supplier_run_service.py)"]
    n9["SupplierRunService.expected_charge (backend/app/services/supplier_run_service.py)"]
    n10["SupplierRunService.record_attribution (backend/app/services/supplier_run_service.py)"]
    n11["TaskModelChoiceService.options (backend/app/services/task_model_choice.py)"]
    n12["_agent_capacity (backend/tests/test_quota_observation.py)"]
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
    click n0 "../modules/supplier_capacity_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/supplier_accounts.md"
    click n4 "../modules/agent_model_catalog_service.md"
    click n5 "../modules/agent_model_catalog_service.md"
    click n6 "../modules/capacity_service.md"
    click n7 "../modules/quota_planning.md"
    click n8 "../modules/supplier_run_service.md"
    click n9 "../modules/supplier_run_service.md"
    click n10 "../modules/supplier_run_service.md"
    click n11 "../modules/services_task_model_choice.md"
    click n12 "../modules/test_quota_observation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplier_capacity_service](../modules/supplier_capacity_service.md) | 31 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_model_capacity` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `read_supplier_capacity` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `set_supplier_model` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `AgentModelCatalogService._with_binding_capacity` | call | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | 1 |
| `AgentModelCatalogService._with_model_capacity` | call | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | 1 |
| `CapacityService.capacity_basis` | call | [capacity_service](../modules/capacity_service.md) | 1 |
| `QuotaPlanner.__init__` | call | [quota_planning](../modules/quota_planning.md) | 1 |
| `SupplierRunService._book_report` | call | [supplier_run_service](../modules/supplier_run_service.md) | 1 |
| `SupplierRunService.expected_charge` | call | [supplier_run_service](../modules/supplier_run_service.md) | 1 |
| `SupplierRunService.record_attribution` | call | [supplier_run_service](../modules/supplier_run_service.md) | 1 |
| `TaskModelChoiceService.options` | call | [services_task_model_choice](../modules/services_task_model_choice.md) | 1 |
| `_agent_capacity` | call | [test_quota_observation](../modules/test_quota_observation.md) | 1 |

> References: showing 12 of 23 logical references; 11 omitted by the 12-row generated summary limit.

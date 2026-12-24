# SupplierRunService

**Location:** `backend/app/services/supplier_run_service.py:167`
**Kind:** Class
**Bases:** —
**Module:** [supplier_run_service](../modules/supplier_run_service.md)

## Description

_Auto-generated from `SupplierRunService` in `backend/app/services/supplier_run_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db, quota: Optional[SupplierQuotaService] = None)` | — | — |
| `_catalog_entry_id` | *(async)* `(run: AgentRun) -> Optional[int]` | — | The catalog entry the run was bound to, else the actor's default binding. |
| `_applies` | `(window: SupplierQuotaWindow, catalog_key: Optional[str]) -> bool` | `@staticmethod` | — |
| `_charge` | *(async)* `(account_id: int, identity: str) -> Optional[SupplierRunCharge]` | — | — |
| `_latest_observation` | *(async)* `(account: SupplierAccount) -> Optional[SupplierQuotaLedgerEntry]` | — | The newest measurement of the weekly window that set its state (not a superseded one). |
| `expected_charge` | *(async)* `(account: SupplierAccount, run: AgentRun, catalog_entry_id: Optional[int]) -> tuple[Decimal, dict[str, Any]]` | — | What a new run is expected to charge until it is measured or reported, and how that was decided. |
| `_ensure_charge` | *(async)* `(account: SupplierAccount, run: AgentRun, *, expected: Optional[Decimal] = None, details: Optional[dict[str, Any]] = None) -> tuple[SupplierRunCharge, bool]` | — | — |
| `_in_flight` | *(async)* `(account: SupplierAccount) -> dict[Optional[str], Decimal]` | — | Open estimates of the account by catalog key. |
| `refresh_estimates` | *(async)* `(account: SupplierAccount, *, at: datetime, cause: str, actor_id: Optional[int] = None, mark_estimated: bool = False) -> None` | — | Make every window's ``estimated`` equal the open estimates that apply to it; book each change. |
| `_state_at` | *(async)* `(account: SupplierAccount, window: SupplierQuotaWindow, at: datetime) -> Optional[SupplierQuotaWindowState]` | — | The window instance containing ``at``; a charge never reduces a later instance. |
| `_book` | *(async)* `(account: SupplierAccount, charge: SupplierRunCharge, *, target: Decimal, kind: str, source_ref: str, at: datetime, basis: Optional[str], estimate: bool, flag: str, state_name: str, snapshot: Optional[dict] = None, details: Optional[dict] = None) -> None` | — | Book ``target`` as the run's total: one ledger entry of the difference to what was booked before. |
| `convert` | *(async)* `(account: SupplierAccount, report, catalog_entry_id: Optional[int], started_on: Optional[date] = None) -> Conversion` | — | Reported cost in the account currency, then the linked card's list prices, then the report's pricing basis. |
| `_bounded` | `(conversion: Conversion) -> Conversion` | `@staticmethod` | — |
| `_account_at_run_start` | `(actor: Optional[AgentActor], run: AgentRun) -> Optional[int]` | `@staticmethod` | — |
| `on_run_started` | *(async)* `(run: AgentRun) -> None` | — | Start the run's charge: its estimate (subscription) or reservation (API) counts from now. |
| `on_usage_report` | *(async)* `(run: AgentRun, row, report) -> None` | — | Book an accepted usage report of an API run once; a later revision books only the difference. |
| `_after_change` | *(async)* `(account: SupplierAccount, now: datetime) -> None` | — | — |
| `_book_report` | *(async)* `(account: SupplierAccount, charge: SupplierRunCharge, run: AgentRun, row, report) -> None` | — | — |
| `after_measurement` | *(async)* `(account: SupplierAccount, actor_id: int, observed_at: datetime, entry: Optional[SupplierQuotaLedgerEntry], *, agent: bool = True) -> None` | — | Link runs to a measurement, close the estimates it replaces and re-add those still running. |
| `_replace_estimates` | *(async)* `(account: SupplierAccount, observed_at: datetime, entry: Optional[SupplierQuotaLedgerEntry]) -> None` | — | — |
| `_measurement_exclusion` | *(async)* `(charge: SupplierRunCharge, before, after) -> str \| None` | — | A usable pair is necessary, never sufficient, for attributing account consumption. |
| `_session_exclusion` | *(async)* `(charge, run, before, after, data: SupplierRunAttribution) -> str \| None` | — | — |
| `record_attribution` | *(async)* `(account_id: int, run_id: int, data: SupplierRunAttribution)` | `@atomic_command` | A trusted host reports the complete interval separately from the worker's own meter report. |
| `_sweep` | *(async)* `(account: SupplierAccount, now: datetime) -> int` | — | Flag runs that ended over 30 minutes ago without a measurement or usable report. |
| `sweep` | *(async)* `(account_id: int) -> None` | — | — |
| `flag_counts` | *(async)* `(account_id: int, now: datetime) -> dict[str, int]` | — | — |
| `list_runs` | *(async)* `(account_id: int, *, access: str = FULL, before_id: Optional[int] = None, limit: int = 50, flag: Optional[str] = None) -> dict[str, Any]` | — | Run charges of an account, newest first, after sweeping runs that are due. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierRunService (backend/app/services/supplier_run_service.py)"]
    n1["list_supplier_runs (backend/app/routers/supplier_accounts.py)"]
    n2["record_supplier_run_attribution (backend/app/routers/supplier_accounts.py)"]
    n3["AgentService.start_run (backend/app/services/agent_service.py)"]
    n4["AgentWorkService.begin (backend/app/services/agent_work_service.py)"]
    n5["ExecutionUsageService.write (backend/app/services/execution_usage_service.py)"]
    n6["SupplierQuotaService.account_view (backend/app/services/supplier_quota_service.py)"]
    n7["SupplierQuotaService.record_correction (backend/app/services/supplier_quota_service.py)"]
    n8["SupplierQuotaService.record_measurement (backend/app/services/supplier_quota_service.py)"]
    n9["SupplierQuotaService.record_observation (backend/app/services/supplier_quota_service.py)"]
    n10["test_mixed_local_run_has_no_supplier_charge_after_report_or_relink (backend/tests/test_quota_coverage.py)"]
    n11["_start (backend/tests/test_supplier_cost_limits.py)"]
    n12["_attribute (backend/tests/test_supplier_run_charges.py)"]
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
    click n0 "../modules/supplier_run_service.md"
    click n1 "../modules/supplier_accounts.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/agent_work_service.md"
    click n5 "../modules/execution_usage_service.md"
    click n6 "../modules/supplier_quota_service.md"
    click n7 "../modules/supplier_quota_service.md"
    click n8 "../modules/supplier_quota_service.md"
    click n9 "../modules/supplier_quota_service.md"
    click n10 "../modules/test_quota_coverage.md"
    click n11 "../modules/test_supplier_cost_limits.md"
    click n12 "../modules/test_supplier_run_charges.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplier_run_service](../modules/supplier_run_service.md) | 27 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_supplier_runs` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `record_supplier_run_attribution` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `AgentService.start_run` | call | [agent_service](../modules/agent_service.md) | 1 |
| `AgentWorkService.begin` | call | [agent_work_service](../modules/agent_work_service.md) | 1 |
| `ExecutionUsageService.write` | call | [execution_usage_service](../modules/execution_usage_service.md) | 1 |
| `SupplierQuotaService.account_view` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService.record_correction` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService.record_measurement` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `SupplierQuotaService.record_observation` | call | [supplier_quota_service](../modules/supplier_quota_service.md) | 1 |
| `test_mixed_local_run_has_no_supplier_charge_after_report_or_relink` | call | [test_quota_coverage](../modules/test_quota_coverage.md) | 2 |
| `_start` | call | [test_supplier_cost_limits](../modules/test_supplier_cost_limits.md) | 1 |
| `_attribute` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 1 |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.

# supplier_quota_service Module

**Path:** `backend/app/services/supplier_quota_service.py`

## Description

Supplier accounts, their quota windows, agent measurements and the append-only quota ledger.

Every change of a window state, and every configuration change of an account,
adds exactly one ledger entry naming the principal, and runs while the account
row is locked (``lock_supplier_account``), so concurrent changes of one account
serialize and none is lost.

Window resets are lazy: once ``now`` reaches a state's ``resets_at``, reads show
the next instance (used 0, ``source: window_reset``) without writing; the next
write of that window materializes the instance and a ``window_reset`` entry that
closes the old one.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `AGENT_TASK_WRITE_SCOPES`, `SUPPLIER_MEASUREMENT_GRANT`, `AuthorityError`, `internal_authority` |
| `app.commands` | `atomic_command` |
| `app.http_authority` | `require_workspace_admin_authority` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentRun` |
| `app.models.supplier_quota` | `AMOUNT_SCALE`, `SupplierAccount`, `SupplierQuotaLedgerEntry`, `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.refusal_next_steps` | `next_step_for` |
| `app.schemas.supplier_quota` | `SupplierAccountCreate`, `SupplierAccountMerge`, `SupplierAccountUpdate`, `SupplierActorLink`, `SupplierCorrectionCreate`, `SupplierObservationCreate`, `SupplierQuotaMeasurement`, `SupplierWindowUpdate` |
| `app.services.agent_service` | `actor_has_scope` |
| `app.services.quota_coverage` | `guard_account_removal`, `guard_account_removal` |
| `app.services.supplier_limit_service` | `SUPPLIER_COST_LIMIT_REACHED`, `default_min_reservation`, `SupplierLimitService`, `SupplierLimitService`, `require_person_admin`, `require_person_admin`, `SupplierLimitService`, `SupplierLimitService`, `SupplierLimitService` |
| `app.services.supplier_run_service` | `SupplierRunService`, `SupplierRunService`, `SupplierRunService`, `SupplierRunService` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `datetime` | `UTC`, `datetime`, `timedelta` |
| `decimal` | `Decimal` |
| `sqlalchemy` | `func`, `select`, `update` |
| `sqlalchemy.exc` | `IntegrityError` |
| `typing` | `Any`, `Optional` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/supplier_quota_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/supplier_quota_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (26) |
| Outbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 34 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [SupplierQuotaError](../entities/SupplierQuotaError.md) | 79 | `RuntimeError` | A refusal with a stable code, an HTTP status and the context needed to act on it. |
| [SupplierQuotaService](../entities/SupplierQuotaService.md) | 310 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `quota_report_scope_refusal` | `() -> SupplierQuotaError` | — | The refusal of an agent that holds none of QUOTA_REPORT_SCOPES, the same over REST and MCP. |
| `require_quota_report_scope` | `(actor: AgentActor) -> None` | — | Refuse an agent that holds none of QUOTA_REPORT_SCOPES, with the same code over REST and MCP. |
| `_amount` | `(value: Decimal) -> Decimal` | — | — |
| `_json` | `(value: Any) -> Any` | — | — |
| `_add_months` | `(value: datetime, months: int) -> datetime` | — | — |
| `quota_observation` | `(state: str, reason: Optional[str] = None, next_action: str = 'none', **values: Any) -> dict[str, Any]` | — | One observation in the shape every capacity read returns; what is not known stays null. |
| `reading_effect` | `(recorded_reset: datetime, recorded_used: Decimal, observed_at: datetime, resets_at: datetime, used: Decimal) -> str` | — | What a reading, not older than the recorded one, does to the recorded window. The host check uses the same rule. |
| `observe_window` | `(account: SupplierAccount, window: SupplierQuotaWindow, view: Optional[dict], now: datetime, hold_end: Optional[datetime]) -> dict[str, Any]` | — | What one window's recorded reading allows, from its ``_state_view`` with amounts. |
| `worst_observation` | `(observations: list[dict[str, Any]]) -> dict[str, Any]` | — | The observation that decides: the worst state, then the longest exhaustion or the reading that ends first. |
| `month_bounds` | `(at: datetime, cycle_day: Optional[int]) -> tuple[datetime, datetime]` | — | The billing month containing ``at``: calendar month in UTC, or from ``cycle_day`` (1-28). |
| `next_instance` | `(account: SupplierAccount, state: SupplierQuotaWindowState, at: datetime) -> tuple[datetime, datetime]` | — | Bounds of the instance containing ``at`` after ``state`` has reset. |
| `lock_supplier_account` | *(async)* `(db, account_id: int) -> SupplierAccount` | — | Lock the account row for the rest of the transaction and return it freshly read. |
| `lock_actors` | *(async)* `(db, actor_ids) -> dict[int, AgentActor]` | — | Lock agent actor rows, in id order, for the rest of the transaction and return them freshly read. |
| `read_access` | `(authority, *, worker_ok: bool = False) -> str` | — | full (operators, trusted local), agent (PM readers: amounts, ledger without principal), percent (people). |
| `require_admin` | `(authority) -> None` | — | Supplier writes follow the shared workspace admin rule; an internal call (no authority) passes. |

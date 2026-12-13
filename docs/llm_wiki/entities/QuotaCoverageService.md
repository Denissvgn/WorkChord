# QuotaCoverageService

**Location:** `backend/app/services/quota_coverage.py:161`
**Kind:** Class
**Bases:** —
**Module:** [quota_coverage](../modules/quota_coverage.md)

## Description

_Auto-generated from `QuotaCoverageService` in `backend/app/services/quota_coverage.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `report` | *(async)* `(actor_id = None) -> list[dict]` | — | Include unbound and disabled directory actors. Archived identities retain their ledger only. |
| `repair` | *(async)* `(actor_id: int, data: AgentQuotaRepair) -> dict` | `@atomic_command` | — |
| `configure` | *(async)* `(actor_id: int, data: AgentQuotaSource, *, expected = None, reason = 'Registration')` | — | Join the caller's command so registration, approval and account ledger commit together. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaCoverageService (backend/app/services/quota_coverage.py)"]
    n1["quota_coverage (backend/app/routers/supplier_accounts.py)"]
    n2["repair_quota_coverage (backend/app/routers/supplier_accounts.py)"]
    n3["AgentService.create_actor (backend/app/services/agent_service.py)"]
    n4["test_mixed_local_run_has_no_supplier_charge_after_report_or_relink (backend/tests/test_quota_coverage.py)"]
    n5["test_racing_unlink_cannot_leave_untracked_work (backend/tests/test_quota_coverage.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/quota_coverage.md"
    click n1 "../modules/supplier_accounts.md"
    click n2 "../modules/supplier_accounts.md"
    click n3 "../modules/agent_service.md"
    click n4 "../modules/test_quota_coverage.md"
    click n5 "../modules/test_quota_coverage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_coverage](../modules/quota_coverage.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `quota_coverage` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `repair_quota_coverage` | call | [supplier_accounts](../modules/supplier_accounts.md) | 1 |
| `AgentService.create_actor` | call | [agent_service](../modules/agent_service.md) | 1 |
| `test_mixed_local_run_has_no_supplier_charge_after_report_or_relink` | call | [test_quota_coverage](../modules/test_quota_coverage.md) | 1 |
| `test_racing_unlink_cannot_leave_untracked_work` | call | [test_quota_coverage](../modules/test_quota_coverage.md) | 1 |

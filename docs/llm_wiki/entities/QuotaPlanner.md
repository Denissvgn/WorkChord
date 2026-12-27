# QuotaPlanner

**Location:** `backend/app/services/quota_planning.py:250`
**Kind:** Class
**Bases:** —
**Module:** [quota_planning](../modules/quota_planning.md)

## Description

_Auto-generated from `QuotaPlanner` in `backend/app/services/quota_planning.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db, *, now: Optional[datetime] = None, team = None)` | — | — |
| `_instances` | `(account: SupplierAccount, window: SupplierQuotaWindow, start: datetime, end: datetime) -> Optional[_Window]` | — | The window's instances from now to ``end`` and the units they give inside [start, end). |
| `_windows` | `(account: SupplierAccount, catalog_key: str, start: datetime, end: datetime) -> tuple[list[_Window], Optional[str]]` | — | — |
| `_allocation_units` | *(async)* `(account: SupplierAccount, actor_ids: set[int], start: datetime, end: datetime) -> Decimal` | — | What the API agents' allocations give over the span: what is left now, then each month's amount. |
| `_open_work` | *(async)* `(member_ids: Iterable[int], iteration_ids: Iterable[int]) -> list[Any]` | — | — |
| `_work_bases` | *(async)* `(work, members, defaults) -> dict[int, QuotaBasis]` | — | Resolve selected pairs in batches. A stale selection never falls back to its sibling. |
| `_span` | `(iteration: Iteration, today: date) -> tuple[date, datetime, datetime]` | `@staticmethod` | — |
| `_working_dates` | `(iteration: Iteration, first: date) -> list[date]` | `@staticmethod` | — |
| `_pace_hours` | *(async)* `(members: list[TeamMember], first: date, last: date) -> Decimal` | — | What the rows can lay out at their pace from ``first`` to ``last``, as the scheduler lays them out. |
| `quota_rows` | *(async)* `(iteration: Iteration, members: list[TeamMember]) -> Optional[QuotaRows]` | — | Which of ``members`` plan by supplier quota, with what was read to say so. |
| `plan` | *(async)* `(iteration: Iteration, members: list[TeamMember]) -> QuotaPlan` | — | — |
| `_shared` | *(async)* `(iteration: Iteration, bases: dict[int, QuotaBasis], task_bases: dict[int, QuotaBasis], account_windows: dict[int, dict[str, _Window]], own_work: list[Any], access: str, today: date) -> list[dict[str, Any]]` | — | Each window instance's planned consumption over every open iteration sharing the account. |
| `_money` | `(item: dict[str, Any], access: str) -> bool` | `@staticmethod` | Planning readers see percentages and hours, never money. |
| `_mask` | `(item: dict[str, Any], access: str) -> dict[str, Any]` | — | — |
| `_worded` | `(issue: dict[str, Any]) -> dict[str, Any]` | — | Add the message key, its values and the text in the reader's language to a finding. |
| `_issue` | `(code: str, item: dict[str, Any], access: str, **extra: Any) -> dict[str, Any]` | — | — |
| `_observed` | `(account: SupplierAccount, window: SupplierQuotaWindow) -> dict[str, Any]` | — | — |
| `_shared_issue` | `(iteration, account, window, instance, by_iteration, iterations, total, access, authority) -> dict[str, Any]` | — | — |
| `_drift` | `(task_bases: dict[int, QuotaBasis], account_windows: dict[int, dict[str, _Window]], work: list[Any], access: str, starts: Mapping[int, Optional[date]]) -> list[dict[str, Any]]` | — | Work starting inside each window's current instance, in order of ``starts``, against what it has left. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaPlanner (backend/app/services/quota_planning.py)"]
    n1["CapacityService.schedule_issues (backend/app/services/capacity_service.py)"]
    n2["IterationModelTargetService._plan (backend/app/services/quota_planning.py)"]
    n3["SchedulerService.saved_row_days (backend/app/services/scheduler_service.py)"]
    n4["test_retained_checkpoint_stops_work_before_lease_expiry (backend/tests/test_release_disconnected_work.py)"]
    n5["backend/tests/test_row_occupied_days_quota.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/quota_planning.md"
    click n1 "../modules/capacity_service.md"
    click n2 "../modules/quota_planning.md"
    click n3 "../modules/scheduler_service.md"
    click n4 "../modules/test_release_disconnected_work.md"
    click n5 "../modules/test_row_occupied_days_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_planning](../modules/quota_planning.md) | 19 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CapacityService.schedule_issues` | call | [capacity_service](../modules/capacity_service.md) | 1 |
| `IterationModelTargetService._plan` | call | [quota_planning](../modules/quota_planning.md) | 1 |
| `SchedulerService.saved_row_days` | call | [scheduler_service](../modules/scheduler_service.md) | 1 |
| `test_retained_checkpoint_stops_work_before_lease_expiry` | call | [test_release_disconnected_work](../modules/test_release_disconnected_work.md) | 2 |
| `test_row_occupied_days_quota` | import | [test_row_occupied_days_quota](../modules/test_row_occupied_days_quota.md) | — |

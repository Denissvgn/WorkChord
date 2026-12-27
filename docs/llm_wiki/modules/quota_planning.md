# quota_planning Module

**Path:** `backend/app/services/quota_planning.py`

## Description

Planning agent work by supplier quota instead of days of availability.

An explicit task choice addresses a single actor and binding. A profile default
is usable for legacy work only when it identifies one eligible actor. Rows with
local or unresolved work keep their shared calendar limit, even when some
tasks on the same row also draw on a supplier account.

For each supplier model used by the iteration's quota rows:

* ``projected_units`` is the quota the account can still give over the rest of
  the iteration: the current window instance's remainder plus the limit of each
  later instance that starts before the iteration ends, the last one pro-rated
  by the share of its length inside the iteration; the smallest over the
  windows that apply to the model. API agents are also capped by their cost
  allocations.
* The iteration's target for the model (``iteration_model_targets``) is the
  model's share of that quota; without one the share is 100%.
* The model's target utilization (its supplier model setting, else the
  account default of 80%) is how much of the share the scheduler fills:
  ``available_hours = projected_units × share × utilization ÷ weight``,
  pooled across the iteration's quota rows of the model.

Planned work is the effort of the open work assigned to those rows. Planning
more than is available is ``supplier_quota_overcommitted``. Open iterations
sharing an account spread their planned consumption evenly over their remaining
working dates; a window instance whose total exceeds what it has is
``supplier_quota_shared_overcommit`` for every iteration involved. When the work
dated inside the current window instance needs more than the window has left,
``supplier_quota_drift`` names the tasks at risk; a schedule run judges it on the
dates it proposes (``QuotaPlan.issues_on``). A model whose quota cannot be
read is ``supplier_quota_unknown``. Drift and unknown quota are advisory: they
never refuse a schedule.

Each finding carries a ``message_key`` and its ``params`` for clients that word
it themselves, and a ``message`` in the reader's (workspace) language. Its
``percent_base`` names what 100% of its quota amounts stands for: one weekly
window of a subscription account (API amounts are money).

Days remain the layout of quota rows: the scheduler places their work at the
row's pace (calendar hours × (1 − operational utilization) × coefficient), with
the availability percentage ignored. The day-based shared-profile checks do not
apply to quota rows.

Reads write nothing. Account time is UTC: a working date belongs to the window
instance that contains its 12:00 UTC. An instance starts at its reset, so a reset
at exactly 12:00 UTC puts that date in the new instance.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `AuthorityError`, `internal_authority`, `require_project` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `lock_iterations` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.iteration` | `Iteration` |
| `app.models.supplier_quota` | `IterationModelTarget`, `SupplierAccount`, `SupplierCostAllocation`, `SupplierQuotaWindow` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.services.agent_dispatchability` | `ANY_TEAM`, `profile_dispatchability`, `profile_dispatchability`, `requesting_dispatch_team` |
| `app.services.calendar_rules` | `AnnualCalendars` |
| `app.services.capacity_adjustments` | `load_dated_availability` |
| `app.services.capacity_service` | `CapacityService` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.language_service` | `QUOTA_PERCENT_BASE_WEEKLY_WINDOW`, `resolve_runtime_ui_language`, `supplier_quota_issue_params`, `supplier_quota_issue_text` |
| `app.services.operating_teams` | `resolve_project_team` |
| `app.services.quota_coverage` | `coverage_by_actor` |
| `app.services.retained_work` | `planning_hours` |
| `app.services.supplier_capacity_service` | `planning_weights`, `SupplierCapacityService`, `_applies`, `_applies`, `_applies` |
| `app.services.supplier_quota_service` | `API_WINDOW`, `FULL`, `PERCENT`, `WEEK`, `ZERO`, `_amount`, `_json`, `month_bounds`, `quota_observation`, `read_access` |
| `app.services.team_service` | `TeamService` |
| `app.services.work_metrics` | `included_work_ids`, `working_today` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `collections` | `defaultdict` |
| `dataclasses` | `dataclass`, `field` |
| `datetime` | `UTC`, `date`, `datetime`, `time`, `timedelta` |
| `decimal` | `Decimal` |
| `functools` | `partial` |
| `sqlalchemy` | `select` |
| `sqlalchemy.orm` | `selectinload` |
| `types` | `SimpleNamespace` |
| `typing` | `Any`, `Callable`, `Iterable`, `Mapping`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/quota_planning.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/quota_planning.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (21) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 29 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [QuotaBasis](../entities/QuotaBasis.md) | 130 | — | The account and model of an exact actor, or an unambiguous default. |
| [QuotaPlan](../entities/QuotaPlan.md) | 144 | — | The quota view of one iteration: which rows plan by quota, per-model utilization and the issues. |
| [QuotaRows](../entities/QuotaRows.md) | 223 | — | The rows that plan by supplier quota, and each row's open tasks with the model each resolves to. |
| [_Instance](../entities/Instance.md) | 235 | — | — |
| [_Window](../entities/Window.md) | 243 | — | — |
| [QuotaPlanner](../entities/QuotaPlanner.md) | 250 | — | — |
| [IterationModelTargetService](../entities/IterationModelTargetService.md) | 791 | — | Read and set an iteration's target per supplier model (its share of the account's projected quota). |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `percent_base` | `(quota_unit: Optional[str]) -> Optional[str]` | — | What 100% stands for in an issue's quota amounts: one weekly window of a subscription; API quota is money. |
| `blocking` | `(issues: Iterable[dict[str, Any]]) -> list[dict[str, Any]]` | — | The capacity issues that refuse a schedule commitment (advisory quota findings left out). |
| `_number` | `(value: Optional[Decimal]) -> Optional[float]` | — | — |
| `_hours` | `(value: Decimal) -> Decimal` | — | — |
| `resolve_quota_profiles` | *(async)* `(db, profile_ids: Iterable[int], *, team = None) -> dict[int, QuotaBasis]` | — | The quota basis of each ``agent`` profile that has one; other profiles are left out. |

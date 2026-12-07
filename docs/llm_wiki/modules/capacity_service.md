# capacity_service Module

**Path:** `backend/app/services/capacity_service.py`

## Description

Owns versioned person calendar and absence commands, date-based capacity projections, and commitment constraints. Managed edits require the linked human or an operator; trusted-local mode retains its explicit open boundary. Absence unions, calendar hours, allocation, utilization and coefficients are applied once. Private allocations contribute aggregate busy time only. Unknown effort and calendar coverage remain explicit; commitments require linked profiles, sufficient capacity and allocation date coverage.

Commitment projections select only required scalar task fields after complete scoped ancestry validation. Shared capacity conflicts remain aggregate constraints and never serialize private work or absence details.

Personal calendar choices apply to each relevant year across that person's allocations. With inherited rules, the service compares the allocations active on each local date. A missing year or incompatible overlapping policies keeps the available hours unknown. Changing an explicit annual selection checks the prior rules of the person's issued work, including the inherited rules that applied before their first personal selection.

An uncovered year in a saved commitment leaves its proportional daily effort uncertain, including when its allocation belongs to another project. The draft carries a warning for the visible capacity owner. Publishing a baseline requires that owner to reconcile the underlying annual rules.

Agent rows that draw on a supplier account with a known model weight are planned by quota instead of days (`QuotaPlanner`): their available hours come from the account's projected quota, the iteration's model target and the target utilization, and quota findings are reported beside the day-based issues. Advisory quota findings (drift, unknown quota) never block a schedule.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `lock_iterations`, `lock_planning` |
| `app.config` | `get_settings`, `get_settings` |
| `app.models.agent` | `AgentActor` |
| `app.models.calendar` | `Calendar` |
| `app.models.capacity` | `PlanningState`, `ProfileAbsence`, `ProfileAvailability` |
| `app.models.iteration` | `Iteration` |
| `app.models.task` | `Task`, `Task`, `Task`, `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile`, `Vacation` |
| `app.services.agent_dispatchability` | `requesting_dispatch_team` |
| `app.services.calendar_rules` | `AnnualCalendars`, `YearRules`, `rule_signature`, `task_uses_years` |
| `app.services.calendar_service` | `CalendarService` |
| `app.services.capacity_adjustments` | `load_dated_availability` |
| `app.services.execution_planning_window` | `live_assignments` |
| `app.services.quota_planning` | `resolve_quota_profiles`, `QuotaPlanner` |
| `app.services.snapshot_service` | `SnapshotService` |
| `app.services.supplier_capacity_service` | `SupplierCapacityService` |
| `app.services.supplier_quota_service` | `PERCENT`, `read_access` |
| `app.services.task_service` | `TaskService` |
| `app.services.work_metrics` | `CURRENT_EFFORT_EXCLUDED_STATUSES`, `included_work_ids`, `working_today`, `working_today`, `included_work_ids` |
| `collections` | `defaultdict` |
| `dataclasses` | `dataclass` |
| `datetime` | `date`, `timedelta` |
| `sqlalchemy` | `delete`, `select`, `update`, `func` |
| `sqlalchemy.orm` | `selectinload`, `selectinload`, `selectinload`, `selectinload` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/capacity_service.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/capacity_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (21) |
| Inbound | `scripts` (1) |
| Outbound | `backend` (20) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 40 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [CommitmentRate](../entities/CommitmentRate.md) | 38 | — | — |
| [PeriodCommitments](../entities/PeriodCommitments.md) | 53 | — | Fold baseline rates at interval boundaries without expanding each task into daily rows. |
| [CapacityService](../entities/CapacityService.md) | 127 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `day_hours` | `(calendar, day)` | — | Return the hours of one matching record for existing single-date callers. |
| `agreed_calendar` | `(coverages, year)` | — | Resolve actual overlapping allocation rules, retaining ambiguity and missing coverage. |

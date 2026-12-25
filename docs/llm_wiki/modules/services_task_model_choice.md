# task_model_choice Module

**Path:** `backend/app/services/task_model_choice.py`

## Description

A PM may fill an empty model choice. Dispatch remains a separate command.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError`, `internal_authority`, `require_project` |
| `app.commands` | `atomic_command`, `PlanningConflict` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentTaskAssignment` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.schemas.task` | `TaskUpdate` |
| `app.schemas.task_brief` | `TaskBrief` |
| `app.schemas.task_model_choice` | `ModelOption`, `ModelTask`, `ModelTaskPage`, `SetTaskModel`, `TaskModelOptions`, `TaskModelSaved` |
| `app.services.agent_dispatchability` | `profile_dispatchability`, `requesting_dispatch_team` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `app.services.operating_teams` | `resolve_project_team`, `resolve_project_team` |
| `app.services.quota_coverage` | `coverage_by_actor`, `resolve_coverage`, `require_coverage` |
| `app.services.supplier_capacity_service` | `SupplierCapacityService` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.supplier_quota_service` | `PERCENT`, `quota_observation`, `read_access` |
| `app.services.task_routing_service` | `check_routing` |
| `app.services.task_service` | `TaskService` |
| `app.services.team_eligibility` | `project_actors` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `sqlalchemy` | `select` |
| `sqlalchemy.orm` | `selectinload` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/task_model_choice.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/services_task_model_choice.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (3) |
| Outbound | `backend` (18) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 21 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskModelChoiceService](../entities/TaskModelChoiceService.md) | 44 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_task_info` | `(task, reason = None)` | — | — |
| `_live` | `()` | — | — |
| `_routing` | `(task)` | — | — |
| `_proposal` | `(task, key)` | — | — |

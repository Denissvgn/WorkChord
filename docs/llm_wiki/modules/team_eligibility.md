# team_eligibility Module

**Path:** `backend/app/services/team_eligibility.py`

## Description

Intersect operating membership with project permissions and runtime constraints.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.commands` | `PlanningConflict` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding` |
| `app.models.identity` | `Principal`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.team_member` | `TeamMember` |
| `app.services.agent_dispatchability` | `profile_dispatchability`, `requesting_dispatch_team` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `app.services.operating_teams` | `resolve_project_team` |
| `app.services.quota_coverage` | `coverage_by_actor` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `sqlalchemy` | `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/team_eligibility.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/team_eligibility.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (7) |
| Outbound | `backend` (11) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 18 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `project_actors` | *(async)* `(db, project_id, team, *, review = False)` | — | None means the workspace has not adopted operating teams for this scope. |
| `eligible_worker_profiles` | *(async)* `(db, project_id, team)` | — | Recommend a shared row only if an eligible member can actually carry it. |
| `require_task_actor` | *(async)* `(db, task, actor, purpose, binding_id = None, *, reviewer_profile_id = None, initial = True)` | — | Revalidate the selected identity when receiving work, never when giving it up. |

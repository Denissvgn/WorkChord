# team_transition Module

**Path:** `backend/app/services/team_transition.py`

## Description

Reviewed, restartable backfill of missing team and capacity references.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `PlanningConflict`, `atomic_command`, `lock_iterations`, `lock_planning` |
| `app.http_authority` | `require_workspace_admin_authority` |
| `app.models.operating_teams` | `OperatingTeam`, `OperatingTeamEvent` |
| `app.models.project` | `Initiative`, `Project` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember` |
| `app.schemas.operating_teams` | `TeamMapping`, `TeamMappingResult` |
| `app.schemas.project` | `InitiativeUpdate`, `ProjectUpdate` |
| `app.services.operating_teams` | `_actors`, `require_capacity_profile`, `resolve_project_team`, `transition_report` |
| `app.services.project_service` | `ProjectService` |
| `app.services.team_service` | `TeamService` |
| `hashlib` | `sha256` |
| `json` | `json` |
| `sqlalchemy` | `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/team_transition.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/team_transition.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (11) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TeamTransition](../entities/team_transition_TeamTransition.md) | 22 | — | — |

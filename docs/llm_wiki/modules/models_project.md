# project Module

**Path:** `backend/app/models/project.py`

## Description

Project model.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.models.agent` | `AgentActor` |
| `app.models.iteration` | `Iteration` |
| `app.models.operating_teams` | `OperatingTeam` |
| `app.models.release` | `Release` |
| `app.models.request_source` | `RequestSourceLink` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.models.user_session` | `UserSession` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `date`, `datetime` |
| `enum` | `Enum` |
| `hashlib` | `sha256` |
| `sqlalchemy` | `func`, `select`, `Boolean`, `CheckConstraint`, `Date`, `ForeignKey`, `Index`, `Integer`, `JSON`, `String`, `Text`, `event`, `false` |
| `sqlalchemy.orm` | `column_property`, `Mapped`, `mapped_column`, `relationship` |
| `typing` | `TYPE_CHECKING`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/models/project.py"]
    n2["scripts"]
    n0 --> n1
    n1 --> n0
    n2 --> n1
    click n1 "../modules/models_project.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (125) |
| Inbound | `scripts` (2) |
| Outbound | `backend` (10) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 130 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ProjectStatus](../entities/models_project_ProjectStatus.md) | Enum | 27 | `str`, `Enum` | Project lifecycle status. |
| [ProjectHealth](../entities/models_project_ProjectHealth.md) | Enum | 37 | `str`, `Enum` | Project delivery health. |
| [ProjectMilestoneStatus](../entities/models_project_ProjectMilestoneStatus.md) | Enum | 45 | `str`, `Enum` | Explicit lifecycle status for a project milestone. |
| [Initiative](../entities/models_project_Initiative.md) | Class | 53 | `Base` | Strategic goal that groups related projects on the roadmap. |
| [Project](../entities/models_project_Project.md) | Class | 118 | `Base` | Outcome-oriented planning container above tasks and iterations. |
| [ProjectUpdateEntry](../entities/models_project_ProjectUpdateEntry.md) | Class | 243 | `Base` | Append-only structured status update for a project. |
| [ProjectMilestone](../entities/models_project_ProjectMilestone.md) | Class | 300 | `Base` | Manually ordered milestone for a single project roadmap. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_default_routing_conflict_mode` | `(target, args, kwargs)` | `@event.listens_for(Project, 'init')` | — |

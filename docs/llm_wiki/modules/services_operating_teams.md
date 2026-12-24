# operating_teams Module

**Path:** `backend/app/services/operating_teams.py`

## Description

One directory, typed memberships and live project scope resolution.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `lock_planning` |
| `app.http_authority` | `require_workspace_admin_authority` |
| `app.models.agent` | `AgentActor`, `AgentTaskAssignment` |
| `app.models.iteration` | `Iteration` |
| `app.models.operating_teams` | `OperatingTeam`, `OperatingTeamEvent`, `OperatingTeamMember` |
| `app.models.project` | `Initiative`, `Project` |
| `app.models.system_settings` | `SystemSetting` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile`, `TeamMemberProfileSkill` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS`, `CollectionLimitExceededError` |
| `app.schemas.operating_teams` | `ActorDirectory`, `ActorRef`, `DirectoryActor`, `OperatingTeamChange`, `OperatingTeamCreate`, `OperatingTeamResponse`, `TeamReviewRecord`, `TeamTransitionReport` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupService` |
| `app.services.execution_planning_window` | `LIVE_ASSIGNMENT_STATES` |
| `app.utils.not_found` | `NotFoundError` |
| `collections` | `defaultdict` |
| `dataclasses` | `dataclass` |
| `sqlalchemy` | `delete`, `func`, `literal`, `or_`, `select`, `union_all`, `update` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/operating_teams.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/services_operating_teams.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (34) |
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 48 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [EffectiveTeam](../entities/EffectiveTeam.md) | 30 | — | — |
| [OperatingTeamService](../entities/OperatingTeamService.md) | 277 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `teams_required` | *(async)* `(db) -> bool` | — | Serialized setup or a usable roster enforces membership permanently. |
| `initialize_team_policy` | *(async)* `(db)` | — | Protect upgraded workspaces too. Never infer membership from existing work. |
| `_ref` | `(member) -> ActorRef` | — | — |
| `_visibility` | *(async)* `(db)` | — | — |
| `_blocked` | `(profile, actor = None)` | — | — |
| `_actors` | *(async)* `(db, refs, *, lock = False, skills = False)` | — | Call after checking visibility, or internally for a membership decision. |
| `actor_directory` | *(async)* `(db, *, offset = 0, limit = 100, q = None, team_id = None) -> ActorDirectory` | — | — |
| `list_teams` | *(async)* `(db) -> list[OperatingTeamResponse]` | — | — |
| `_roster` | *(async)* `(db, team_id, *, lock = False)` | — | — |
| `_sets` | `(items)` | — | — |
| `resolve_project_team` | *(async)* `(db, project_id, *, lock = False) -> EffectiveTeam` | — | — |
| `_protect_work` | *(async)* `(db, projects, items)` | — | Never detach a running, queued or assigned task from its required identity. |
| `require_scope` | *(async)* `(db, team_id, *, initiative_id = None, projects = None, explicit = False)` | — | Validate a proposed initiative team or project override and its affected work. |
| `protect_roster` | *(async)* `(db, team_id, items, *, archived = False)` | — | — |
| `transition_report` | *(async)* `(db) -> TeamTransitionReport` | — | — |
| `profile_referenced` | *(async)* `(db, profile_id)` | — | — |
| `require_capacity_profile` | *(async)* `(db, iteration_id, profile_id, agent_id = None)` | — | A row is capacity for a profile. An optional actor is a checked intent only. |
| `require_assignee` | *(async)* `(db, project_id, assignee_id)` | — | — |
| `clear_planned_choice` | `(task)` | — | — |

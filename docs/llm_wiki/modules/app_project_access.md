# project_access Module

**Path:** `backend/app/project_access.py`

## Description

Tell an agent without a project role why it sees nothing, and say which agents have none.

On a managed workspace an agent reads only the projects its principal holds a role
in, so after a workspace switches from trusted-local to managed sign-in every agent
key sees nothing until its principal is given one. The server reports this, on the
agent's identity and team status reads, on each REST response and on its refusals,
and names the next step; it never grants a role by itself.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.config` | `get_settings` |
| `app.models.identity` | `Principal`, `ProjectMembership`, `WorkspaceMembership` |
| `app.refusal_next_steps` | `with_next_step` |
| `app.schemas.project_access` | `ProjectAccessNotice` |
| `json` | `json` |
| `sqlalchemy` | `select` |
| `starlette.types` | `ASGIApp`, `Message`, `Receive`, `Scope`, `Send` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/project_access.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/app_project_access.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (5) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ProjectAccessNoticeMiddleware](../entities/ProjectAccessNoticeMiddleware.md) | 74 | — | Mark each REST response to an agent without a project role, and explain its refusals. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `project_access_notice` | `(authority)` | — | The notice for an agent without a project role, with its next step; None for every other caller. |
| `db_project_access_notice` | `(db)` | — | The notice for the authority a database session acts under. |
| `with_access_notice` | `(status, authority)` | — | A team status read with the caller's notice, when it has one. |
| `actor_project_access` | *(async)* `(db, actor_ids)` | — | Whether each agent actor's principal reads any project, by actor id. |

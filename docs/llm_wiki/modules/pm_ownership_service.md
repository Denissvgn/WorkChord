# pm_ownership_service Module

**Path:** `backend/app/services/pm_ownership_service.py`

## Description

Project ownership for bound PM actors and the shared REST/MCP write gate.

## Imports

| Source | Symbols |
|--------|---------|
| `app.agent_contract` | `AGENT_TEAM_MULTI_PM_FEATURE` |
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.commands` | `lock_planning` |
| `app.models.agent` | `AgentActor`, `AgentTaskAssignment`, `AgentTeamTopology`, `AgentTeamTopologyMember` |
| `app.models.identity` | `CommandAudit` |
| `app.models.pm` | `PMProjectOwner` |
| `app.models.project` | `Project` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.schemas.agent_team_setup` | `load_stored_agent_team_master` |
| `app.schemas.pm` | `PMProjectOwnerRead` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.identity_service` | `IdentityService`, `IdentityService` |
| `app.services.pm_harness_service` | `PMHarnessService` |
| `app.utils.not_found` | `NotFoundError` |
| `dataclasses` | `dataclass`, `replace` |
| `json` | `json` |
| `secrets` | `secrets` |
| `sqlalchemy` | `select` |
| `sqlalchemy.exc` | `OperationalError` |
| `sqlalchemy.orm` | `selectinload` |
| `sqlite3` | `SQLITE_BUSY` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/pm_ownership_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/pm_ownership_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (8) |
| Outbound | `backend` (14) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PMOwnership](../entities/PMOwnership.md) | 25 | — | — |
| [PMOwnershipService](../entities/PMOwnershipService.md) | 149 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `lock_pm_team` | *(async)* `(db, *, actor_id = None, topology_key = None, exclusive = False)` | — | Reserve team ownership before taking a PM actor lock or accessing project state. |
| `project_ownership` | *(async)* `(db, topology) -> PMOwnership` | — | — |
| `begin_pm_command` | *(async)* `(db, authority, raw_key)` | — | Authorize the request before it can enter any PM mutation or see its receipts. |
| `assignment_pm_at_issue` | *(async)* `(db, assignment: AgentTaskAssignment, project_id, team)` | — | Resolve the authorized PM without making old work depend on a new owner. |

# task_timeline_service Module

**Path:** `backend/app/services/task_timeline_service.py`

## Description

Merged history is read in bounded per-source queries and sorted by timestamp, source and stable record ID. Opaque task-bound cursors are validated and every request rechecks task visibility. Run-event actor provenance comes from the owning run. The compatible timeline preserves chronological output and explicitly rejects overflow.
Agent-authored items carry the actor's display name, looked up once per page, so task Activity names the agent that reported progress or a blocker.

Bounded, permission-scoped keyset reads of the merged task timeline.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `internal_authority` |
| `app.models.agent` | `AgentActor`, `AgentRun`, `AgentRunEvent`, `TaskEvent` |
| `app.models.identity` | `Principal` |
| `app.models.task` | `Task` |
| `app.models.task_status_log` | `TaskStatusLog` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.services.agent_service` | `AgentService` |
| `app.services.delivery_time_service` | `STAGES_RECORDED` |
| `app.utils.time` | `as_utc` |
| `base64` | `base64` |
| `datetime` | `datetime` |
| `json` | `json` |
| `sqlalchemy` | `and_`, `or_`, `select` |
| `sqlalchemy.orm` | `selectinload` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/task_timeline_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/task_timeline_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (5) |
| Outbound | `backend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [TaskTimelineService](../entities/TaskTimelineService.md) | 17 | — | — |

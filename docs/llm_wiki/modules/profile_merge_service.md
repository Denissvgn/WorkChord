# profile_merge_service Module

**Path:** `backend/app/services/profile_merge_service.py`

## Description

Merge a duplicate profile into another one: a preview of everything that moves, then an apply.

The merge is an operator action. Its preview lists every conflict it finds, every capacity
row, agent actor and task that moves, and the iteration revisions it was read at, together
with a digest of all of it. The apply takes shared planning, the profiles, the affected
iterations and the moving actors under lock, reads everything again and applies only when
the digest is unchanged and no blocking conflict remains.

The merged profile is never deleted: it stays as a tombstone that points to the surviving
profile, so every reference to it (history, events, sessions, links) still resolves. It takes
no new work or links afterwards.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `AuthorityError`, `internal_authority` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `lock_backlog_project`, `lock_iterations`, `lock_planning` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentTaskAssignment` |
| `app.models.capacity` | `ProfileAbsence`, `ProfileAvailability` |
| `app.models.identity` | `CommandAudit`, `PrincipalProfileLink` |
| `app.models.iteration` | `Iteration` |
| `app.models.project` | `Initiative`, `Project` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberCapacityAdjustment`, `TeamMemberProfile`, `TeamMemberProfileSkill`, `Vacation` |
| `app.schemas.team` | `TeamMemberProfileMerge`, `TeamMemberProfileMergePreview` |
| `app.services.execution_planning_window` | `LIVE_ASSIGNMENT_STATES` |
| `app.services.operating_teams` | `profile_referenced` |
| `app.services.snapshot_service` | `SnapshotService` |
| `app.services.supplier_quota_service` | `lock_actors` |
| `app.services.task_service` | `TaskService` |
| `app.utils.time` | `utc_now` |
| `dataclasses` | `dataclass`, `field` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `sqlalchemy` | `func`, `select` |
| `typing` | `Any` |
| `uuid` | `uuid4` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/profile_merge_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/profile_merge_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (10) |
| Outbound | `backend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 26 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ProfileMergeRefused](../entities/ProfileMergeRefused.md) | 52 | `PlanningConflict` | A refused merge, or a write to a merged profile, with the facts the caller can act on. |
| [MergeFacts](../entities/MergeFacts.md) | 82 | — | What a merge of ``source`` into ``survivor`` would move, read in one transaction. |
| [ProfileMergeService](../entities/ProfileMergeService.md) | 109 | — | Preview and apply the merge of one profile into another. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `refuse_merged_profile` | `(profile: TeamMemberProfile \| None) -> None` | — | Refuse new work or a new link on a merged profile; name the profile that replaced it. |
| `_calendar_key` | `(setting: ProfileAvailability \| None) -> tuple[int \| None, tuple[int, ...]]` | — | — |
| `preview_digest` | `(preview: dict[str, Any]) -> str` | — | A digest of everything the preview lists except the revisions, which the apply checks apart. |

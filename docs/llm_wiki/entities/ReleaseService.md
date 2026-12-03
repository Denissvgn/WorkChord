# ReleaseService

**Location:** `backend/app/services/release_service.py:63`
**Kind:** Class
**Bases:** —
**Module:** [release_service](../modules/release_service.md)

## Description

Service for release CRUD and task link validation.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db: AsyncSession)` | — | — |
| `_enum_value` | `(value)` | — | Normalize Pydantic enum values before assigning to string columns. |
| `_release_options` | `() -> tuple` | — | Return release relationship loading options used by responses. |
| `_is_shipped` | `(release: Release) -> bool` | — | Return whether a release is currently in shipped state. |
| `_release_shipped_idempotency_key` | `(release_id: int, task_id: int) -> str` | — | Build the stable idempotency key for one release/task shipped signal. |
| `_event_exists` | *(async)* `(idempotency_key: str) -> bool` | — | Return whether a task event idempotency key has already been recorded. |
| `_release_shipped_payload` | `(release: Release, source: Optional[dict] = None) -> dict` | — | Build the task timeline payload for a shipped release. |
| `_emit_release_shipped_events` | *(async)* `(release: Release, *, actor_type: str = 'user', source: Optional[dict] = None) -> None` | — | Emit missing shipped events for linked release tasks. |
| `_project_exists` | *(async)* `(project_id: int) -> bool` | — | Return whether a project exists. |
| `metric_task_ids` | *(async)* `(release, tasks = None)` | — | The release's tasks and every task below them: the scope its metrics count. |
| `_attach_work_metrics` | *(async)* `(release, tasks = None)` | — | — |
| `get_by_id` | *(async)* `(release_id: int) -> Optional[Release]` | — | Get a release with linked tasks loaded. |
| `list_for_project` | *(async)* `(project_id: int) -> Optional[Sequence[Release]]` | — | List releases for a project in project-release order. |
| `_validate_task_ids` | *(async)* `(project_id: int, task_ids: Sequence[int]) -> list[Task]` | — | Validate that all task IDs exist once and belong to the release project. |
| `create_for_project` | *(async)* `(project_id: int, data: ReleaseCreateRequest) -> Optional[Release]` | — | Create a release for a project. |
| `_emit_update_events` | *(async)* `(release: Release, old_status: str, changes: dict[str, Any], extra: Optional[dict[str, Any]] = None) -> None` | — | Emit release.updated, and release.shipped when the release just became shipped. |
| `update` | *(async)* `(release_id: int, data: ReleaseUpdateRequest) -> Optional[Release]` | — | Apply a partial release update. |
| `_authority` | `()` | — | — |
| `_recorded_by` | `() -> dict[str, Any]` | — | Who records a history entry, from the request or tool authority. |
| `_may_manage` | `(project_id: int) -> bool` | — | — |
| `_version_matches` | *(async)* `(project_id: int, version: Optional[str]) -> list[Release]` | — | Every release in the project whose version has the same comparison key. |
| `find_eligible_by_version` | *(async)* `(project_id: int, version: str) -> Optional[Release]` | — | The one eligible release for a project and version, for automation. |
| `_hidden_linked_projects` | *(async)* `(release: Release) -> list[Optional[int]]` | — | The projects of linked tasks the caller cannot read, without naming the tasks. |
| `_refuse_duplicate_eligible_version` | *(async)* `(project_id: int, version: Optional[str], status: Optional[str], *, archived: bool, exclude_release_id: Optional[int] = None) -> None` | — | Refuse a write that would leave two eligible releases with one version in a project. |
| `_lock_projects` | *(async)* `(project_ids) -> set[int]` | — | Lock project rows in ID order, the one order every release writer uses. |
| `_assess_move` | *(async)* `(release: Release, data: ReleaseMoveRequest) -> dict[str, Any]` | — | Every reason the move would be refused, computed without changing anything. |
| `check_move` | *(async)* `(release_id: int, data: ReleaseMoveRequest) -> Optional[dict[str, Any]]` | — | Report whether and why a move would be refused, so it can be resolved before any change. |
| `_lock_release` | *(async)* `(release_id: int) -> Optional[Release]` | — | Reload one release under a row lock so concurrent moves and archives serialize. |
| `record_github_publication` | *(async)* `(release_id: int, project_id: int, *, published_at: datetime, release_url: str, source: dict[str, Any], versions: Sequence[str] = ()) -> Optional[ReleasePublicationResult]` | — | Ship a release because its GitHub release was published, once. |
| `_release_event_data` | `(release: Release, changes: dict[str, Any]) -> dict[str, Any]` | — | — |
| `_finish` | *(async)* `(release: Release, changes: dict[str, Any], commit: bool, **extra: Any) -> None` | — | — |
| `move` | *(async)* `(release_id: int, data: ReleaseMoveRequest, *, commit: bool = True) -> Optional[Release]` | — | Move a release to another project, keeping its ID, dates, notes, links and history. |
| `archive` | *(async)* `(release_id: int, data: ReleaseArchiveRequest, *, commit: bool = True) -> Optional[Release]` | — | Archive a historical release with provenance; its status, links and history stay. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseService (backend/app/services/release_service.py)"]
    n1["_release_command (backend/app/mcp_agent_tools.py)"]
    n2["check_release_move (backend/app/mcp_agent_tools.py)"]
    n3["find_release_by_version (backend/app/mcp_agent_tools.py)"]
    n4["get_release (backend/app/mcp_agent_tools.py)"]
    n5["list_releases_for_project (backend/app/mcp_agent_tools.py)"]
    n6["archive_release (backend/app/routers/projects.py)"]
    n7["check_release_move (backend/app/routers/projects.py)"]
    n8["create_project_release (backend/app/routers/projects.py)"]
    n9["get_project_release_by_version (backend/app/routers/projects.py)"]
    n10["get_release (backend/app/routers/projects.py)"]
    n11["get_release_service (backend/app/routers/projects.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    click n0 "../modules/release_service.md"
    click n1 "../modules/mcp_agent_tools.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/mcp_agent_tools.md"
    click n5 "../modules/mcp_agent_tools.md"
    click n6 "../modules/projects.md"
    click n7 "../modules/projects.md"
    click n8 "../modules/projects.md"
    click n9 "../modules/projects.md"
    click n10 "../modules/projects.md"
    click n11 "../modules/projects.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [release_service](../modules/release_service.md) | 33 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_release_command` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `_release_command` | type_reference | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `check_release_move` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `find_release_by_version` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `get_release` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `list_releases_for_project` | call | [mcp_agent_tools](../modules/mcp_agent_tools.md) | 1 |
| `archive_release` | type_reference | [projects](../modules/projects.md) | — |
| `check_release_move` | type_reference | [projects](../modules/projects.md) | — |
| `create_project_release` | type_reference | [projects](../modules/projects.md) | — |
| `get_project_release_by_version` | type_reference | [projects](../modules/projects.md) | — |
| `get_release` | type_reference | [projects](../modules/projects.md) | — |
| `get_release_service` | call | [projects](../modules/projects.md) | 1 |

> References: showing 12 of 35 logical references; 23 omitted by the 12-row generated summary limit.

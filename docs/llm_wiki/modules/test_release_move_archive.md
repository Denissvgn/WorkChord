# test_release_move_archive Module

**Path:** `backend/tests/test_release_move_archive.py`

## Description

A release moves between projects as one record, duplicates are archived with provenance,
and automation selects exactly one eligible release by project and version.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_agent_tools` |
| `app.authority` | `Authority` |
| `app.main` | `app` |
| `app.mcp_server` | `_structured_tool_error`, `mcp` |
| `app.models.agent` | `AgentActor`, `TaskEvent` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal` |
| `app.models.outbound_webhook` | `OutboundWebhookEvent` |
| `app.models.project` | `Project` |
| `app.models.release` | `Release`, `ReleaseHistoryEntry`, `release_tasks` |
| `app.models.task` | `Task` |
| `app.schemas.release` | `ReleaseMoveRequest` |
| `app.services.release_service` | `ReleaseRefusal`, `ReleaseService` |
| `app.utils.time` | `utc_now` |
| `datetime` | `date`, `datetime`, `timezone` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.support.authority` | `as_authority`, `http_authority_override` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_release_move_archive.py"]
    n1 --> n0
    click n1 "../modules/test_release_move_archive.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (16) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_client` | `(**headers)` | — | — |
| `_release` | *(async)* `(db, project_id, *, name = 'Atlas 3.2.0', version = '3.2.0', status = 'building', task_ids = ())` | — | — |
| `_snapshot` | *(async)* `(factory, release_id)` | — | Everything a refused move must leave as it was. |
| `_ids` | *(async)* `(client, project_id)` | — | — |
| `test_a_move_keeps_the_release_id_dates_notes_links_and_history` | *(async)* `(delivery_store)` | — | — |
| `test_incompatible_links_are_refused_until_resolved_deliberately` | *(async)* `(delivery_store)` | — | — |
| `test_an_active_version_conflict_is_refused_and_an_archived_or_canceled_one_is_not` | *(async)* `(delivery_store)` | — | — |
| `test_a_move_needs_management_in_both_projects` | *(async)* `(delivery_store)` | `@pytest.mark.usefixtures('http_authority_override')` | — |
| `test_the_service_refuses_a_move_without_authority_in_the_old_project` | *(async)* `(delivery_store)` | — | — |
| `test_duplicate_releases_archive_with_provenance_and_automation_selects_one` | *(async)* `(delivery_store)` | — | The pair recreated in two projects: the canceled original and the live replacement. |
| `test_mcp_moves_archives_and_looks_up_releases_once_per_key` | *(async)* `(delivery_store)` | — | — |
| `test_every_writer_keeps_one_eligible_release_per_version` | *(async)* `(delivery_store)` | — | Create, version edits and un-canceling are held to the same rule as a move. |
| `test_an_archived_release_is_not_edited_and_links_follow_the_current_project` | *(async)* `(delivery_store)` | — | — |
| `test_a_move_check_counts_linked_tasks_the_caller_cannot_read` | *(async)* `(delivery_store)` | — | — |
| `test_a_move_tells_webhook_subscribers_which_project_the_release_left` | *(async)* `(delivery_store)` | — | — |

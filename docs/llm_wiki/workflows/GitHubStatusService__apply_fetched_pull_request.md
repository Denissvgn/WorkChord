# GitHubStatusService__apply_fetched_pull_request

**Entry point:** `github_status_service.GitHubStatusService._apply_fetched_pull_request`
**Modules involved:** [authority](../modules/authority.md), [external_link_service](../modules/external_link_service.md), [github_status_service](../modules/github_status_service.md), [task_context_revision_service](../modules/task_context_revision_service.md)

> Save a fetched observation: reserve the task context, lock the link, then write.

A batch supplies the task whose context it already reserved.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_context_revision_service.lock_task_context`
2. `authority.require_project`
3. `external_link_service.ExternalLinkValidationError`
4. `external_link_service.current_link_observation`

## Touches

- [authority](../modules/authority.md)
- [external_link_service](../modules/external_link_service.md)
- [github_status_service](../modules/github_status_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `github_status_service.GitHubStatusService._apply_fetched_pull_request`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

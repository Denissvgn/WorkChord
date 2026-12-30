# GitHubStatusService__record_fetched

**Entry point:** `github_status_service.GitHubStatusService._record_fetched`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [delivery_time_service](../modules/delivery_time_service.md), [external_link_service](../modules/external_link_service.md), [github_status_service](../modules/github_status_service.md), [task_context_revision_service](../modules/task_context_revision_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.command_transaction`
2. `task_context_revision_service.lock_task_context`
3. `app_authority.require_project`
4. `external_link_service.ExternalLinkValidationError`
5. `external_link_service.current_link_observation`
6. `task_context_revision_service.reserve_task_context_revision`
7. `delivery_time_service.DeliveryTimeService.record_github`
8. `delivery_time_service.DeliveryTimeService`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [delivery_time_service](../modules/delivery_time_service.md)
- [external_link_service](../modules/external_link_service.md)
- [github_status_service](../modules/github_status_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `github_status_service.GitHubStatusService._record_fetched`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

# ExternalLinkService_update

**Entry point:** `external_link_service.ExternalLinkService.update`
**Modules involved:** [external_link_service](../modules/external_link_service.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [schemas_external_link](../modules/schemas_external_link.md), [task_context_revision_service](../modules/task_context_revision_service.md)

> Apply a partial external link update.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_context_revision_service.lock_task_context`
2. `schemas_external_link.normalize_link_url`
3. `task_context_revision_service.reserve_task_context_revision`
4. `outbound_webhook_service.emit_outbound_webhook_event`

## Touches

- [external_link_service](../modules/external_link_service.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [schemas_external_link](../modules/schemas_external_link.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `external_link_service.ExternalLinkService.update`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

When a task link still selects the same pull request, editing user metadata preserves that pull request’s observed status, target branch, timestamps and merge evidence. Selecting a different pull request clears the former observations. A key derived from the former GitHub artifact follows the new artifact when the edit omits that key or repeats it.

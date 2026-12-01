# ExternalLinkService_update

**Entry point:** `external_link_service.ExternalLinkService.update`
**Modules involved:** [commands](../modules/commands.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [schemas_external_link](../modules/schemas_external_link.md), [task_context_revision_service](../modules/task_context_revision_service.md)

> Apply a partial external link update.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `schemas_external_link.normalize_link_url`
2. `task_context_revision_service.reserve_task_context_revision`
3. `github_links.pull_request_key`
4. `github_links.pull_request_key`
5. `outbound_webhook_service.emit_outbound_webhook_event`
6. `commands.commit_or_flush`

## Touches

- [commands](../modules/commands.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [schemas_external_link](../modules/schemas_external_link.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `external_link_service.ExternalLinkService.update`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

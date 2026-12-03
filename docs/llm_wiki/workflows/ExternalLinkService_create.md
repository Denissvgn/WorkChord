# ExternalLinkService_create

**Entry point:** `external_link_service.ExternalLinkService.create`
**Modules involved:** [commands](../modules/commands.md), [external_link_service](../modules/external_link_service.md), [models_external_link](../modules/models_external_link.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [task_context_revision_service](../modules/task_context_revision_service.md)

> Create a generic external link.

An agdash session link with an external key is created once per entity:
repeating it returns the existing link, so a retried publish never adds
duplicates. ``preserve_acceptance`` is passed to the task revision; only
linking delivery evidence for the accepted work may set it.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_context_revision_service.reserve_task_context_revision`
2. `models_external_link.ExternalLink`
3. `outbound_webhook_service.emit_outbound_webhook_event`
4. `commands.commit_or_flush`

## Touches

- [commands](../modules/commands.md)
- [external_link_service](../modules/external_link_service.md)
- [models_external_link](../modules/models_external_link.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `external_link_service.ExternalLinkService.create`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

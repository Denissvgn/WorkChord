# ExternalLinkService_create_task_github_link

**Entry point:** `external_link_service.ExternalLinkService.create_task_github_link`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [external_link_service](../modules/external_link_service.md), [schemas_external_link](../modules/schemas_external_link.md), [task_context_revision_service](../modules/task_context_revision_service.md)

> Parse and create a manual GitHub link for a task.

Linking the pull request that a closed task's accepted evidence names is
delivery evidence, not a change to the accepted work, so its acceptance
stays current. Its head is compared with the reviewed commit when GitHub
is first read for it; any other link leaves acceptance stale.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_context_revision_service.lock_task_context`
2. `app_authority.require_project`
3. `schemas_external_link.TaskExternalLinkCreate`
4. `commands.commit_or_flush`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [external_link_service](../modules/external_link_service.md)
- [schemas_external_link](../modules/schemas_external_link.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `external_link_service.ExternalLinkService.create_task_github_link`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

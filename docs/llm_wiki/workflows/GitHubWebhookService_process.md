# GitHubWebhookService_process

**Entry point:** `github_webhook_service.GitHubWebhookService.process`
**Modules involved:** [commands](../modules/commands.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [github_webhook_service](../modules/github_webhook_service.md), [language_service](../modules/language_service.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [schemas_github](../modules/schemas_github.md), [task_context_revision_service](../modules/task_context_revision_service.md)

> Process one verified GitHub webhook payload.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `schemas_github.GitHubWebhookResponse`
2. `schemas_github.GitHubWebhookResponse`
3. `schemas_github.GitHubWebhookResponse`
4. `language_service.resolve_runtime_ui_language`
5. `commands.lock_planning`
6. `schemas_github.GitHubWebhookResponse`
7. `outbound_webhook_service.emit_outbound_webhook_event`
8. `commands.commit_or_flush`
9. `schemas_github.GitHubWebhookResponse`
10. `task_context_revision_service.lock_task_context`
11. `github_links.pull_request_key`
12. `external_link_service.current_link_observation`
13. `outbound_webhook_service.emit_outbound_webhook_event`
14. `schemas_github.GitHubWebhookResponse`

## Touches

- [commands](../modules/commands.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_webhook_service](../modules/github_webhook_service.md)
- [language_service](../modules/language_service.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [schemas_github](../modules/schemas_github.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `github_webhook_service.GitHubWebhookService.process`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

The webhook matches task links by the pull request identity parsed from their stored GitHub URLs. A merge delivery checks every matching link, then evaluates merge rules once per task that received a fresh observation, after recording all fresh observations for the delivery.

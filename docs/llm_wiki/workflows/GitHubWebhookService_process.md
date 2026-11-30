# GitHubWebhookService_process

**Entry point:** `github_webhook_service.GitHubWebhookService.process`
**Modules involved:** [commands](../modules/commands.md), [github_links](../modules/github_links.md), [github_webhook_service](../modules/github_webhook_service.md), [language_service](../modules/language_service.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [schemas_github](../modules/schemas_github.md), [task_context_revision_service](../modules/task_context_revision_service.md)

> Process one verified GitHub webhook payload.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `schemas_github.GitHubWebhookResponse`
2. `schemas_github.GitHubWebhookResponse`
3. `schemas_github.GitHubWebhookResponse`
4. `language_service.resolve_runtime_ui_language`
5. `schemas_github.GitHubWebhookResponse`
6. `outbound_webhook_service.emit_outbound_webhook_event`
7. `commands.commit_or_flush`
8. `schemas_github.GitHubWebhookResponse`
9. `commands.lock_planning`
10. `task_context_revision_service.lock_task_context`
11. `github_links.pull_request_key`
12. `schemas_github.GitHubWebhookResponse`

## Touches

- [commands](../modules/commands.md)
- [github_links](../modules/github_links.md)
- [github_webhook_service](../modules/github_webhook_service.md)
- [language_service](../modules/language_service.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [schemas_github](../modules/schemas_github.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `github_webhook_service.GitHubWebhookService.process`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

A merged pull request delivery processes every matching GitHub task link in one transaction. The service matches links by the pull request identity parsed from their URLs, including links with a URL suffix and no stored external key. It records current merge evidence per link and evaluates each task against its own project's rules. Automatic resolution requires merge evidence for every pull request linked to that task on the rule's target branch.

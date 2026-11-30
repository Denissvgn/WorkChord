# GitHubStatusAutomationService_apply_merge_rules

**Entry point:** `github_status_automation_service.GitHubStatusAutomationService.apply_merge_rules`
**Modules involved:** [github_links](../modules/github_links.md), [github_reconciliation_service](../modules/github_reconciliation_service.md), [github_status_automation_service](../modules/github_status_automation_service.md), [identity_service](../modules/identity_service.md), [language_service](../modules/language_service.md), [schemas_github](../modules/schemas_github.md), [services_work_metrics](../modules/services_work_metrics.md), [task_context_revision_service](../modules/task_context_revision_service.md)

> Apply a matching project rule to the task's complete set of recorded PR merges.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_context_revision_service.lock_task_context`
2. `github_reconciliation_service.GitHubReconciliationService._pull_links`
3. `github_reconciliation_service.GitHubReconciliationService`
4. `language_service.resolve_runtime_ui_language`
5. `github_links.pull_request_key`
6. `github_reconciliation_service.pull_merge_matches`
7. `github_reconciliation_service.pull_state`
8. `schemas_github.GitHubStatusAutomationResult`
9. `services_work_metrics.effective_work_flags`
10. `identity_service.bind_verified_system`
11. `schemas_github.GitHubStatusAutomationResult`

## Touches

- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_automation_service](../modules/github_status_automation_service.md)
- [identity_service](../modules/identity_service.md)
- [language_service](../modules/language_service.md)
- [schemas_github](../modules/schemas_github.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `github_status_automation_service.GitHubStatusAutomationService.apply_merge_rules`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

An enabled project rule can move an Active leaf task to Implemented when every linked GitHub pull request is marked merged and has provider-recorded evidence matching its current identity, the exact target branch, and a merge commit. Canceled, blocked, deferred, or claimed tasks and tasks with a running agent execution are ineligible. Acceptance remains with the independent reviewer. Each set of merges can trigger the transition only once per task, including after reopening.

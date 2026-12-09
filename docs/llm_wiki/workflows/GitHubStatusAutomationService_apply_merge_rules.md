# GitHubStatusAutomationService_apply_merge_rules

**Entry point:** `github_status_automation_service.GitHubStatusAutomationService.apply_merge_rules`
**Modules involved:** [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [github_reconciliation_service](../modules/github_reconciliation_service.md), [github_status_automation_service](../modules/github_status_automation_service.md), [identity_service](../modules/identity_service.md), [language_service](../modules/language_service.md), [merge_approval_service](../modules/merge_approval_service.md), [schemas_github](../modules/schemas_github.md), [services_work_metrics](../modules/services_work_metrics.md), [task_context_revision_service](../modules/task_context_revision_service.md)

> Apply a matching project rule to the task's complete set of recorded PR merges.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_context_revision_service.lock_task_context`
2. `merge_approval_service.close_on_verified_merge`
3. `github_reconciliation_service.GitHubReconciliationService._pull_links`
4. `github_reconciliation_service.GitHubReconciliationService`
5. `github_links.pull_request_key`
6. `github_reconciliation_service.pull_state`
7. `external_link_service.current_link_observation`
8. `language_service.resolve_runtime_ui_language`
9. `github_reconciliation_service.pull_merge_matches`
10. `schemas_github.GitHubStatusAutomationResult`
11. `services_work_metrics.effective_work_flags`
12. `identity_service.bind_verified_system`
13. `schemas_github.GitHubStatusAutomationResult`

## Touches

- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_automation_service](../modules/github_status_automation_service.md)
- [identity_service](../modules/identity_service.md)
- [language_service](../modules/language_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [schemas_github](../modules/schemas_github.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)

## Behavior

This workflow starts at `github_status_automation_service.GitHubStatusAutomationService.apply_merge_rules`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

An enabled rule for the task’s project can move an Active leaf task to Implemented only when every linked pull request has a recorded merge commit on the exact configured branch. Canceled, blocked, deferred, or claimed tasks and tasks with a running agent run are ineligible. Replaying the same set of merges leaves reopened work Active.

An enabled rule for the task’s project can move an Active task to Implemented when every linked pull request has a recorded merge commit for that pull request into the rule’s exact target branch. The rule skips canceled, blocked, deferred, summary, and claimed tasks, as well as tasks with a running agent. Replaying the same set of merges cannot move a reopened task back to Implemented. Acceptance remains a separate review decision.

When multiple links point to the same pull request, the rule skips the transition unless all of them record the same merge commit on the target branch.

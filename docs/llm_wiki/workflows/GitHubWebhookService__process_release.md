# GitHubWebhookService__process_release

**Entry point:** `github_webhook_service.GitHubWebhookService._process_release`
**Modules involved:** [github_webhook_service](../modules/github_webhook_service.md), [project_github_repository_service](../modules/project_github_repository_service.md), [release_service](../modules/release_service.md), [schemas_github](../modules/schemas_github.md)

> Ship the WorkChord release a published GitHub release stands for.

Only a published full release of a repository mapped to a project, whose
tag names exactly one eligible release, ships anything. Every other
outcome is a 200 that names why in ``ignored_reason``.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `project_github_repository_service.ProjectGitHubRepositoryService.projects_for_repository`
2. `project_github_repository_service.ProjectGitHubRepositoryService`
3. `release_service.ReleaseService.record_github_publication`
4. `release_service.ReleaseService`
5. `schemas_github.GitHubWebhookResponse`

## Touches

- [github_webhook_service](../modules/github_webhook_service.md)
- [project_github_repository_service](../modules/project_github_repository_service.md)
- [release_service](../modules/release_service.md)
- [schemas_github](../modules/schemas_github.md)

## Behavior

This workflow starts at `github_webhook_service.GitHubWebhookService._process_release`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

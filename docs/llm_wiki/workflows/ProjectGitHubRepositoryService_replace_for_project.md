# ProjectGitHubRepositoryService_replace_for_project

**Entry point:** `project_github_repository_service.ProjectGitHubRepositoryService.replace_for_project`
**Modules involved:** [app_authority](../modules/app_authority.md), [models_github](../modules/models_github.md), [project_github_repository_service](../modules/project_github_repository_service.md), [release_service](../modules/release_service.md)

> Make the given repositories the project's complete set.

Changing the mapping needs project management permission, and adding a repository needs operator permission. A repository
mapped to another project is refused: one repository ships releases of
one project only.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `release_service.ReleaseRefusal`
3. `app_authority.internal_authority`
4. `release_service.ReleaseRefusal`
5. `app_authority.AuthorityError`
6. `models_github.ProjectGitHubRepository`
7. `release_service.ReleaseRefusal`

## Touches

- [app_authority](../modules/app_authority.md)
- [models_github](../modules/models_github.md)
- [project_github_repository_service](../modules/project_github_repository_service.md)
- [release_service](../modules/release_service.md)

## Behavior

This workflow starts at `project_github_repository_service.ProjectGitHubRepositoryService.replace_for_project`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

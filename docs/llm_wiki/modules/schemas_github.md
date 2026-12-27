# github Module

**Path:** `backend/app/schemas/github.py`

## Description

GitHub integration schemas.

## Imports

| Source | Symbols |
|--------|---------|
| `app.utils.github_links` | `normalize_target_branch` |
| `datetime` | `datetime` |
| `pydantic` | `AfterValidator`, `BaseModel`, `ConfigDict`, `Field` |
| `typing` | `Annotated`, `Any`, `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_agent_tools.py"]
    n1["backend/app/routers/github.py"]
    n2["backend/app/routers/task_domain.py"]
    n3["backend/app/schemas/__init__.py"]
    n4["backend/app/schemas/github.py"]
    n5["backend/app/services/github_status_automation_service.py"]
    n6["backend/app/services/github_webhook_service.py"]
    n7["backend/app/utils/github_links.py"]
    n8["backend/tests/database/test_github_closure_concurrency.py"]
    n9["backend/tests/test_github_reconciliation.py"]
    n10["backend/tests/test_own_work_history.py"]
    n0 --> n2
    n0 --> n4
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n4
    n3 --> n4
    n4 --> n7
    n5 --> n4
    n5 --> n7
    n6 --> n4
    n6 --> n5
    n6 --> n7
    n8 --> n4
    n8 --> n5
    n8 --> n9
    n9 --> n1
    n9 --> n4
    n9 --> n5
    n9 --> n6
    n9 --> n7
    n10 --> n4
    n10 --> n5
    click n0 "../modules/mcp_agent_tools.md"
    click n1 "../modules/routers_github.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/schemas___init__.md"
    click n4 "../modules/schemas_github.md"
    click n5 "../modules/github_status_automation_service.md"
    click n6 "../modules/github_webhook_service.md"
    click n7 "../modules/github_links.md"
    click n8 "../modules/test_github_closure_concurrency.md"
    click n9 "../modules/test_github_reconciliation.md"
    click n10 "../modules/test_own_work_history.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [routers_github](../modules/routers_github.md) |
| Inbound | [routers_task_domain](../modules/routers_task_domain.md) |
| Inbound | [schemas___init__](../modules/schemas___init__.md) |
| Inbound | [github_status_automation_service](../modules/github_status_automation_service.md) |
| Inbound | [github_webhook_service](../modules/github_webhook_service.md) |
| Inbound | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) |
| Inbound | [test_github_reconciliation](../modules/test_github_reconciliation.md) |
| Inbound | [test_own_work_history](../modules/test_own_work_history.md) |
| Outbound | [github_links](../modules/github_links.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [GitHubAutomationEventType](../entities/schemas_github_GitHubAutomationEventType.md) | Type alias | 9 | `Literal['github_pr_opened', 'github_pr_reopened', 'github_pr_ready_for_review', 'github_pr_synchronize', 'github_pr_closed', 'github_pr_merged']` | — |
| [GitHubAutomationFromStatus](../entities/GitHubAutomationFromStatus.md) | Type alias | 17 | `Literal['planned', 'active', 'resolved', 'closed']` | — |
| [GitHubAutomationTargetStatus](../entities/schemas_github_GitHubAutomationTargetStatus.md) | Type alias | 19 | `Literal['active', 'resolved']` | — |
| [GitHubAutomationStoredTargetStatus](../entities/GitHubAutomationStoredTargetStatus.md) | Type alias | 21 | `Literal['active', 'resolved', 'closed']` | — |
| [GitHubAutomationOutcome](../entities/schemas_github_GitHubAutomationOutcome.md) | Type alias | 22 | `Literal['applied', 'skipped', 'failed']` | — |
| [TargetBranch](../entities/TargetBranch.md) | Type alias | 23 | `Annotated[str, AfterValidator(normalize_target_branch), Field(min_length=1, max_length=255)]` | — |
| [GitHubStatusAutomationRuleBase](../entities/GitHubStatusAutomationRuleBase.md) | Pydantic model | 26 | `BaseModel` | Shared GitHub status automation rule fields. |
| [GitHubStatusAutomationRuleCreate](../entities/schemas_github_GitHubStatusAutomationRuleCreate.md) | Pydantic model | 41 | `GitHubStatusAutomationRuleBase` | Create a GitHub status automation rule. |
| [GitHubStatusAutomationRuleUpdate](../entities/schemas_github_GitHubStatusAutomationRuleUpdate.md) | Pydantic model | 45 | `BaseModel` | Update a GitHub status automation rule. |
| [GitHubStatusAutomationRuleResponse](../entities/GitHubStatusAutomationRuleResponse.md) | Pydantic model | 60 | `GitHubStatusAutomationRuleBase` | Response for one GitHub status automation rule. |
| [GitHubStatusAutomationResult](../entities/schemas_github_GitHubStatusAutomationResult.md) | Pydantic model | 72 | `BaseModel` | Result of applying one GitHub status automation rule. |
| [GitHubWebhookResponse](../entities/GitHubWebhookResponse.md) | Pydantic model | 83 | `BaseModel` | Response returned after receiving a GitHub webhook delivery. |
| [GitHubSubmissionReview](../entities/GitHubSubmissionReview.md) | Pydantic model | 103 | `BaseModel` | One review assignment bound to a submitted commit. |
| [GitHubPullSubmission](../entities/schemas_github_GitHubPullSubmission.md) | Pydantic model | 111 | `BaseModel` | One run's submitted commit for a pull request, with the review that saw it. |
| [GitHubPullChecks](../entities/GitHubPullChecks.md) | Pydantic model | 122 | `BaseModel` | Checks GitHub reported for the observed head commit. |
| [GitHubPullReview](../entities/GitHubPullReview.md) | Pydantic model | 131 | `BaseModel` | The WorkChord review state of the task, decided only by the independent reviewer. |
| [GitHubPullReconciliation](../entities/schemas_github_GitHubPullReconciliation.md) | Pydantic model | 138 | `BaseModel` | A linked pull request compared with what the task submitted. |
| [GitHubReplacementRole](../entities/GitHubReplacementRole.md) | Pydantic model | 163 | `BaseModel` | The replacement disposition the task takes part in. |
| [GitHubSuccessor](../entities/GitHubSuccessor.md) | Pydantic model | 171 | `BaseModel` | The task that replaced this one, with its own pull requests. |
| [GitHubReconciliationResponse](../entities/GitHubReconciliationResponse.md) | Pydantic model | 179 | `BaseModel` | What a task submitted against what GitHub shows now, and who acts next. |
| [ProjectGitHubRepositoriesUpdate](../entities/ProjectGitHubRepositoriesUpdate.md) | Pydantic model | 195 | `BaseModel` | The complete set of GitHub repositories whose published releases ship a project's releases. |
| [ProjectGitHubRepositoryResponse](../entities/ProjectGitHubRepositoryResponse.md) | Pydantic model | 203 | `BaseModel` | One repository mapped to a project. |

# GitHubStatusAutomationRuleCreate

**Location:** `backend/app/schemas/github.py:41`
**Kind:** Pydantic model
**Bases:** `GitHubStatusAutomationRuleBase`
**Module:** [schemas_github](../modules/schemas_github.md)

## Description

Create a GitHub status automation rule.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubStatusAutomationRuleCreate (backend/app/schemas/github.py)"]
    n1["GitHubStatusAutomationRuleBase (backend/app/schemas/github.py)"]
    n2["backend/app/routers/github.py"]
    n3["backend/app/schemas/__init__.py"]
    n4["GitHubStatusAutomationService.create_rule (backend/app/services/github_status_automation_service.py)"]
    n5["_seed (backend/tests/database/test_github_closure_concurrency.py)"]
    n6["_merge_rule (backend/tests/test_github_reconciliation.py)"]
    n7["github_automation_starts (backend/tests/test_own_work_history.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_github.md"
    click n1 "../modules/schemas_github.md"
    click n2 "../modules/routers_github.md"
    click n3 "../modules/schemas___init__.md"
    click n4 "../modules/github_status_automation_service.md"
    click n5 "../modules/test_github_closure_concurrency.md"
    click n6 "../modules/test_github_reconciliation.md"
    click n7 "../modules/test_own_work_history.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_github](../modules/schemas_github.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `GitHubStatusAutomationRuleBase` | [schemas_github](../modules/schemas_github.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `github` | import | [routers_github](../modules/routers_github.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `GitHubStatusAutomationService.create_rule` | type_reference | [github_status_automation_service](../modules/github_status_automation_service.md) | — |
| `_seed` | call | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | 1 |
| `_merge_rule` | call | [test_github_reconciliation](../modules/test_github_reconciliation.md) | 1 |
| `github_automation_starts` | call | [test_own_work_history](../modules/test_own_work_history.md) | 1 |

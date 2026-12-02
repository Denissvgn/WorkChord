# GitHubReconciliationResponse

**Location:** `backend/app/schemas/github.py:169`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_github](../modules/schemas_github.md)

## Description

What a task submitted against what GitHub shows now, and who acts next.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `task_status` | `str` | `task_status` | Yes | No | — | — | — | — |
| `accepted` | `bool` | `accepted` | Yes | No | — | — | — | — |
| `replacement` | `Optional[GitHubReplacementRole]` | `replacement` | No | Yes | `None` | — | — | — |
| `successor` | `Optional[GitHubSuccessor]` | `successor` | No | Yes | `None` | — | — | — |
| `pull_requests` | `list[GitHubPullReconciliation]` | `pull_requests` | No | No | factory: `list` | — | — | — |
| `merge_hold` | `Optional[dict[str, Any]]` | `merge_hold` | No | Yes | `None` | — | — | For Implemented work: why acceptance waits for the delivery pull request's verified merge; null when it may be accepted. |
| `merge_approval` | `Optional[dict[str, Any]]` | `merge_approval` | No | Yes | `None` | — | — | The latest independent approval recorded while the merge was pending: its state, whether it can close the task now, and why not. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubReconciliationResponse (backend/app/schemas/github.py)"]
    n1["BaseModel"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["task_github_catch_up (backend/app/routers/task_domain.py)"]
    n4["task_github_reconciliation (backend/app/routers/task_domain.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_github.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/routers_task_domain.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_github](../modules/schemas_github.md) | 0 | `accepted`, `merge_approval`, `merge_hold`, `pull_requests`, `replacement`, `successor`, `task_id`, `task_status` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `task_github_catch_up` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `task_github_reconciliation` | type_reference | [routers_task_domain](../modules/routers_task_domain.md) | — |

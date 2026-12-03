# ProjectGitHubRepositoryResponse

**Location:** `backend/app/schemas/github.py:199`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_github](../modules/schemas_github.md)

## Description

One repository mapped to a project.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `from_attributes` | `True` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `project_id` | `int` | `project_id` | Yes | No | — | — | — | — |
| `repo_full_name` | `str` | `repo_full_name` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProjectGitHubRepositoryResponse (backend/app/schemas/github.py)"]
    n1["BaseModel"]
    n2["list_project_github_repositories (backend/app/routers/github.py)"]
    n3["replace_project_github_repositories (backend/app/routers/github.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_github.md"
    click n2 "../modules/routers_github.md"
    click n3 "../modules/routers_github.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_github](../modules/schemas_github.md) | 0 | `id`, `project_id`, `repo_full_name` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_project_github_repositories` | type_reference | [routers_github](../modules/routers_github.md) | — |
| `replace_project_github_repositories` | type_reference | [routers_github](../modules/routers_github.md) | — |

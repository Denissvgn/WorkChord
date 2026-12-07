# ProjectGitHubRepositoriesUpdate

**Location:** `backend/app/schemas/github.py:191`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_github](../modules/schemas_github.md)

## Description

The complete set of GitHub repositories whose published releases ship a project's releases.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `repositories` | `list[str]` | `repositories` | No | No | factory: `list` | max_length=50 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProjectGitHubRepositoriesUpdate (backend/app/schemas/github.py)"]
    n1["BaseModel"]
    n2["replace_project_github_repositories (backend/app/routers/github.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_github.md"
    click n2 "../modules/routers_github.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_github](../modules/schemas_github.md) | 0 | `repositories` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `replace_project_github_repositories` | type_reference | [routers_github](../modules/routers_github.md) | — |

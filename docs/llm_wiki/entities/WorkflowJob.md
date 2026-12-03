# WorkflowJob

**Location:** `backend/app/cli/iteration_ci_jobs.py:36`
**Kind:** Class
**Bases:** —
**Module:** [iteration_ci_jobs](../modules/iteration_ci_jobs.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `WorkflowJob` in `backend/app/cli/iteration_ci_jobs.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `workflow` | `str` | *required* | — |
| `job_id` | `str` | *required* | — |
| `definition` | `dict` | *required* | — |
| `matrix` | `dict` | *required* | — |
| `top_level_id` | `str` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkflowJob (backend/app/cli/iteration_ci_jobs.py)"]
    n1["_workflow_checks (backend/app/cli/iteration_ci.py)"]
    n2["_committed_classifier_job (backend/tests/test_iteration_publish.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/iteration_ci_jobs.md"
    click n1 "../modules/iteration_ci.md"
    click n2 "../modules/test_iteration_publish.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_ci_jobs](../modules/iteration_ci_jobs.md) | 0 | `definition`, `job_id`, `matrix`, `top_level_id`, `workflow` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_workflow_checks` | call | [iteration_ci](../modules/iteration_ci.md) | 2 |
| `_committed_classifier_job` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |

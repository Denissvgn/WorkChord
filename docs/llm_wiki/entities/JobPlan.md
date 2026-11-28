# JobPlan

**Location:** `backend/app/cli/iteration_ci_jobs.py:48`
**Kind:** Class
**Bases:** —
**Module:** [iteration_ci_jobs](../modules/iteration_ci_jobs.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `JobPlan` in `backend/app/cli/iteration_ci_jobs.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `identity` | `dict` | *required* | — |
| `timeout` | `int` | *required* | — |
| `commands` | `list[Command]` | `field(default_factory=list)` | — |
| `uploads` | `dict[str, int]` | `field(default_factory=dict)` | — |
| `native_outputs` | `dict[str, tuple[str, str]]` | `field(default_factory=dict)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["JobPlan (backend/app/cli/iteration_ci_jobs.py)"]
    n1["execution_plan (backend/app/cli/iteration_ci_jobs.py)"]
    n1 --> n0
    click n0 "../modules/iteration_ci_jobs.md"
    click n1 "../modules/iteration_ci_jobs.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_ci_jobs](../modules/iteration_ci_jobs.md) | 0 | `commands`, `identity`, `native_outputs`, `timeout`, `uploads` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `execution_plan` | call | [iteration_ci_jobs](../modules/iteration_ci_jobs.md) | 1 |

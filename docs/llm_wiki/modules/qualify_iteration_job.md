# qualify_iteration_job Module

**Path:** `scripts/ci/qualify_iteration_job.py`

## Description

Issue one selected workflow job receipt in a coordinator-owned disposable runner.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_ci` | `Hold`, `_git_bytes`, `committed_source_digest`, `digest`, `project_ci_jobs` |
| `app.cli.iteration_ci_jobs` | `aggregate_components`, `execution_plan` |
| `argparse` | `argparse` |
| `ci_runtime` | `RunReceipt` |
| `pathlib` | `Path` |
| `run_disposable_checks` | `runtime_environment`, `source_digest` |
| `shutil` | `shutil` |
| `tempfile` | `tempfile` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_ci_jobs.py"]
    n2["scripts/ci/qualify_iteration_job.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_ci_jobs.md"
    click n2 "../modules/qualify_iteration_job.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_ci_jobs](../modules/iteration_ci_jobs.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 3 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `issue_job` | `(root, bundle, base, head, job_name)` | — | — |
| `main` | `()` | — | — |

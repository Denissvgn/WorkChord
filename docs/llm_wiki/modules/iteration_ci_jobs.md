# iteration_ci_jobs Module

**Path:** `backend/app/cli/iteration_ci_jobs.py`

## Description

Local equivalents of supported GitHub Actions steps, derived from committed jobs. Each database summary requires its two named partition jobs. Workflow qualification retains the earlier unpartitioned policy for historical candidates.

## Imports

| Source | Symbols |
|--------|---------|
| `dataclasses` | `dataclass`, `field` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `pathlib` | `PurePosixPath` |
| `re` | `re` |
| `shlex` | `shlex` |
| `yaml` | `yaml` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_ci_jobs.py"]
    n2["backend/tests/support/live_saved_work.py"]
    n3["backend/tests/test_iteration_publish.py"]
    n4["backend/tests/test_quota_planning.py"]
    n5["scripts/ci/check_plan.py"]
    n6["scripts/ci/qualify_iteration_job.py"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n4 --> n1
    n5 --> n0
    n5 --> n1
    n6 --> n0
    n6 --> n1
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_ci_jobs.md"
    click n2 "../modules/live_saved_work.md"
    click n3 "../modules/test_iteration_publish.md"
    click n4 "../modules/test_quota_planning.md"
    click n5 "../modules/check_plan.md"
    click n6 "../modules/qualify_iteration_job.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_ci](../modules/iteration_ci.md) |
| Inbound | [live_saved_work](../modules/live_saved_work.md) |
| Inbound | [test_iteration_publish](../modules/test_iteration_publish.md) |
| Inbound | [test_quota_planning](../modules/test_quota_planning.md) |
| Inbound | [check_plan](../modules/check_plan.md) |
| Inbound | [qualify_iteration_job](../modules/qualify_iteration_job.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Hold](../entities/Hold.md) | 13 | `RuntimeError` | The operation needs a corrected input or coordinator reconciliation. |
| [WorkflowJob](../entities/WorkflowJob.md) | 47 | — | — |
| [Command](../entities/iteration_ci_jobs_Command.md) | 56 | — | — |
| [JobPlan](../entities/JobPlan.md) | 64 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `digest` | `(value) -> str` | — | — |
| `aggregate_components` | `(jobs)` | — | — |
| `_disposable_output` | `(script, key)` | — | — |
| `execution_plan` | `(spec, base, head, read_blob)` | — | — |

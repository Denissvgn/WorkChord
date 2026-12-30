# DockerTests

**Location:** `scripts/ci/tests/test_check_plan.py:1060`
**Kind:** Class
**Bases:** `PlanCase`
**Module:** [test_check_plan](../modules/test_check_plan.md)

## Description

_Auto-generated from `DockerTests` in `scripts/ci/tests/test_check_plan.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `setUp` | `()` | — | — |
| `job` | `(name, *, printed = None, inner = None, status = 'passed', **changes)` | — | — |
| `judge` | `()` | — | — |
| `test_each_job_is_judged_by_commit_platform_and_result` | `()` | — | — |
| `test_evidence_that_is_gone_never_gives_a_better_answer` | `()` | — | — |
| `test_a_job_and_what_it_holds_belong_together` | `()` | — | — |
| `test_the_receipt_inside_a_failed_job_names_the_check` | `()` | — | — |
| `test_unreadable_bundles_are_no_result` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DockerTests (scripts/ci/tests/test_check_plan.py)"]
    n1["PlanCase (scripts/ci/tests/test_check_plan.py)"]
    n0 --> n1
    click n0 "../modules/test_check_plan.md"
    click n1 "../modules/test_check_plan.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_check_plan](../modules/test_check_plan.md) | 8 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanCase` | [test_check_plan](../modules/test_check_plan.md) |

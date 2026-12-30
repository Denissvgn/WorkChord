# PlanCase

**Location:** `scripts/ci/tests/test_check_plan.py:202`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_check_plan](../modules/test_check_plan.md)

## Description

_Auto-generated from `PlanCase` in `scripts/ci/tests/test_check_plan.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `setUpClass` | `()` | `@classmethod` | — |
| `setUp` | `()` | — | — |
| `plan` | `(files = None, **options)` | — | — |
| `run_tool` | `(*args)` | — | — |
| `compare` | `(plan, *args, base = None)` | — | The exit status and the report for a plan and some evidence. |
| `assert_every_loss_is_noticed` | `(folder, judge)` | — | Take away each file and each entry of the lists, one at a time. No answer may stay as good as it was. |
| `results` | `(report, environment = HOSTED)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PlanCase (scripts/ci/tests/test_check_plan.py)"]
    n1["unittest.TestCase"]
    n2["DockerTests (scripts/ci/tests/test_check_plan.py)"]
    n3["HostedTests (scripts/ci/tests/test_check_plan.py)"]
    n4["NativeTests (scripts/ci/tests/test_check_plan.py)"]
    n5["PlanTests (scripts/ci/tests/test_check_plan.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/test_check_plan.md"
    click n2 "../modules/test_check_plan.md"
    click n3 "../modules/test_check_plan.md"
    click n4 "../modules/test_check_plan.md"
    click n5 "../modules/test_check_plan.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_check_plan](../modules/test_check_plan.md) | 7 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |
| Subclass | `DockerTests` | [test_check_plan](../modules/test_check_plan.md) |
| Subclass | `HostedTests` | [test_check_plan](../modules/test_check_plan.md) |
| Subclass | `NativeTests` | [test_check_plan](../modules/test_check_plan.md) |
| Subclass | `PlanTests` | [test_check_plan](../modules/test_check_plan.md) |

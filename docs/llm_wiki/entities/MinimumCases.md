# MinimumCases

**Location:** `scripts/ci/tests/test_early_signal.py:104`
**Kind:** Class
**Bases:** `SampleRun`, `unittest.TestCase`
**Module:** [test_early_signal](../modules/test_early_signal.md)

## Description

_Auto-generated from `MinimumCases` in `scripts/ci/tests/test_early_signal.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `assert_accepted` | `(source, counted)` | — | — |
| `test_the_cases_are_counted_on_each_database_path` | `()` | — | — |
| `test_an_added_test_passes_without_a_new_number` | `()` | — | — |
| `test_a_lost_postgresql_parameter_fails` | `()` | — | — |
| `test_a_named_test_that_loses_cases_fails` | `()` | — | — |
| `test_a_collected_case_that_never_runs_is_not_counted` | `()` | — | — |
| `test_the_checked_in_run_holds_both_minimum_numbers` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MinimumCases (scripts/ci/tests/test_early_signal.py)"]
    n1["unittest.TestCase"]
    n2["SampleRun (scripts/ci/tests/test_early_signal.py)"]
    n0 --> n1
    n0 --> n2
    click n0 "../modules/test_early_signal.md"
    click n2 "../modules/test_early_signal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_early_signal](../modules/test_early_signal.md) | 7 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |
| Base | `SampleRun` | [test_early_signal](../modules/test_early_signal.md) |

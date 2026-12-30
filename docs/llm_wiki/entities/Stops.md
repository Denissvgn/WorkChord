# Stops

**Location:** `scripts/ci/tests/test_frontend_parts.py:295`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_frontend_parts](../modules/test_frontend_parts.md)

## Description

Real processes: the runner, its limits and its signals are not replaced.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `run_real` | `(*, also = 'lint', files = FOUR, environ = None, limits = None, before = None, **steps)` | — | — |
| `assert_lists` | `(text, *, running, waiting, failed)` | — | — |
| `test_a_stop_by_the_command_limit_names_it_and_the_unfinished_files` | `()` | — | — |
| `assert_budget_stop` | `(result, step)` | — | — |
| `test_a_run_budget_that_ends_during_the_tests_lists_the_unfinished_files` | `()` | — | — |
| `test_a_run_budget_that_ends_after_the_tests_lists_no_unfinished_file` | `()` | — | — |
| `test_a_run_budget_that_ends_before_the_tests_says_that_no_list_was_read` | `()` | — | — |
| `test_a_cancelled_run_names_no_limit` | `()` | — | — |
| `test_a_run_that_dies_without_a_report_lists_the_unfinished_files` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Stops (scripts/ci/tests/test_frontend_parts.py)"]
    n1["unittest.TestCase"]
    n0 --> n1
    click n0 "../modules/test_frontend_parts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_frontend_parts](../modules/test_frontend_parts.md) | 9 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |

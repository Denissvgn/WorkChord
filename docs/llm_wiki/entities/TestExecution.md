# TestExecution

**Location:** `scripts/ci/tests/test_run_backend_checks.py:112`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_run_backend_checks](../modules/test_run_backend_checks.md)

## Description

_Auto-generated from `TestExecution` in `scripts/ci/tests/test_run_backend_checks.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `test_setup_lets_uv_select_backend_python_and_explains_failure` | `()` | — | — |
| `test_pytest_forwards_argument_boundaries_and_no_tests_status` | `()` | — | — |
| `test_a_test_imports_from_backend_only_as_in_ci` | `()` | `@unittest.skipUnless(importlib.util.find_spec('pytest') and importlib.util.find_spec('xdist'), 'pytest and pytest-xdist are required in the backend environment')` | — |
| `test_pytest_terminal_counts_include_pass_and_teardown_error` | `()` | `@unittest.skipUnless(importlib.util.find_spec('pytest'), 'pytest is required in the backend environment')` | — |
| `test_a_run_says_when_no_test_or_no_postgresql_test_ran` | `()` | `@unittest.skipUnless(importlib.util.find_spec('pytest') and importlib.util.find_spec('xdist'), 'pytest and pytest-xdist are required in the backend environment')` | — |
| `test_disabled_pytest_terminal_never_returns_success_without_counts` | `()` | `@unittest.skipUnless(importlib.util.find_spec('pytest'), 'pytest is required in the backend environment')` | — |
| `test_only_the_number_of_workers_does_not_narrow_a_run` | `()` | — | — |
| `record` | `(*argv, change = None)` | — | Run the wrapper on a small checkout without installing anything; return its status, folder and record. |
| `test_evidence_records_place_commit_and_reports_of_another_checkout` | `()` | `@unittest.skipUnless(importlib.util.find_spec('pytest'), 'pytest is required in the backend environment')` | — |
| `test_evidence_of_the_helper_tests_and_of_the_checkouts_own_runner` | `()` | — | — |
| `test_evidence_needs_a_new_folder_outside_the_checkout` | `()` | — | — |
| `test_plan_and_compare_go_to_the_plan_script_unchanged` | `()` | — | — |
| `test_empty_helper_discovery_fails` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TestExecution (scripts/ci/tests/test_run_backend_checks.py)"]
    n1["unittest.TestCase"]
    n0 --> n1
    click n0 "../modules/test_run_backend_checks.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_run_backend_checks](../modules/test_run_backend_checks.md) | 13 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |

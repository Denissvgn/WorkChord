# IncompleteSignal

**Location:** `scripts/ci/tests/test_early_signal.py:68`
**Kind:** Class
**Bases:** `SampleRun`, `unittest.TestCase`
**Module:** [test_early_signal](../modules/test_early_signal.md)

## Description

_Auto-generated from `IncompleteSignal` in `scripts/ci/tests/test_early_signal.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `test_a_complete_signal_passes` | `()` | — | — |
| `test_a_missing_file_fails` | `()` | — | — |
| `test_a_missing_named_test_fails_although_the_others_pass` | `()` | — | — |
| `test_a_file_that_collects_nothing_fails_beside_one_that_passes` | `()` | — | — |
| `test_a_skipped_case_fails` | `()` | — | — |
| `test_a_failing_case_fails` | `()` | — | — |
| `test_the_postgresql_cases_need_a_disposable_local_server` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IncompleteSignal (scripts/ci/tests/test_early_signal.py)"]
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

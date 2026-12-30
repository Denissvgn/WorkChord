# HostedTests

**Location:** `scripts/ci/tests/test_check_plan.py:606`
**Kind:** Class
**Bases:** `PlanCase`
**Module:** [test_check_plan](../modules/test_check_plan.md)

## Description

_Auto-generated from `HostedTests` in `scripts/ci/tests/test_check_plan.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `setUp` | `()` | — | — |
| `hosted` | `(**options)` | — | — |
| `edit_jobs` | `(change)` | — | — |
| `replace` | `(name, files)` | — | Give an artifact other files, as if its run had left them. None takes one away. |
| `judge` | `(*extra)` | — | — |
| `test_a_complete_run_passes_and_counts_repeated_names` | `()` | — | — |
| `test_a_failure_outside_the_smaller_run_is_named` | `()` | — | — |
| `test_a_job_that_did_not_succeed_never_passes` | `()` | — | — |
| `test_each_check_of_one_step_has_its_own_result` | `()` | — | — |
| `test_an_incomplete_collection_is_named` | `()` | — | — |
| `test_the_cases_of_a_shard_are_compared_by_name` | `()` | — | — |
| `test_a_report_with_fewer_cases_than_its_run_counted_does_not_pass` | `()` | — | — |
| `test_a_changed_log_or_a_lost_exit_code_does_not_pass` | `()` | — | — |
| `test_evidence_that_is_gone_never_gives_a_better_answer` | `()` | — | — |
| `test_a_node_test_run_without_counted_tests_does_not_pass` | `()` | — | — |
| `test_records_that_do_not_belong_together_are_refused` | `()` | — | — |
| `test_the_printed_report_names_what_the_plan_does_not_know` | `()` | — | — |
| `test_nothing_planned_is_nothing_passed` | `()` | — | — |
| `test_attempts_are_kept_apart` | `()` | — | — |
| `test_evidence_of_another_commit_is_refused` | `()` | — | — |
| `test_a_hosted_folder_needs_its_jobs_record_for_the_platform` | `()` | — | — |
| `test_unreadable_hosted_records_are_no_result` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["HostedTests (scripts/ci/tests/test_check_plan.py)"]
    n1["PlanCase (scripts/ci/tests/test_check_plan.py)"]
    n0 --> n1
    click n0 "../modules/test_check_plan.md"
    click n1 "../modules/test_check_plan.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_check_plan](../modules/test_check_plan.md) | 22 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanCase` | [test_check_plan](../modules/test_check_plan.md) |

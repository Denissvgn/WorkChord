# PlanTests

**Location:** `scripts/ci/tests/test_check_plan.py:294`
**Kind:** Class
**Bases:** `PlanCase`
**Module:** [test_check_plan](../modules/test_check_plan.md)

## Description

_Auto-generated from `PlanTests` in `scripts/ci/tests/test_check_plan.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `test_a_plan_names_commits_changes_consumers_and_every_job` | `()` | — | — |
| `test_the_wrapper_runs_exactly_the_planned_backend_files` | `()` | — | — |
| `test_documentation_runs_two_jobs_and_a_push_needs_the_run_before` | `()` | — | — |
| `test_a_release_takes_only_a_complete_run_of_its_commit` | `()` | — | — |
| `test_the_frontend_is_asked_for_with_its_reason` | `()` | — | — |
| `test_shared_inputs_keep_every_job_and_the_whole_backend` | `()` | — | — |
| `test_gaps_are_named` | `()` | — | — |
| `test_an_unreadable_list_of_shared_files_asks_for_the_frontend` | `()` | — | — |
| `test_doubt_gives_the_full_plan_with_its_reason` | `()` | — | — |
| `assert_full` | `(plan, reason)` | — | — |
| `test_a_new_job_or_step_is_unclassified_and_no_comparison_is_complete` | `()` | — | — |
| `test_a_stale_plan_says_what_changed` | `()` | — | — |
| `assertStale` | `(plan, base, expected)` | — | — |
| `test_a_job_that_the_planner_refuses_is_unmet` | `()` | — | — |
| `test_the_same_commits_give_the_same_bytes_for_every_caller` | `()` | — | — |
| `test_missing_tools_are_named_and_do_not_change_the_plan` | `()` | — | — |
| `test_a_filled_approvals_file_changes_no_byte_and_is_never_written` | `()` | — | — |
| `test_the_tracked_approvals_file_is_empty_and_no_tool_names_it` | `()` | — | — |
| `test_the_adapter_packages_have_no_rule_about_tests` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PlanTests (scripts/ci/tests/test_check_plan.py)"]
    n1["PlanCase (scripts/ci/tests/test_check_plan.py)"]
    n0 --> n1
    click n0 "../modules/test_check_plan.md"
    click n1 "../modules/test_check_plan.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_check_plan](../modules/test_check_plan.md) | 19 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanCase` | [test_check_plan](../modules/test_check_plan.md) |

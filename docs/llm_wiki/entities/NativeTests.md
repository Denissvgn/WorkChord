# NativeTests

**Location:** `scripts/ci/tests/test_check_plan.py:902`
**Kind:** Class
**Bases:** `PlanCase`
**Module:** [test_check_plan](../modules/test_check_plan.md)

## Description

_Auto-generated from `NativeTests` in `scripts/ci/tests/test_check_plan.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `setUp` | `()` | — | — |
| `native` | `(folder = 'native', **changes)` | — | — |
| `replace_report` | `(folder, rows)` | — | Give a record another report, as if its run had written it. |
| `judge` | `(folder, *extra)` | — | — |
| `test_complete_records_pass_and_the_browser_is_optional` | `()` | — | — |
| `test_records_of_another_place_commit_or_state_do_not_count` | `()` | — | — |
| `test_any_workstation_can_be_the_native_platform` | `()` | — | — |
| `test_receipts_without_a_record_do_not_count` | `()` | — | — |
| `test_what_did_not_run_is_missing_or_unmet` | `()` | — | — |
| `test_independent_parts_add_up_and_the_worst_counts` | `()` | — | — |
| `test_a_file_that_cannot_be_imported_fails_by_name` | `()` | — | — |
| `test_a_changed_report_does_not_count` | `()` | — | — |
| `test_evidence_that_is_gone_never_gives_a_better_answer` | `()` | — | — |
| `test_a_record_and_the_receipt_of_its_run_belong_together` | `()` | — | — |
| `test_a_failure_stays_one_when_its_evidence_is_cut` | `()` | — | — |
| `test_native_cases_without_the_other_side_are_unknown` | `()` | — | — |
| `test_native_cases_are_held_against_the_hosted_ones` | `()` | — | — |
| `test_unreadable_native_records_are_no_result` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["NativeTests (scripts/ci/tests/test_check_plan.py)"]
    n1["PlanCase (scripts/ci/tests/test_check_plan.py)"]
    n0 --> n1
    click n0 "../modules/test_check_plan.md"
    click n1 "../modules/test_check_plan.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_check_plan](../modules/test_check_plan.md) | 18 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanCase` | [test_check_plan](../modules/test_check_plan.md) |

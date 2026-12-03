# PredecessorEvidence

**Location:** `scripts/ci/tests/test_classify_change_scope.py:134`
**Kind:** Class
**Bases:** `unittest.TestCase`
**Module:** [test_classify_change_scope](../modules/test_classify_change_scope.md)

## Description

_Auto-generated from `PredecessorEvidence` in `scripts/ci/tests/test_classify_change_scope.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `check` | `(runs, jobs = None, path = WORKFLOW)` | — | — |
| `test_completed_full_success_allows_the_shortcut` | `()` | — | — |
| `test_documentation_only_predecessor_with_green_gate_is_refused` | `()` | — | — |
| `test_unfinished_or_unsuccessful_runs_are_refused` | `()` | — | — |
| `test_gate_or_full_job_results_must_be_green_and_docs_job_skipped` | `()` | — | — |
| `test_missing_or_unreadable_evidence_is_refused` | `()` | — | — |
| `test_only_push_runs_of_this_workflow_on_main_count` | `()` | — | — |
| `test_newest_run_decides_after_a_replaced_or_repeated_run` | `()` | — | — |
| `test_workflow_path_comes_from_the_workflow_ref` | `()` | — | — |
| `test_lookup_without_credentials_or_api_access_is_refused` | `()` | — | — |
| `test_lookup_reads_runs_then_jobs_for_the_exact_commit` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PredecessorEvidence (scripts/ci/tests/test_classify_change_scope.py)"]
    n1["unittest.TestCase"]
    n0 --> n1
    click n0 "../modules/test_classify_change_scope.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_classify_change_scope](../modules/test_classify_change_scope.md) | 11 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `unittest.TestCase` | — |

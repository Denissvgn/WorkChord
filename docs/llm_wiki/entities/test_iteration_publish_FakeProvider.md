# FakeProvider

**Location:** `backend/tests/test_iteration_publish.py:30`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_publish](../modules/test_iteration_publish.md)

## Description

_Auto-generated from `FakeProvider` in `backend/tests/test_iteration_publish.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(head)` | — | — |
| `find_pull_request` | `(repository, branch)` | — | — |
| `push` | `(remote, branch, repository_root, expected_head)` | — | — |
| `verify_branch` | `(root, record, *, published)` | — | — |
| `current_base` | `(repository, base)` | — | — |
| `create_pull_request` | `(repository, branch, base, title, body)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FakeProvider (backend/tests/test_iteration_publish.py)"]
    n1["DisposableProvider (backend/tests/test_iteration_supervisor.py)"]
    n2["test_actual_git_push_uses_authorized_named_remote_across_restarts (backend/tests/test_iteration_publish.py)"]
    n3["test_ambiguous_create_with_no_discoverable_pr_never_creates_again (backend/tests/test_iteration_publish.py)"]
    n4["test_ci_export_requires_independent_retained_receipt_and_exact_artifacts (backend/tests/test_iteration_publish.py)"]
    n5["test_completed_qualification_still_requires_side_effect_authorization (backend/tests/test_iteration_publish.py)"]
    n6["test_coordinator_rechecks_current_implemented_task (backend/tests/test_iteration_publish.py)"]
    n7["test_coordinator_rejects_wrong_effective_endpoint_before_sending_credential (backend/tests/test_iteration_publish.py)"]
    n8["test_incomplete_or_misbound_project_qualification_holds (backend/tests/test_iteration_publish.py)"]
    n9["test_internally_consistent_but_obsolete_ci_contract_holds (backend/tests/test_iteration_publish.py)"]
    n10["test_missing_or_replaced_journaled_pr_holds_without_mutation (backend/tests/test_iteration_publish.py)"]
    n11["test_moved_candidate_head_holds_before_provider_mutation (backend/tests/test_iteration_publish.py)"]
    n12["test_moved_remote_base_holds_before_provider_mutation (backend/tests/test_iteration_publish.py)"]
    n13["test_multiple_push_urls_are_all_validated_and_only_one_explicit_target_is_used (backend/tests/test_iteration_publish.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/test_iteration_publish.md"
    click n1 "../modules/test_iteration_supervisor.md"
    click n2 "../modules/test_iteration_publish.md"
    click n3 "../modules/test_iteration_publish.md"
    click n4 "../modules/test_iteration_publish.md"
    click n5 "../modules/test_iteration_publish.md"
    click n6 "../modules/test_iteration_publish.md"
    click n7 "../modules/test_iteration_publish.md"
    click n8 "../modules/test_iteration_publish.md"
    click n9 "../modules/test_iteration_publish.md"
    click n10 "../modules/test_iteration_publish.md"
    click n11 "../modules/test_iteration_publish.md"
    click n12 "../modules/test_iteration_publish.md"
    click n13 "../modules/test_iteration_publish.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_publish](../modules/test_iteration_publish.md) | 6 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `DisposableProvider` | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_actual_git_push_uses_authorized_named_remote_across_restarts` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_ambiguous_create_with_no_discoverable_pr_never_creates_again` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_ci_export_requires_independent_retained_receipt_and_exact_artifacts` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_completed_qualification_still_requires_side_effect_authorization` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_coordinator_rechecks_current_implemented_task` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_coordinator_rejects_wrong_effective_endpoint_before_sending_credential` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_incomplete_or_misbound_project_qualification_holds` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_internally_consistent_but_obsolete_ci_contract_holds` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_missing_or_replaced_journaled_pr_holds_without_mutation` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_moved_candidate_head_holds_before_provider_mutation` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_moved_remote_base_holds_before_provider_mutation` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_multiple_push_urls_are_all_validated_and_only_one_explicit_target_is_used` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |

> References: showing 12 of 22 logical references; 10 omitted by the 12-row generated summary limit.

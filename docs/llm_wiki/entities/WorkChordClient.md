# WorkChordClient

**Location:** `backend/app/cli/iteration_publish.py:209`
**Kind:** Class
**Bases:** —
**Module:** [iteration_publish](../modules/iteration_publish.md)

## Description

REST client pinned to the live 1.11-compatible worker contract.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(origin: str, key: str, *, client: httpx.Client \| None = None)` | — | — |
| `get` | `(path: str) -> Any` | — | — |
| `capabilities` | `(*, required_features = None, required_scopes = None) -> dict[str, Any]` | — | — |
| `submit` | `(payload: dict[str, Any], key: str) -> dict[str, Any]` | — | — |
| `renew` | `(payload: dict[str, Any], key: str) -> dict[str, Any]` | — | — |
| `worker_assignments` | `(task_id, *, observe_task_version = None)` | — | — |
| `worker_claims` | `(*, observe_task_version = None)` | — | — |
| `readback` | `(record: dict[str, Any], expected: dict[str, Any], receipt: dict[str, Any], *, observe_task_version: Callable[[int \| str \| None, int \| None], None] \| None = None) -> dict[str, Any]` | — | — |
| `confirm_current_fence` | `(fence: dict[str, Any]) -> None` | — | — |
| `validate_live_brief` | `(task_id: int, assignment_id: int, progress: list[dict[str, Any]], *, observe_task_version: Callable[[int \| str \| None, int \| None], None] \| None = None) -> dict` | — | Check the criteria against the assigned context, and return that context. |
| `validate_live_destination` | `(task_id: int, assignment_id: int, project_id: int, iteration_id: int) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkChordClient (backend/app/cli/iteration_publish.py)"]
    n1["dispatch (backend/app/cli/iteration_dispatch.py)"]
    n2["quota_check (backend/app/cli/iteration_limits.py)"]
    n3["_worker_client (backend/app/cli/iteration_publish.py)"]
    n4["publish (backend/app/cli/iteration_publish.py)"]
    n5["test_expired_claim_lease_holds_before_provider_mutation (backend/tests/test_iteration_publish.py)"]
    n6["test_live_task_project_and_iteration_must_match_authorized_destination (backend/tests/test_iteration_publish.py)"]
    n7["test_post_submit_readback_rejects_changed_live_task_and_run (backend/tests/test_iteration_publish.py)"]
    n8["test_rest_client_uses_workchord_111_paths_headers_and_submit_schema (backend/tests/test_iteration_publish.py)"]
    n9["test_worker_readback_requires_release_of_submitted_generation (backend/tests/test_iteration_publish.py)"]
    n10["test_worker_readback_uses_receipt_assignments_and_claims_not_forbidden_reads (backend/tests/test_iteration_publish.py)"]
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
    click n0 "../modules/iteration_publish.md"
    click n1 "../modules/iteration_dispatch.md"
    click n2 "../modules/iteration_limits.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/iteration_publish.md"
    click n5 "../modules/test_iteration_publish.md"
    click n6 "../modules/test_iteration_publish.md"
    click n7 "../modules/test_iteration_publish.md"
    click n8 "../modules/test_iteration_publish.md"
    click n9 "../modules/test_iteration_publish.md"
    click n10 "../modules/test_iteration_publish.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_publish](../modules/iteration_publish.md) | 11 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `dispatch` | call | [iteration_dispatch](../modules/iteration_dispatch.md) | 1 |
| `quota_check` | call | [iteration_limits](../modules/iteration_limits.md) | 2 |
| `_worker_client` | call | [iteration_publish](../modules/iteration_publish.md) | 1 |
| `publish` | type_reference | [iteration_publish](../modules/iteration_publish.md) | — |
| `test_expired_claim_lease_holds_before_provider_mutation` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_live_task_project_and_iteration_must_match_authorized_destination` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_post_submit_readback_rejects_changed_live_task_and_run` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_rest_client_uses_workchord_111_paths_headers_and_submit_schema` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_worker_readback_requires_release_of_submitted_generation` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_worker_readback_uses_receipt_assignments_and_claims_not_forbidden_reads` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |

# ReviewRefused

**Location:** `backend/app/refusal_next_steps.py:509`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [refusal_next_steps](../modules/refusal_next_steps.md)

## Description

A review or acceptance refused for one specific cause.

It is a ``ValueError`` with the same message as before, so callers that only know
value errors keep working; the code and the catalogue's next step travel with it.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code: str, message: str, *, task_id: int \| None = None, step: str \| None = None)` | — | — |
| `detail` | `() -> dict[str, Any]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReviewRefused (backend/app/refusal_next_steps.py)"]
    n1["ValueError"]
    n2["backend/app/mcp_server.py"]
    n3["backend/app/routers/agent.py"]
    n4["backend/app/routers/task_domain.py"]
    n5["identified_submission (backend/app/services/delivery_merge_gate.py)"]
    n6["TaskBriefService._owner_accept (backend/app/services/task_brief_service.py)"]
    n7["TaskBriefService._require_finished_leaf (backend/app/services/task_brief_service.py)"]
    n8["TaskBriefService.require_review (backend/app/services/task_brief_service.py)"]
    n9["test_a_refused_review_body_matches_the_declared_refusal (backend/tests/test_client_contract.py)"]
    n10["backend/tests/test_delivery_commit_identity.py"]
    n11["test_every_cause_has_its_own_next_step (backend/tests/test_review_refusal_causes.py)"]
    n12["test_the_http_refusal_names_the_code_and_next_step_while_the_message_stays (backend/tests/test_review_refusal_causes.py)"]
    n0 --> n1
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
    click n0 "../modules/refusal_next_steps.md"
    click n2 "../modules/mcp_server.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/routers_task_domain.md"
    click n5 "../modules/delivery_merge_gate.md"
    click n6 "../modules/task_brief_service.md"
    click n7 "../modules/task_brief_service.md"
    click n8 "../modules/task_brief_service.md"
    click n9 "../modules/test_client_contract.md"
    click n10 "../modules/test_delivery_commit_identity.md"
    click n11 "../modules/test_review_refusal_causes.md"
    click n12 "../modules/test_review_refusal_causes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [refusal_next_steps](../modules/refusal_next_steps.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_server` | import | [mcp_server](../modules/mcp_server.md) | — |
| `agent` | import | [routers_agent](../modules/routers_agent.md) | — |
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `identified_submission` | call | [delivery_merge_gate](../modules/delivery_merge_gate.md) | 1 |
| `TaskBriefService._owner_accept` | call | [task_brief_service](../modules/task_brief_service.md) | 1 |
| `TaskBriefService._require_finished_leaf` | call | [task_brief_service](../modules/task_brief_service.md) | 3 |
| `TaskBriefService.require_review` | call | [task_brief_service](../modules/task_brief_service.md) | 4 |
| `test_a_refused_review_body_matches_the_declared_refusal` | call | [test_client_contract](../modules/test_client_contract.md) | 1 |
| `test_delivery_commit_identity` | import | [test_delivery_commit_identity](../modules/test_delivery_commit_identity.md) | — |
| `test_every_cause_has_its_own_next_step` | call | [test_review_refusal_causes](../modules/test_review_refusal_causes.md) | 1 |
| `test_the_http_refusal_names_the_code_and_next_step_while_the_message_stays` | call | [test_review_refusal_causes](../modules/test_review_refusal_causes.md) | 1 |

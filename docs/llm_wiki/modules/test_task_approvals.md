# test_task_approvals Module

**Path:** `backend/tests/test_task_approvals.py`

## Description

An operator or the project's PM agent records an owner's approval; a brief can make it a start gate.

The record names who approved and who recorded it on the owner's instruction, with the
recorder's reason. It is advisory: it never resolves, closes or accepts work. When a task's
brief sets owner_approval_gate, work that depends on it starts only once an approval is recorded.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.models.agent` | `AgentActor`, `TaskEvent` |
| `app.models.identity` | `CommandAudit`, `Principal`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_approval` | `TaskApproval` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.schemas.task_approval` | `TaskApprovalWrite` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.task_approval_service` | `TaskApprovalService` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `func`, `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_postponement_agent_tools` | `transport_api` |
| `tests.test_schedule_follows_actual_dates` | `fixed_clock`, `TODAY`, `_begin_next`, `_client`, `_headers`, `_seed` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_task_approvals.py"]
    n1 --> n0
    click n1 "../modules/test_task_approvals.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_agent` | *(async)* `(db, key, name, role, project_id)` | — | — |
| `gated` | *(async)* `(managed_store)` | `@pytest.fixture` | A resolved design task whose brief gates its dependant, a planned task, on the owner's approval. |
| `_owner` | `(tokens)` | — | — |
| `_editor` | `(tokens)` | — | — |
| `_task` | *(async)* `(factory, task_id)` | — | — |
| `_approval` | `(task, **extra)` | — | — |
| `_start` | `(task)` | — | — |
| `_action` | `(actions, name)` | — | — |
| `test_a_pm_agent_records_an_approval_with_a_reason_and_attribution` | *(async)* `(gated, transport, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_an_operator_records_an_approval_with_its_reason_in_the_body_or_the_key` | *(async)* `(gated)` | — | — |
| `test_only_an_operator_or_the_pm_agent_records_and_only_with_a_reason` | *(async)* `(gated)` | — | — |
| `test_task_detail_rest_and_mcp_reads_show_the_approval` | *(async)* `(gated, transport, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_a_dependant_gated_on_the_approval_starts_only_after_it_is_recorded` | *(async)* `(gated)` | — | — |
| `test_without_the_gate_an_approval_is_advisory_and_holds_no_dependant` | *(async)* `(gated)` | — | — |
| `test_the_gate_is_kept_when_a_brief_write_leaves_it_out_and_changes_no_brief_revision` | *(async)* `(gated)` | — | — |
| `test_an_agent_dependant_waits_for_the_approval_then_begins` | *(async)* `(delivery_store, fixed_clock)` | — | — |

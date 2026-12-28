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
| `app.database` | `Base` |
| `app.models.agent` | `AgentActor`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.identity` | `CommandAudit`, `Principal`, `ProjectMembership`, `WorkspaceMembership` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_approval` | `TaskApproval` |
| `app.models.task_brief` | `TaskProgressRecord`, `TaskReviewRecord` |
| `app.schemas.task_approval` | `TaskApprovalWrite` |
| `app.services` | `task_approval_service` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.iteration_service` | `MAX_OWNER_APPROVAL_WAITS` |
| `app.services.task_approval_service` | `TaskApprovalService`, `waits_for` |
| `app.utils.time` | `utc_now` |
| `datetime` | `date` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `delete`, `event`, `func`, `select`, `update` |
| `tests.test_agent_team_runtime_identity` | `WORKER`, `acknowledge_over_http`, `acknowledgement_for`, `team` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_postponement_agent_tools` | `transport_api` |
| `tests.test_schedule_follows_actual_dates` | `fixed_clock`, `TODAY`, `_begin_next`, `_client`, `_headers`, `_seed`, `TODAY`, `_seed` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_task_approvals.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_task_approvals.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (19) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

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
| `_rebuild` | *(async)* `(factory, scenario, principal_ids, prerequisites, *, dependant = None)` | — | Replace the fixture's gate with the given prerequisites of the planned task; return their IDs by name. |
| `_rows` | `(tasks)` | — | — |
| `_signal` | *(async)* `(http, scenario, task_id)` | — | The signal of one task from every person read that carries it; the reads must agree. |
| `test_reads_name_a_missing_approval_exactly_when_the_start_is_refused_for_it` | *(async)* `(gated, state, command)` | `@pytest.mark.parametrize('command', ['status', 'start_manual'])`, `@pytest.mark.parametrize('state', GATE_STATES)` | — |
| `test_work_whose_start_is_no_longer_ahead_carries_no_signal` | *(async)* `(gated, dependant)` | `@pytest.mark.parametrize('dependant', [{'status': 'active'}, {'status': 'resolved'}, {'canceled_at': utc_now()}], ids=['active', 'implemented', 'canceled'])` | — |
| `test_a_real_acceptance_closes_the_gate_and_leaves_the_approval_missing` | *(async)* `(gated)` | — | — |
| `test_a_caller_who_may_not_record_is_told_whom_to_ask_and_sees_nothing_of_a_hidden_gate` | *(async)* `(gated)` | — | — |
| `test_a_gate_that_became_a_summary_names_the_repair_that_clears_it` | *(async)* `(gated)` | — | — |
| `_copy` | *(async)* `(factory)` | — | Every row of every table. |
| `test_no_read_of_the_signal_writes_anything` | *(async)* `(gated, monkeypatch)` | — | — |
| `test_a_pm_agent_reads_the_step_it_may_take_and_a_worker_agent_whom_to_ask` | *(async)* `(gated, transport, monkeypatch)` | `@pytest.mark.parametrize('transport', ['rest', 'mcp'])` | — |
| `test_the_listed_gates_and_tasks_are_bounded_with_complete_totals_and_a_fixed_number_of_queries` | *(async)* `(gated)` | — | — |
| `test_the_missing_approval_changes_no_checkpoint_state` | *(async)* `(gated)` | — | — |
| `test_two_agents_on_different_clients_meet_the_same_gate_and_neither_can_supply_the_approval` | *(async)* `(delivery_store, fixed_clock, monkeypatch)` | — | — |
| `test_a_runtime_acknowledgement_never_counts_as_the_owners_approval` | *(async)* `(delivery_store, deployed_agent_skill_release)` | — | — |

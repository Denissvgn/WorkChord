# test_iteration_dispatch Module

**Path:** `backend/tests/test_iteration_dispatch.py`

## Description

Dispatch reconciliation through disposable WorkChord queues, host slots and provider refs.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish` |
| `app.cli.iteration_ci` | `digest` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.execution_planning_window` | `authority_stamp`, `make_window` |
| `asyncio` | `asyncio` |
| `datetime` | `timedelta` |
| `hashlib` | `sha256` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `runpy` | `runpy` |
| `sqlalchemy` | `select` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.test_agent_discovery_report` | `WORKER_SCOPES`, `frozen_working_day` |
| `tests.test_agent_team_setup_qualification` | `provision_ready_topology` |
| `tests.test_delivery_merge_prerequisites` | `accept`, `observe` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_maintenance_window` | `_window_body`, `_window_body` |
| `tests.test_schedule_follows_actual_dates` | `_begin_next`, `_client`, `_headers`, `_seed` |
| `tomllib` | `tomllib` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_dispatch.py"]
    n1 --> n0
    click n1 "../modules/test_iteration_dispatch.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (18) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 18 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DispatchFixtureProvider](../entities/DispatchFixtureProvider.md) | 44 | — | — |
| [Host](../entities/Host.md) | 125 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `git` | `(root, *args)` | — | — |
| `create_lanes` | *(async)* `(db, scenario, day, submitted)` | — | — |
| `submit_predecessor` | *(async)* `(scenario, provider, key)` | — | — |
| `dispatch_fixture` | *(async)* `(tmp_path, delivery_store, frozen_working_day, deployed_agent_skill_release, monkeypatch)` | `@pytest.fixture` | — |
| `test_dispatch_ordinary_dependency_named_merge_hold_and_independent_lane` | *(async)* `(dispatch_fixture)` | — | — |
| `approve_stack` | `(host, task_id, pred, version, provider, scenario)` | — | — |
| `test_stack_revision_and_stale_assignment_reconciliation` | *(async)* `(dispatch_fixture)` | — | — |
| `test_cross_project_commitments_and_shared_runtime_rank` | *(async)* `(dispatch_fixture)` | — | — |
| `test_host_begins_reserved_stack_and_reconciles_paused_checkout` | *(async)* `(dispatch_fixture)` | — | — |
| `test_overlapping_coordinators_share_a_host_slot` | *(async)* `(dispatch_fixture)` | — | — |
| `test_host_slot_taken_during_provider_read` | *(async)* `(dispatch_fixture, monkeypatch)` | — | — |
| `test_enforced_binding_consumes_the_selected_revision` | *(async)* `(dispatch_fixture, monkeypatch, capsys)` | — | — |
| `test_announced_window_withdraws_issued_reservation` | *(async)* `(dispatch_fixture)` | — | — |
| `test_server_authorized_older_assignment_keeps_its_rank` | *(async)* `(dispatch_fixture)` | — | — |
| `test_equivalent_origins_share_reservations_and_legacy_history` | *(async)* `(dispatch_fixture)` | — | — |
| `test_stack_consumption_rechecks_provider_and_review` | *(async)* `(dispatch_fixture)` | — | — |
| `move_predecessor_during_provider_read` | `(factory, pred, provider, monkeypatch)` | — | — |
| `test_predecessor_moves_during_provider_reconciliation` | *(async)* `(dispatch_fixture, monkeypatch)` | — | — |
| `test_lost_begin_response_recovers_same_live_run` | *(async)* `(dispatch_fixture, monkeypatch, capsys)` | — | — |
| `test_provider_changes_while_atomic_begin_is_in_flight` | *(async)* `(dispatch_fixture, monkeypatch, capsys)` | — | — |
| `test_shared_slot_passes_to_next_worker_after_stack_drift` | *(async)* `(dispatch_fixture, monkeypatch)` | — | — |
| `remove_delivery_prerequisite` | *(async)* `(factory, task_id)` | — | — |
| `test_shared_slot_rechecks_admission_in_queue_order` | *(async)* `(dispatch_fixture, monkeypatch, closed_reads)` | `@pytest.mark.parametrize('closed_reads', [1, 2, 3])` | — |
| `test_reassignment_rechecks_the_other_reserved_stack` | *(async)* `(dispatch_fixture, monkeypatch)` | — | — |

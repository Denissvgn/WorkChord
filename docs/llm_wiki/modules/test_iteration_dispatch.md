# test_iteration_dispatch Module

**Path:** `backend/tests/test_iteration_dispatch.py`

## Description

Dispatch reconciliation through disposable WorkChord queues, host slots and provider refs.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli` | `iteration_publish`, `iteration_dispatch` |
| `app.cli.iteration_ci` | `digest`, `digest`, `digest` |
| `app.cli.iteration_dispatch` | `HANDOFF_FIELDS` |
| `app.config` | `get_settings` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.external_link` | `ExternalLink` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.supplier_quota` | `SupplierAccount`, `SupplierQuotaWindow`, `SupplierQuotaWindowState` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.services` | `supplier_capacity_service` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.execution_planning_window` | `authority_stamp`, `make_window` |
| `asyncio` | `asyncio` |
| `contextlib` | `contextmanager`, `redirect_stderr`, `redirect_stdout` |
| `datetime` | `timedelta` |
| `hashlib` | `sha256` |
| `httpx` | `httpx` |
| `io` | `StringIO` |
| `json` | `json` |
| `multiprocessing` | `multiprocessing` |
| `pathlib` | `Path` |
| `pytest` | `pytest` |
| `runpy` | `runpy` |
| `sqlalchemy` | `select`, `update` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.test_agent_discovery_report` | `WORKER_SCOPES`, `frozen_working_day` |
| `tests.test_agent_team_setup_qualification` | `provision_ready_topology` |
| `tests.test_delivery_merge_prerequisites` | `accept`, `observe` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_maintenance_window` | `_window_body`, `_window_body`, `_window_body`, `_window_body`, `_window_body` |
| `tests.test_schedule_follows_actual_dates` | `_begin_next`, `_client`, `_headers`, `_seed` |
| `tomllib` | `tomllib` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_dispatch.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_iteration_dispatch.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (2) |
| Outbound | `backend` (21) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [DispatchFixtureProvider](../entities/DispatchFixtureProvider.md) | 50 | — | — |
| [Host](../entities/test_iteration_dispatch_Host.md) | 144 | — | — |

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
| `test_shared_allocation_overflow_without_commitments_keeps_allocation_hold` | *(async)* `(dispatch_fixture)` | — | — |
| `test_host_begins_reserved_stack_and_reconciles_paused_checkout` | *(async)* `(dispatch_fixture)` | — | — |
| `test_supplier_evidence_holds_a_lane_until_it_is_refreshed` | *(async)* `(dispatch_fixture, capsys)` | — | — |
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
| `shared_projects` | *(async)* `(dispatch_fixture)` | `@pytest.fixture` | — |
| `invoke` | *(async)* `(argv, capsys, *, hold = None)` | — | — |
| `excluded` | *(async)* `(host, capsys, reason = 'capacity_reserved')` | — | — |
| `intercept_begin` | `(host, monkeypatch, handle)` | — | — |
| `dispatch_child` | `(argv, pipe, base)` | — | — |
| `dispatch_process` | `(argv, base)` | `@contextmanager` | — |
| `pump` | *(async)* `(host, pipe, *, stop_at_begin = False)` | — | — |
| `test_shared_slot_retains_pending_begin_across_restart` | *(async)* `(shared_projects, capsys, delivered, record_property)` | `@pytest.mark.parametrize('delivered', [False, True], ids=['before-delivery', 'after-commit'])` | — |
| `test_shared_slot_retains_confirmed_begin_until_host_handoff` | *(async)* `(shared_projects, dispatch_fixture, capsys, monkeypatch, drift, record_property)` | `@pytest.mark.parametrize('drift', [False, True], ids=['launch-pending', 'stack-withheld'])` | — |
| `test_begin_replay_withholds_receipt_when_another_scope_owns_slot` | *(async)* `(shared_projects, monkeypatch, capsys, other_begun, record_property)` | `@pytest.mark.parametrize('other_begun', [False, True], ids=['reservation', 'begun'])` | — |
| `test_shared_slot_releases_resolved_begin_at_original_contender_rank` | *(async)* `(shared_projects, dispatch_fixture, capsys, monkeypatch, outcome, record_property)` | `@pytest.mark.parametrize('outcome', ['refused', 'terminal', 'lost-then-terminal'])` | — |
| `test_shared_slot_retains_owner_when_begin_evidence_is_inconclusive` | *(async)* `(shared_projects, dispatch_fixture, capsys, monkeypatch, fault, record_property)` | `@pytest.mark.parametrize('fault', ['gateway', 'malformed-conflict', 'mismatched-receipt', 'queue-read', 'renewed', 'expired', 'probe', 'journal-read', 'journal-write'])` | — |
| `test_refused_handoff_stays_retired_when_same_assignment_is_reoffered` | *(async)* `(shared_projects, monkeypatch, capsys)` | — | — |
| `test_refused_retry_keeps_slot_for_delayed_original_request` | *(async)* `(shared_projects, monkeypatch, capsys)` | — | — |
| `test_other_scope_observing_same_run_preserves_original_replay` | *(async)* `(shared_projects, capsys, monkeypatch)` | — | — |
| `test_independent_origins_exclude_only_the_physical_slot` | *(async)* `(dispatch_fixture, capsys)` | — | — |
| `test_pending_legacy_origin_recovers_original_handoff` | *(async)* `(shared_projects, capsys)` | — | — |

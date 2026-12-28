# test_iteration_wake_server Module

**Path:** `backend/tests/test_iteration_wake_server.py`

## Description

What a wait sees of reviews, approvals, dependencies and quota on the real application, on both databases.

## Imports

| Source | Symbols |
|--------|---------|
| `app.cli.iteration_ci` | `Hold` |
| `app.cli.iteration_coordinator` | `Connection`, `Pause`, `activate`, `tick` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry` |
| `app.models.supplier_quota` | `SupplierQuotaWindow` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.schemas.supplier_quota` | `SupplierAllocationSet`, `SupplierObservationCreate`, `SupplierQuotaMeasurement`, `SupplierWindowUpdate` |
| `app.services.pm_harness_service` | `INSTALLATION_PREFIX` |
| `app.services.supplier_limit_service` | `SupplierLimitService` |
| `app.services.supplier_quota_service` | `SupplierQuotaService` |
| `asyncio` | `asyncio` |
| `datetime` | `timedelta` |
| `decimal` | `Decimal` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select`, `update` |
| `tests.support.app_reads` | `call`, `read_application` |
| `tests.support.wait_world` | `World`, `changes` |
| `tests.test_delivery_evidence` | `PM_KEY`, `SHA_A`, `command`, `delivery_store`, `github`, `managed_store`, `pull`, `submission_body`, `team`, `webhook` |
| `tests.test_iteration_coordinator` | `workspace` |
| `tests.test_iteration_limits` | `snapshot` |
| `tests.test_managed_authority` | `client` |
| `tests.test_quota_observation` | `CATALOG_KEY`, `H`, `NOW`, `OPERATOR`, `RESETS`, `SECOND`, `_agent_capacity`, `_gate`, `_report`, `_store`, `_subscription_account`, `clock`, `operator_key`, `run_clock`, `supplier_clock` |
| `tests.test_schedule_follows_actual_dates` | `_begin_next`, `_client` |
| `tests.test_supplier_cost_limits` | `_api_account` |
| `tests.test_task_approvals` | `PM_KEY`, `_approval`, `gated` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_iteration_wake_server.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_iteration_wake_server.md"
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
| python | 3 | 1 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `world` | `(tmp_path, monkeypatch)` | `@pytest.fixture` | — |
| `seen_task` | `(result, iteration_id, task_id)` | — | The change of one task, which the task watch and the iteration watch must report alike. |
| `test_each_step_of_a_review_ends_the_wait` | *(async)* `(delivery_store, github, world, capsys)` | — | — |
| `test_an_edit_without_a_live_review_is_no_news` | *(async)* `(delivery_store, github, world, capsys)` | — | — |
| `test_approvals_and_dependencies_end_the_wait` | *(async)* `(gated, world, capsys)` | — | — |
| `_more_agents` | *(async)* `(factory, *names)` | — | — |
| `_model` | *(async)* `(factory, key, provider = 'anthropic')` | — | — |
| `quota_states` | `(result, account = None)` | — | The quota events of a result by watch: state, reason and next action. Each names its account and model as well. |
| `quotas` | `(*items)` | — | — |
| `test_agents_of_one_account_wake_together_and_others_do_not` | *(async)* `(delivery_store, clock, operator_key, world, capsys)` | — | — |
| `test_a_limit_of_one_agent_or_of_another_model_wakes_only_whom_it_holds` | *(async)* `(delivery_store, clock, operator_key, world, capsys)` | — | — |
| `test_an_api_budget_and_local_work_follow_their_own_rules` | *(async)* `(delivery_store, clock, operator_key, world, capsys)` | — | — |
| `test_the_clock_wakes_and_permits_nothing` | *(async)* `(delivery_store, clock, operator_key, world, capsys)` | — | Past a session limit, the age of a reading and the reset of a used-up week. Each time a new reading is missing. |
| `_poll_with` | *(async)* `(factory, actor)` | — | One coordinator poll in which the planned worker has the capacity that the server shows for this actor. |
| `test_from_a_used_up_week_to_one_assignment` | *(async)* `(delivery_store, clock, operator_key, world, tmp_path, capsys)` | — | — |

# test_task_root_blocker Module

**Path:** `backend/tests/test_task_root_blocker.py`

## Description

A refused start names the first task in the dependency chain that is blocked for its own reason.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.task_postponement` | `TaskPostponement`, `TaskReactivationRequirement` |
| `app.schemas.task` | `TaskCreate` |
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `app.services.task_bulk_operation_service` | `TaskBulkOperationService` |
| `app.services.task_domain_service` | `TaskDomainService` |
| `app.services.task_root_blocker_service` | `MAX_CHAIN_DEPTH`, `TaskRootBlockerService` |
| `app.services.task_service` | `TaskService` |
| `app.utils.time` | `utc_now` |
| `datetime` | `date` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `sqlalchemy.orm` | `selectinload` |
| `tests.test_delivery_merge_prerequisites` | `accept`, `observe` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/task.py"]
    n1["backend/app/models/task_postponement.py"]
    n2["backend/app/schemas/task.py"]
    n3["backend/app/services/delivery_dependency_service.py"]
    n4["backend/app/services/task_bulk_operation_service.py"]
    n5["backend/app/services/task_domain_service.py"]
    n6["backend/app/services/task_root_blocker_service.py"]
    n7["backend/app/services/task_service.py"]
    n8["backend/app/utils/time.py"]
    n9["backend/tests/test_delivery_merge_prerequisites.py"]
    n10["backend/tests/test_delivery_scenarios.py"]
    n11["backend/tests/test_task_root_blocker.py"]
    n0 --> n8
    n1 --> n8
    n3 --> n0
    n3 --> n7
    n3 --> n8
    n4 --> n0
    n4 --> n2
    n4 --> n6
    n4 --> n7
    n5 --> n0
    n5 --> n3
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n7 --> n0
    n7 --> n2
    n7 --> n3
    n7 --> n5
    n9 --> n0
    n9 --> n3
    n9 --> n5
    n9 --> n7
    n9 --> n8
    n9 --> n10
    n10 --> n0
    n10 --> n7
    n11 --> n0
    n11 --> n1
    n11 --> n2
    n11 --> n3
    n11 --> n4
    n11 --> n5
    n11 --> n6
    n11 --> n7
    n11 --> n8
    n11 --> n9
    n11 --> n10
    click n0 "../modules/models_task.md"
    click n1 "../modules/models_task_postponement.md"
    click n2 "../modules/schemas_task.md"
    click n3 "../modules/delivery_dependency_service.md"
    click n4 "../modules/task_bulk_operation_service.md"
    click n5 "../modules/task_domain_service.md"
    click n6 "../modules/task_root_blocker_service.md"
    click n7 "../modules/task_service.md"
    click n8 "../modules/time.md"
    click n9 "../modules/test_delivery_merge_prerequisites.md"
    click n10 "../modules/test_delivery_scenarios.md"
    click n11 "../modules/test_task_root_blocker.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [models_task_postponement](../modules/models_task_postponement.md) |
| Outbound | [schemas_task](../modules/schemas_task.md) |
| Outbound | [delivery_dependency_service](../modules/delivery_dependency_service.md) |
| Outbound | [task_bulk_operation_service](../modules/task_bulk_operation_service.md) |
| Outbound | [task_domain_service](../modules/task_domain_service.md) |
| Outbound | [task_root_blocker_service](../modules/task_root_blocker_service.md) |
| Outbound | [task_service](../modules/task_service.md) |
| Outbound | [time](../modules/time.md) |
| Outbound | [test_delivery_merge_prerequisites](../modules/test_delivery_merge_prerequisites.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `chain` | *(async)* `(db, scenario, *, dated_middle = True)` | — | Return (prerequisite, middle, last): last depends on middle, which depends on prerequisite. |
| `refusal` | *(async)* `(db, task)` | — | — |
| `start_blocker` | `(actions)` | — | — |
| `assert_root` | *(async)* `(db, middle, last, code, *, mentions)` | — | — |
| `test_stale_acceptance_on_closed_prerequisite_is_the_root` | *(async)* `(delivery_store)` | — | — |
| `test_unobserved_merge_is_the_root` | *(async)* `(delivery_store)` | — | — |
| `test_missing_dates_are_the_root` | *(async)* `(delivery_store)` | — | — |
| `test_unblocked_chain_ends_at_the_incomplete_task_and_does_not_change_what_blocks` | *(async)* `(delivery_store)` | — | — |
| `test_cycles_and_long_chains_end_the_walk` | *(async)* `(delivery_store)` | — | — |
| `three` | *(async)* `(db, scenario)` | — | (first, second, last): last depends on both first and second, in that order. |
| `test_branch_with_its_own_reason_beats_a_generic_leaf` | *(async)* `(delivery_store)` | — | — |
| `test_stopped_dependencies_are_their_own_reason` | *(async)* `(delivery_store, reason)` | `@pytest.mark.parametrize('reason', ['blocked', 'postponed', 'postponed_requirement', 'deferred', 'canceled'])` | — |
| `test_summary_dependency_descends_into_incomplete_children` | *(async)* `(delivery_store)` | — | — |
| `test_walk_runs_only_for_single_task_reads_and_refusals` | *(async)* `(delivery_store)` | — | — |
| `test_bulk_status_change_names_the_root_blocker` | *(async)* `(delivery_store)` | — | — |

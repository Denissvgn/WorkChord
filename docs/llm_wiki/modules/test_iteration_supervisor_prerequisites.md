# test_iteration_supervisor_prerequisites Module

**Path:** `backend/tests/test_iteration_supervisor_prerequisites.py`

## Description

Supervised publication rechecks the verified prerequisite merges its lane started from.

## Imports

| Source | Symbols |
|--------|---------|
| `app.services.delivery_dependency_service` | `DeliveryDependencyService` |
| `collections` | `Counter` |
| `json` | `json` |
| `pytest` | `pytest` |
| `tests.test_agent_discovery_report` | `frozen_working_day` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_iteration_publish` | `qualification_store` |
| `tests.test_iteration_supervisor` | `_arguments`, `_run_arguments`, `_status_arguments`, `_statuses`, `runner` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/delivery_dependency_service.py"]
    n1["backend/tests/test_agent_discovery_report.py"]
    n2["backend/tests/test_delivery_scenarios.py"]
    n3["backend/tests/test_iteration_publish.py"]
    n4["backend/tests/test_iteration_supervisor.py"]
    n5["backend/tests/test_iteration_supervisor_prerequisites.py"]
    n1 --> n2
    n3 --> n1
    n3 --> n2
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    click n0 "../modules/delivery_dependency_service.md"
    click n1 "../modules/test_agent_discovery_report.md"
    click n2 "../modules/test_delivery_scenarios.md"
    click n3 "../modules/test_iteration_publish.md"
    click n4 "../modules/test_iteration_supervisor.md"
    click n5 "../modules/test_iteration_supervisor_prerequisites.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [delivery_dependency_service](../modules/delivery_dependency_service.md) |
| Outbound | [test_agent_discovery_report](../modules/test_agent_discovery_report.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_iteration_publish](../modules/test_iteration_publish.md) |
| Outbound | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ready_edge` | `(merge, head = '1' * 40, branch = 'trunk')` | — | — |
| `decision` | `(runner, monkeypatch)` | `@pytest.fixture` | Serve a controlled prerequisite decision for the published task's route read only. |
| `test_unchanged_prerequisites_allow_publication` | *(async)* `(runner, decision)` | — | — |
| `test_changed_prerequisite_holds_publication_with_owner` | *(async)* `(runner, decision, effects, change)` | `@pytest.mark.parametrize('effects', [0, 1, 2])`, `@pytest.mark.parametrize('change', ['rework', 'different_merge', 'wrong_branch'])` | — |
| `test_failed_read_of_the_prerequisites_keeps_its_whole_route` | *(async)* `(runner, decision)` | — | — |
| `test_base_without_the_verified_merge_holds_publication` | *(async)* `(runner, decision)` | — | — |
| `test_malformed_prerequisite_merges_refuse_the_run` | *(async)* `(runner, decision)` | — | — |

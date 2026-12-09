# test_review_refusal_causes Module

**Path:** `backend/tests/test_review_refusal_causes.py`

## Description

A refused review accept keeps the specific cause and the next step that fits it.

## Imports

| Source | Symbols |
|--------|---------|
| `app.main` | `app` |
| `app.mcp_server` | `_structured_tool_error` |
| `app.models.delivery_dependency` | `DeliveryDependency` |
| `app.models.task` | `Task` |
| `app.refusal_next_steps` | `NEXT_STEPS`, `ReviewRefused`, `next_step_for` |
| `app.services.accepted_prerequisites` | `PrerequisitesNotClosed` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `app.services.task_domain_service` | `TaskDomainService` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pytest` | `pytest` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_schedule_follows_actual_dates` | `fixed_clock` |
| `tests.test_start_on_accepted_prerequisite` | `work` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/app/mcp_server.py"]
    n2["backend/app/models/delivery_dependency.py"]
    n3["backend/app/models/task.py"]
    n4["backend/app/refusal_next_steps.py"]
    n5["backend/app/services/accepted_prerequisites.py"]
    n6["backend/app/services/task_brief_service.py"]
    n7["backend/app/services/task_domain_service.py"]
    n8["backend/tests/test_delivery_scenarios.py"]
    n9["backend/tests/test_review_refusal_causes.py"]
    n10["backend/tests/test_schedule_follows_actual_dates.py"]
    n11["backend/tests/test_start_on_accepted_prerequisite.py"]
    n0 --> n1
    n0 --> n5
    n1 --> n4
    n2 --> n3
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n7 --> n3
    n7 --> n4
    n7 --> n6
    n8 --> n0
    n8 --> n3
    n9 --> n0
    n9 --> n1
    n9 --> n2
    n9 --> n3
    n9 --> n4
    n9 --> n5
    n9 --> n6
    n9 --> n7
    n9 --> n8
    n9 --> n10
    n9 --> n11
    n10 --> n0
    n10 --> n3
    n10 --> n8
    n11 --> n0
    n11 --> n2
    n11 --> n3
    n11 --> n5
    n11 --> n6
    n11 --> n7
    n11 --> n8
    n11 --> n10
    click n0 "../modules/app_main.md"
    click n1 "../modules/mcp_server.md"
    click n2 "../modules/models_delivery_dependency.md"
    click n3 "../modules/models_task.md"
    click n4 "../modules/refusal_next_steps.md"
    click n5 "../modules/accepted_prerequisites.md"
    click n6 "../modules/task_brief_service.md"
    click n7 "../modules/task_domain_service.md"
    click n8 "../modules/test_delivery_scenarios.md"
    click n9 "../modules/test_review_refusal_causes.md"
    click n10 "../modules/test_schedule_follows_actual_dates.md"
    click n11 "../modules/test_start_on_accepted_prerequisite.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [models_delivery_dependency](../modules/models_delivery_dependency.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [refusal_next_steps](../modules/refusal_next_steps.md) |
| Outbound | [accepted_prerequisites](../modules/accepted_prerequisites.md) |
| Outbound | [task_brief_service](../modules/task_brief_service.md) |
| Outbound | [task_domain_service](../modules/task_domain_service.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_schedule_follows_actual_dates](../modules/test_schedule_follows_actual_dates.md) |
| Outbound | [test_start_on_accepted_prerequisite](../modules/test_start_on_accepted_prerequisite.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `resolved_with_brief` | *(async)* `(db, scenario, title, *, progress = None, depends_on = ())` | — | — |
| `accept_refusal` | *(async)* `(db, task, **options)` | — | — |
| `test_work_that_is_not_resolved_leaf_work_is_refused_with_its_own_code` | *(async)* `(delivery_store)` | — | — |
| `test_unaccepted_delivery_prerequisites_are_refused_with_their_own_code` | *(async)* `(delivery_store)` | — | — |
| `test_evidence_recorded_for_an_earlier_brief_is_refused_as_stale` | *(async)* `(delivery_store)` | — | — |
| `test_a_criterion_without_completed_evidence_is_refused_as_missing` | *(async)* `(delivery_store)` | — | — |
| `test_open_prerequisites_keep_their_own_code_and_no_refusal_reports_missing_evidence_unless_it_is` | *(async)* `(delivery_store)` | — | — |
| `test_the_http_refusal_names_the_code_and_next_step_while_the_message_stays` | *(async)* `(delivery_store)` | — | — |
| `test_every_cause_has_its_own_next_step` | `(code)` | `@pytest.mark.parametrize('code', CODES + ('task_replaced',))` | — |
| `test_each_cause_has_a_different_next_step` | `()` | — | — |

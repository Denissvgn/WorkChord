# test_criterion_evidence_contract Module

**Path:** `backend/tests/test_criterion_evidence_contract.py`

## Description

Submission and authenticated history contracts share the UI's versioned fixture.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_server` |
| `app.main` | `app` |
| `app.models.agent` | `AgentActor`, `AgentTaskAssignment` |
| `app.models.task` | `Task` |
| `app.models.task_brief` | `TaskProgressRecord` |
| `app.schemas.task_brief` | `BriefWrite`, `TaskBrief` |
| `app.services.task_brief_service` | `TaskBriefService` |
| `datetime` | `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `sqlalchemy` | `select` |
| `tests` | `test_agent_discovery_report` |
| `tests.test_agent_discovery_report` | `begin_as_worker`, `frozen_working_day` |
| `tests.test_delivery_scenarios` | `delivery_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/main.py"]
    n1["backend/app/mcp_server.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/models/task.py"]
    n4["backend/app/models/task_brief.py"]
    n5["backend/app/schemas/task_brief.py"]
    n6["backend/app/services/task_brief_service.py"]
    n7["backend/tests/test_agent_discovery_report.py"]
    n8["backend/tests/test_criterion_evidence_contract.py"]
    n9["backend/tests/test_delivery_scenarios.py"]
    n0 --> n1
    n1 --> n2
    n2 --> n3
    n3 --> n2
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n7 --> n0
    n7 --> n2
    n7 --> n3
    n7 --> n9
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n6
    n8 --> n7
    n8 --> n9
    n9 --> n0
    n9 --> n3
    click n0 "../modules/app_main.md"
    click n1 "../modules/mcp_server.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/models_task.md"
    click n4 "../modules/models_task_brief.md"
    click n5 "../modules/schemas_task_brief.md"
    click n6 "../modules/task_brief_service.md"
    click n7 "../modules/test_agent_discovery_report.md"
    click n8 "../modules/test_criterion_evidence_contract.md"
    click n9 "../modules/test_delivery_scenarios.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [app_main](../modules/app_main.md) |
| Outbound | [mcp_server](../modules/mcp_server.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [models_task_brief](../modules/models_task_brief.md) |
| Outbound | [schemas_task_brief](../modules/schemas_task_brief.md) |
| Outbound | [task_brief_service](../modules/task_brief_service.md) |
| Outbound | [test_agent_discovery_report](../modules/test_agent_discovery_report.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_submitted_evidence_matches_rest_mcp_and_ui_fixture` | *(async)* `(delivery_store, frozen_working_day, monkeypatch)` | — | — |

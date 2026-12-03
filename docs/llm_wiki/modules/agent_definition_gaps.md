# agent_definition_gaps Module

**Path:** `backend/app/services/agent_definition_gaps.py`

## Description

Planned agent work that does not yet pass the agent definition check.

One rule with ``Task.agent_readiness``: the same criteria decide, and only the
definition criteria count. Dependencies, schedule dates, claims and runtime
status belong to later stages and never appear here. Human-assigned work is
never evaluated.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.models.task` | `Task`, `TaskStatus` |
| `app.models.team_member` | `TeamMember` |
| `app.schemas.iteration` | `AgentDefinitionBlocker`, `AgentDefinitionCriterion` |
| `app.services.agent_readiness` | `DEFINITION_CRITERION_KEYS`, `evaluate_agent_readiness` |
| `json` | `json` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/task.py"]
    n1["backend/app/models/team_member.py"]
    n2["backend/app/schemas/iteration.py"]
    n3["backend/app/services/agent_definition_gaps.py"]
    n4["backend/app/services/agent_readiness.py"]
    n5["backend/app/services/iteration_service.py"]
    n6["backend/tests/test_agent_definition_gaps.py"]
    n0 --> n1
    n1 --> n0
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n4 --> n0
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n6 --> n0
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n6 --> n5
    click n0 "../modules/models_task.md"
    click n1 "../modules/team_member.md"
    click n2 "../modules/schemas_iteration.md"
    click n3 "../modules/agent_definition_gaps.md"
    click n4 "../modules/agent_readiness.md"
    click n5 "../modules/iteration_service.md"
    click n6 "../modules/test_agent_definition_gaps.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_service](../modules/iteration_service.md) |
| Inbound | [test_agent_definition_gaps](../modules/test_agent_definition_gaps.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [schemas_iteration](../modules/schemas_iteration.md) |
| Outbound | [agent_readiness](../modules/agent_readiness.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `agent_definition_gaps` | *(async)* `(db: AsyncSession, iteration_id: int, included_ids) -> tuple[int, list[AgentDefinitionBlocker]]` | — | Count the planning leaves assigned to an agent row that fail the definition check, with a bounded list. |

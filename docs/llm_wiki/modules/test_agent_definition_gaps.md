# test_agent_definition_gaps Module

**Path:** `backend/tests/test_agent_definition_gaps.py`

## Description

Plan reports planned agent work that fails the agent definition check, from the task's own readiness rules.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_agent_tools` |
| `app.models.agent` | `AgentActor`, `AgentTaskAssignment` |
| `app.models.task` | `Task`, `TaskDependency` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.services.agent_definition_gaps` | `MAX_AGENT_DEFINITION_BLOCKERS` |
| `app.services.agent_readiness` | `evaluate_agent_readiness` |
| `app.services.iteration_service` | `IterationService` |
| `datetime` | `date` |
| `json` | `json` |
| `tests.test_profile_capacity` | `allocation`, `db_session` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_agent_tools.py"]
    n1["backend/app/models/agent.py"]
    n2["backend/app/models/task.py"]
    n3["backend/app/models/team_member.py"]
    n4["backend/app/services/agent_definition_gaps.py"]
    n5["backend/app/services/agent_readiness.py"]
    n6["backend/app/services/iteration_service.py"]
    n7["backend/tests/test_agent_definition_gaps.py"]
    n8["backend/tests/test_profile_capacity.py"]
    n0 --> n1
    n0 --> n6
    n1 --> n2
    n1 --> n3
    n2 --> n1
    n2 --> n3
    n3 --> n1
    n3 --> n2
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n5 --> n2
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n7 --> n8
    n8 --> n2
    n8 --> n3
    click n0 "../modules/mcp_agent_tools.md"
    click n1 "../modules/models_agent.md"
    click n2 "../modules/models_task.md"
    click n3 "../modules/team_member.md"
    click n4 "../modules/agent_definition_gaps.md"
    click n5 "../modules/agent_readiness.md"
    click n6 "../modules/iteration_service.md"
    click n7 "../modules/test_agent_definition_gaps.md"
    click n8 "../modules/test_profile_capacity.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [agent_definition_gaps](../modules/agent_definition_gaps.md) |
| Outbound | [agent_readiness](../modules/agent_readiness.md) |
| Outbound | [iteration_service](../modules/iteration_service.md) |
| Outbound | [test_profile_capacity](../modules/test_profile_capacity.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_task` | `(member: TeamMember, title: str, **fields) -> Task` | — | — |
| `_agent_row` | *(async)* `(db) -> TeamMember` | — | — |
| `_readiness` | *(async)* `(db, iteration_id)` | — | — |
| `test_missing_agent_label_is_reported_and_clears_when_labeled` | *(async)* `(db_session)` | — | — |
| `test_missing_brief_field_is_named` | *(async)* `(db_session)` | — | — |
| `test_only_real_agent_definition_gaps_count` | *(async)* `(db_session)` | — | — |
| `test_complete_agent_task_with_unavailable_runtime_is_not_a_definition_gap` | *(async)* `(db_session)` | — | — |
| `test_summary_stays_bounded_with_a_complete_count` | *(async)* `(db_session)` | — | — |
| `test_agent_surface_returns_the_same_blockers` | *(async)* `(db_session)` | — | — |

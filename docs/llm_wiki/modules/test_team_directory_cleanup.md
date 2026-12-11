# test_team_directory_cleanup Module

**Path:** `backend/tests/test_team_directory_cleanup.py`

## Description

The directory cleanup preserves people and commits the reviewed changes together.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentActor` |
| `app.models.capacity` | `ProfileAbsence` |
| `app.models.team_member` | `TeamMemberProfile` |
| `datetime` | `date` |
| `sqlalchemy` | `select` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/models/agent.py"]
    n1["backend/app/models/capacity.py"]
    n2["backend/app/models/team_member.py"]
    n3["backend/tests/test_delivery_scenarios.py"]
    n4["backend/tests/test_managed_authority.py"]
    n5["backend/tests/test_team_directory_cleanup.py"]
    n0 --> n2
    n2 --> n0
    n3 --> n2
    n4 --> n0
    n4 --> n3
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    click n0 "../modules/models_agent.md"
    click n1 "../modules/models_capacity.md"
    click n2 "../modules/team_member.md"
    click n3 "../modules/test_delivery_scenarios.md"
    click n4 "../modules/test_managed_authority.md"
    click n5 "../modules/test_team_directory_cleanup.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_capacity](../modules/models_capacity.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [test_delivery_scenarios](../modules/test_delivery_scenarios.md) |
| Outbound | [test_managed_authority](../modules/test_managed_authority.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `test_cleanup_preserves_people_and_refuses_a_stale_review` | *(async)* `(managed_store)` | — | — |
| `test_retained_absence_rolls_back_agent_disablement` | *(async)* `(managed_store)` | — | — |

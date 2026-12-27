# test_agent_dispatchability Module

**Path:** `backend/tests/test_agent_dispatchability.py`

## Description

Plan readiness names agent capacity rows that no agent can be dispatched for, from one shared rule.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.config` | `get_settings` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentTeamTopology`, `AgentTeamTopologyMember` |
| `app.models.identity` | `ProjectMembership`, `Principal` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile` |
| `app.schemas.task_routing` | `TaskRouting` |
| `app.services` | `task_routing_service` |
| `app.services.agent_dispatchability` | `ANY_TEAM`, `DispatchTeam`, `agent_row_dispatchability`, `profile_dispatchability` |
| `app.services.agent_service` | `hash_api_key` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.task_routing_service` | `routing_check_on_read` |
| `datetime` | `date` |
| `json` | `json` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |
| `tests.test_profile_capacity` | `allocation`, `db_session` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_agent_dispatchability.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/test_agent_dispatchability.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (1) |
| Outbound | `backend` (14) |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_topology` | `(key: str) -> AgentTeamTopology` | — | — |
| `_membership` | `(topology: AgentTeamTopology, actor: AgentActor, role: str = 'worker', **fields) -> AgentTeamTopologyMember` | — | — |
| `_actor` | `(name: str, profile: TeamMemberProfile \| None, **fields) -> AgentActor` | — | — |
| `_row` | `(iteration_id: int, name: str, profile: TeamMemberProfile) -> TeamMember` | — | — |
| `_work` | `(member: TeamMember, title: str, **fields) -> Task` | — | — |
| `_seed` | *(async)* `(db)` | — | Agent rows covering each case, one person row and one hybrid row, and a PM in the first team. |
| `_readiness` | *(async)* `(db, iteration_id, actor_id = None)` | — | — |
| `test_rows_without_a_dispatchable_agent_are_named_for_the_reading_team` | *(async)* `(db_session)` | — | — |
| `test_a_team_whose_rows_have_bound_active_agents_reports_none` | *(async)* `(db_session)` | — | — |
| `test_the_shared_rule_names_the_dispatchable_actors_and_each_reason` | *(async)* `(db_session)` | — | — |
| `_routed_task` | *(async)* `(factory, scenario)` | — | A PM in a team and a task on the scenario's row, readable by that PM's key. |
| `test_routing_check_and_readiness_are_readable_by_the_admin_and_the_team_pm` | *(async)* `(managed_store)` | — | — |
| `test_routing_check_on_read_needs_stored_routing_and_read_authority` | *(async)* `(db_session)` | — | — |
| `test_a_stored_routing_the_check_rejects_is_named_instead_of_failing_the_read` | *(async)* `(db_session, monkeypatch)` | — | — |
| `_bind_model` | *(async)* `(db, actor)` | — | — |
| `test_enforced_routing_requires_an_enabled_model_binding` | *(async)* `(db_session, monkeypatch)` | — | — |

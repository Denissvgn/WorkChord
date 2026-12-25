# test_task_model_choice Module

**Path:** `backend/tests/test_task_model_choice.py`

## Description

Model planning must pin an eligible actor without queueing work.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `Authority` |
| `app.commands` | `PlanningConflict` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentTaskAssignment` |
| `app.models.identity` | `Principal`, `WorkspaceAuthorityState` |
| `app.models.operating_teams` | `OperatingTeam`, `OperatingTeamMember` |
| `app.models.project` | `Project` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMember`, `TeamMemberProfile`, `TeamMember` |
| `app.services.task_model_choice` | `TaskModelChoiceService` |
| `app.services.team_eligibility` | `require_task_actor` |
| `asyncio` | `asyncio` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select`, `update`, `func` |
| `tests.test_agent_team_setup_qualification` | `provision_ready_topology` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_mcp_quota_card_tools` | `mcp_store`, `call`, `refusal` |
| `tests.test_supplier_quota` | `operator_key`, `OPERATOR` |
| `tests.test_task_routing_consistency` | `_client`, `create_task`, `routing_scope` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_task_model_choice.py"]
    n1 --> n0
    click n1 "../modules/test_task_model_choice.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `prepare` | *(async)* `(factory, scenario)` | — | — |
| `test_choice_preserves_exact_pair_without_dispatch_and_rechecks_team` | *(async)* `(delivery_store)` | — | — |
| `test_choice_requires_a_brief_and_preserves_a_live_assignment` | *(async)* `(delivery_store)` | — | — |
| `test_unassigned_choice_rechecks_quota_and_preserves_a_human` | *(async)* `(delivery_store)` | — | — |
| `test_connected_pm_can_review_over_http_and_save_once_via_mcp` | *(async)* `(mcp_store)` | `@pytest.mark.usefixtures('deployed_agent_skill_release')` | — |
| `test_two_competing_model_selections_save_exactly_one_pair` | *(async)* `(delivery_store)` | — | — |

# test_agent_team_removal Module

**Path:** `backend/tests/test_agent_team_removal.py`

## Description

Removing a damaged team uses its recorded members and held work.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry`, `AgentRun`, `AgentTaskAssignment`, `AgentTeamActionReceipt`, `AgentTeamApplyRun`, `AgentTeamManagedObject`, `AgentTeamTopology`, `AgentTeamTopologyMember`, `TaskEvent` |
| `app.models.task` | `Task` |
| `app.models.team_member` | `TeamMemberProfile` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.agent_team_setup` | `AgentTeamApplyRequest`, `AgentTeamConnectApplyRequest`, `AgentTeamConnectPlanRequest`, `AgentTeamMaster`, `AgentTeamPlanRequest`, `AgentTeamRuntimeAcknowledgement` |
| `app.services.agent_service` | `AgentService` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupConflictError`, `AgentTeamSetupService`, `_digest` |
| `app.services.execution_planning_window` | `PLANNING_ONLY_EDIT`, `assignment_matches`, `make_window` |
| `app.services.execution_reconciliation` | `_ack_at_begin` |
| `app.utils.time` | `utc_now` |
| `datetime` | `timedelta` |
| `json` | `json` |
| `pytest` | `pytest` |
| `sqlalchemy` | `select` |
| `tests.test_agent_team_setup` | `CapturingCredentialSink`, `operator` |
| `tests.test_delivery_scenarios` | `delivery_store` |
| `tests.test_managed_authority` | `client`, `managed_store` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/tests/test_agent_team_removal.py"]
    n1 --> n0
    click n1 "../modules/test_agent_team_removal.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `backend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 1 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `setup_request` | *(async)* `(service, manifest, revision = 0)` | — | — |
| `apply` | *(async)* `(service, request, key)` | — | — |
| `template` | *(async)* `(service, key)` | — | — |
| `test_archived_team_members_can_be_removed_or_replaced_without_reviving_the_actor` | *(async)* `(managed_store, deployed_agent_skill_release, scoped)` | `@pytest.mark.parametrize('scoped', [False, True], ids=['manifest', 'connect'])` | — |
| `test_removal_of_invalid_team_releases_its_work_and_allows_replacement` | *(async)* `(managed_store, deployed_agent_skill_release, planning_edit)` | `@pytest.mark.parametrize('planning_edit', [False, True])` | — |
| `test_removal_can_clear_an_empty_invalid_team` | *(async)* `(managed_store)` | — | — |

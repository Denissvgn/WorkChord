# AgentTeamPlanRequest

**Location:** `backend/app/schemas/agent_team_setup.py:847`
**Kind:** Pydantic model
**Bases:** `AgentTeamSetupModel`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

The request to preview a team manifest: the manifest, the topology revision the caller expects, and optionally `expected_topology_key`, the key of the team the caller means to change. A draft naming another topology than the expected key, or an expected existing team (revision above 0) whose key matches no topology, is refused with a 409 `agent_team_topology_identity_mismatch`; a changed revision of the named topology stays `agent_team_topology_revision_conflict`. The Advanced manifest workflow sends both; the setup script sends only the revision.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `manifest` | `AgentTeamMaster` | `manifest` | Yes | No | — | — | — | — |
| `expected_topology_revision` | `int` | `expected_topology_revision` | Yes | No | — | ge=0 | — | — |
| `expected_topology_key` | `str \| None` | `expected_topology_key` | No | Yes | `None` | max_length=100; pattern=unknown (STABLE_KEY_PATTERN) | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamPlanRequest (backend/app/schemas/agent_team_setup.py)"]
    n1["AgentTeamSetupModel (backend/app/schemas/agent_team_setup.py)"]
    n2["_seed_team (backend/app/cli/demo_workspace.py)"]
    n3["plan_agent_team_reconciliation (backend/app/routers/agent.py)"]
    n4["AgentTeamSetupService.apply (backend/app/services/agent_team_setup_service.py)"]
    n5["AgentTeamSetupService.plan (backend/app/services/agent_team_setup_service.py)"]
    n6["test_deployed_catalog_supports_validation_and_bound_planning (backend/tests/test_agent_team_catalog.py)"]
    n7["_apply_example (backend/tests/test_agent_team_setup.py)"]
    n8["_apply_plan (backend/tests/test_agent_team_setup.py)"]
    n9["team_with_unconfirmed_delivery (backend/tests/test_agent_team_setup.py)"]
    n10["test_a_confirmation_is_forgotten_once_its_scope_is_removed_outside_team_setup (backend/tests/test_agent_team_setup.py)"]
    n11["test_a_confirmed_keep_of_a_pm_members_work_execute_is_refused (backend/tests/test_agent_team_setup.py)"]
    n12["test_a_confirmed_keep_of_an_unchanged_members_privileged_extras_is_remembered_until_revoked (backend/tests/test_agent_team_setup.py)"]
    n13["test_a_member_on_a_persons_profile_is_refused_by_validation_plan_and_apply (backend/tests/test_agent_team_setup.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n1 "../modules/agent_team_setup.md"
    click n2 "../modules/demo_workspace.md"
    click n3 "../modules/routers_agent.md"
    click n4 "../modules/agent_team_setup_service.md"
    click n5 "../modules/agent_team_setup_service.md"
    click n6 "../modules/test_agent_team_catalog.md"
    click n7 "../modules/test_agent_team_setup.md"
    click n8 "../modules/test_agent_team_setup.md"
    click n9 "../modules/test_agent_team_setup.md"
    click n10 "../modules/test_agent_team_setup.md"
    click n11 "../modules/test_agent_team_setup.md"
    click n12 "../modules/test_agent_team_setup.md"
    click n13 "../modules/test_agent_team_setup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 0 | `expected_topology_key`, `expected_topology_revision`, `manifest` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentTeamSetupModel` | [agent_team_setup](../modules/agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_team` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
| `plan_agent_team_reconciliation` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService.apply` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.plan` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `test_deployed_catalog_supports_validation_and_bound_planning` | call | [test_agent_team_catalog](../modules/test_agent_team_catalog.md) | 1 |
| `_apply_example` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `_apply_plan` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `team_with_unconfirmed_delivery` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_a_confirmation_is_forgotten_once_its_scope_is_removed_outside_team_setup` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 3 |
| `test_a_confirmed_keep_of_a_pm_members_work_execute_is_refused` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_a_confirmed_keep_of_an_unchanged_members_privileged_extras_is_remembered_until_revoked` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 2 |
| `test_a_member_on_a_persons_profile_is_refused_by_validation_plan_and_apply` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |

> References: showing 12 of 44 logical references; 32 omitted by the 12-row generated summary limit.

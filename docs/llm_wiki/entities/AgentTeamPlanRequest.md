# AgentTeamPlanRequest

**Location:** `backend/app/schemas/agent_team_setup.py:819`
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
    n2["plan_agent_team_reconciliation (backend/app/routers/agent.py)"]
    n3["AgentTeamSetupService.apply (backend/app/services/agent_team_setup_service.py)"]
    n4["AgentTeamSetupService.plan (backend/app/services/agent_team_setup_service.py)"]
    n5["test_deployed_catalog_supports_validation_and_bound_planning (backend/tests/test_agent_team_catalog.py)"]
    n6["_apply_example (backend/tests/test_agent_team_setup.py)"]
    n7["test_confirmed_identity_replacement_disables_old_actor (backend/tests/test_agent_team_setup.py)"]
    n8["test_fresh_apply_replay_onboarding_and_runtime_readiness (backend/tests/test_agent_team_setup.py)"]
    n9["test_plan_after_a_real_revision_change_is_a_revision_conflict (backend/tests/test_agent_team_setup.py)"]
    n10["test_plan_for_another_topology_key_is_an_identity_mismatch_not_a_stale_revision (backend/tests/test_agent_team_setup.py)"]
    n11["test_plan_for_the_configured_team_key_uses_its_current_revision (backend/tests/test_agent_team_setup.py)"]
    n12["test_template_on_a_configured_team_names_that_team (backend/tests/test_agent_team_setup.py)"]
    n13["test_topologies_share_catalog_and_profile_references_not_identities (backend/tests/test_agent_team_setup.py)"]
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
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/agent_team_setup_service.md"
    click n4 "../modules/agent_team_setup_service.md"
    click n5 "../modules/test_agent_team_catalog.md"
    click n6 "../modules/test_agent_team_setup.md"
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
| `plan_agent_team_reconciliation` | type_reference | [routers_agent](../modules/routers_agent.md) | — |
| `AgentTeamSetupService.apply` | call | [agent_team_setup_service](../modules/agent_team_setup_service.md) | 1 |
| `AgentTeamSetupService.plan` | type_reference | [agent_team_setup_service](../modules/agent_team_setup_service.md) | — |
| `test_deployed_catalog_supports_validation_and_bound_planning` | call | [test_agent_team_catalog](../modules/test_agent_team_catalog.md) | 1 |
| `_apply_example` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_confirmed_identity_replacement_disables_old_actor` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 2 |
| `test_fresh_apply_replay_onboarding_and_runtime_readiness` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_plan_after_a_real_revision_change_is_a_revision_conflict` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_plan_for_another_topology_key_is_an_identity_mismatch_not_a_stale_revision` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 3 |
| `test_plan_for_the_configured_team_key_uses_its_current_revision` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_template_on_a_configured_team_names_that_team` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_topologies_share_catalog_and_profile_references_not_identities` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |

> References: showing 12 of 25 logical references; 13 omitted by the 12-row generated summary limit.

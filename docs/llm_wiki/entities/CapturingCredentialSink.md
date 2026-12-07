# CapturingCredentialSink

**Location:** `backend/tests/test_agent_team_setup.py:73`
**Kind:** Class
**Bases:** —
**Module:** [test_agent_team_setup](../modules/test_agent_team_setup.md)

## Description

_Auto-generated from `CapturingCredentialSink` in `backend/tests/test_agent_team_setup.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `() -> None` | — | — |
| `deliver` | *(async)* `(*, credential_ref: str, actor_key: str, actor_name: str, api_key: str) -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CapturingCredentialSink (backend/tests/test_agent_team_setup.py)"]
    n1["SameReceiptSink (backend/tests/test_agent_team_runtime_identity.py)"]
    n2["FailingOnceCredentialSink (backend/tests/test_agent_team_setup.py)"]
    n3["FailingForOneMemberSink (backend/tests/test_agent_team_setup_stored_contract.py)"]
    n4["backend/tests/test_agent_team_runtime_identity.py"]
    n5["_apply_example (backend/tests/test_agent_team_setup.py)"]
    n6["test_confirmed_identity_replacement_disables_old_actor (backend/tests/test_agent_team_setup.py)"]
    n7["test_fresh_apply_replay_onboarding_and_runtime_readiness (backend/tests/test_agent_team_setup.py)"]
    n8["test_starting_points_offer_a_valid_catalog_filled_template_and_the_applied_manifest (backend/tests/test_agent_team_setup.py)"]
    n9["test_topologies_share_catalog_and_profile_references_not_identities (backend/tests/test_agent_team_setup.py)"]
    n10["provision_ready_topology (backend/tests/test_agent_team_setup_qualification.py)"]
    n11["test_mixed_pin_plan_apply_and_runtime_ack_use_authenticated_rest_contract (backend/tests/test_agent_team_setup_qualification.py)"]
    n12["test_mixed_verified_package_upgrade_preserves_unrelated_acknowledgements (backend/tests/test_agent_team_setup_qualification.py)"]
    n13["test_package_pin_blocker_is_scoped_to_its_member (backend/tests/test_agent_team_setup_qualification.py)"]
    n14["test_partial_apply_keeps_unapproved_pin_and_handoff_effective (backend/tests/test_agent_team_setup_qualification.py)"]
    n15["test_setup_scenario_03_runtime_handoff_failure_resumes_in_place (backend/tests/test_agent_team_setup_qualification.py)"]
    n1 --> n0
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
    n14 --> n0
    n15 --> n0
    click n0 "../modules/test_agent_team_setup.md"
    click n1 "../modules/test_agent_team_runtime_identity.md"
    click n2 "../modules/test_agent_team_setup.md"
    click n3 "../modules/test_agent_team_setup_stored_contract.md"
    click n4 "../modules/test_agent_team_runtime_identity.md"
    click n5 "../modules/test_agent_team_setup.md"
    click n6 "../modules/test_agent_team_setup.md"
    click n7 "../modules/test_agent_team_setup.md"
    click n8 "../modules/test_agent_team_setup.md"
    click n9 "../modules/test_agent_team_setup.md"
    click n10 "../modules/test_agent_team_setup_qualification.md"
    click n11 "../modules/test_agent_team_setup_qualification.md"
    click n12 "../modules/test_agent_team_setup_qualification.md"
    click n13 "../modules/test_agent_team_setup_qualification.md"
    click n14 "../modules/test_agent_team_setup_qualification.md"
    click n15 "../modules/test_agent_team_setup_qualification.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_agent_team_setup](../modules/test_agent_team_setup.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `SameReceiptSink` | [test_agent_team_runtime_identity](../modules/test_agent_team_runtime_identity.md) |
| Subclass | `FailingOnceCredentialSink` | [test_agent_team_setup](../modules/test_agent_team_setup.md) |
| Subclass | `FailingForOneMemberSink` | [test_agent_team_setup_stored_contract](../modules/test_agent_team_setup_stored_contract.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_agent_team_runtime_identity` | import | [test_agent_team_runtime_identity](../modules/test_agent_team_runtime_identity.md) | — |
| `_apply_example` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_confirmed_identity_replacement_disables_old_actor` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_fresh_apply_replay_onboarding_and_runtime_readiness` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_starting_points_offer_a_valid_catalog_filled_template_and_the_applied_manifest` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_topologies_share_catalog_and_profile_references_not_identities` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `provision_ready_topology` | call | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) | 1 |
| `test_mixed_pin_plan_apply_and_runtime_ack_use_authenticated_rest_contract` | call | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) | 1 |
| `test_mixed_verified_package_upgrade_preserves_unrelated_acknowledgements` | call | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) | 1 |
| `test_package_pin_blocker_is_scoped_to_its_member` | call | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) | 1 |
| `test_partial_apply_keeps_unapproved_pin_and_handoff_effective` | call | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) | 1 |
| `test_setup_scenario_03_runtime_handoff_failure_resumes_in_place` | call | [test_agent_team_setup_qualification](../modules/test_agent_team_setup_qualification.md) | 1 |

> References: showing 12 of 23 logical references; 11 omitted by the 12-row generated summary limit.

# CapturingCredentialSink

**Location:** `backend/tests/test_agent_team_setup.py:81`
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
    n4["test_archived_team_members_can_be_removed_or_replaced_without_reviving_the_actor (backend/tests/test_agent_team_removal.py)"]
    n5["test_removal_of_invalid_team_releases_its_work_and_allows_replacement (backend/tests/test_agent_team_removal.py)"]
    n6["backend/tests/test_agent_team_runtime_identity.py"]
    n7["_apply_example (backend/tests/test_agent_team_setup.py)"]
    n8["test_a_member_on_a_persons_profile_is_refused_by_validation_plan_and_apply (backend/tests/test_agent_team_setup.py)"]
    n9["test_adoption_keeps_read_extras_and_drops_unconfirmed_privileged_ones (backend/tests/test_agent_team_setup.py)"]
    n10["test_confirmed_identity_replacement_disables_old_actor (backend/tests/test_agent_team_setup.py)"]
    n11["test_connect_bootstraps_one_pm_and_then_adds_a_worker (backend/tests/test_agent_team_setup.py)"]
    n12["test_connect_existing_directory_identity_and_never_provision_from_a_roster (backend/tests/test_agent_team_setup.py)"]
    n13["test_fresh_apply_replay_onboarding_and_runtime_readiness (backend/tests/test_agent_team_setup.py)"]
    n14["test_named_teams_keep_their_handoffs_and_remove_only_the_reviewed_waiting_member (backend/tests/test_agent_team_setup.py)"]
    n15["test_starting_points_offer_a_neutral_catalog_filled_template (backend/tests/test_agent_team_setup.py)"]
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
    click n4 "../modules/test_agent_team_removal.md"
    click n5 "../modules/test_agent_team_removal.md"
    click n6 "../modules/test_agent_team_runtime_identity.md"
    click n7 "../modules/test_agent_team_setup.md"
    click n8 "../modules/test_agent_team_setup.md"
    click n9 "../modules/test_agent_team_setup.md"
    click n10 "../modules/test_agent_team_setup.md"
    click n11 "../modules/test_agent_team_setup.md"
    click n12 "../modules/test_agent_team_setup.md"
    click n13 "../modules/test_agent_team_setup.md"
    click n14 "../modules/test_agent_team_setup.md"
    click n15 "../modules/test_agent_team_setup.md"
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
| `test_archived_team_members_can_be_removed_or_replaced_without_reviving_the_actor` | call | [test_agent_team_removal](../modules/test_agent_team_removal.md) | 2 |
| `test_removal_of_invalid_team_releases_its_work_and_allows_replacement` | call | [test_agent_team_removal](../modules/test_agent_team_removal.md) | 1 |
| `test_agent_team_runtime_identity` | import | [test_agent_team_runtime_identity](../modules/test_agent_team_runtime_identity.md) | — |
| `_apply_example` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_a_member_on_a_persons_profile_is_refused_by_validation_plan_and_apply` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_adoption_keeps_read_extras_and_drops_unconfirmed_privileged_ones` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_confirmed_identity_replacement_disables_old_actor` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_connect_bootstraps_one_pm_and_then_adds_a_worker` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_connect_existing_directory_identity_and_never_provision_from_a_roster` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_fresh_apply_replay_onboarding_and_runtime_readiness` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_named_teams_keep_their_handoffs_and_remove_only_the_reviewed_waiting_member` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `test_starting_points_offer_a_neutral_catalog_filled_template` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |

> References: showing 12 of 30 logical references; 18 omitted by the 12-row generated summary limit.

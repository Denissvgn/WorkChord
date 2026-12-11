# FailingOnceCredentialSink

**Location:** `backend/tests/test_agent_team_setup.py:102`
**Kind:** Class
**Bases:** `CapturingCredentialSink`
**Module:** [test_agent_team_setup](../modules/test_agent_team_setup.md)

## Description

_Auto-generated from `FailingOnceCredentialSink` in `backend/tests/test_agent_team_setup.py`._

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
    n0["FailingOnceCredentialSink (backend/tests/test_agent_team_setup.py)"]
    n1["CapturingCredentialSink (backend/tests/test_agent_team_setup.py)"]
    n2["team_with_unconfirmed_delivery (backend/tests/test_agent_team_setup.py)"]
    n3["test_uncertain_delivery_requires_explicit_new_reference_recovery (backend/tests/test_agent_team_setup.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/test_agent_team_setup.md"
    click n1 "../modules/test_agent_team_setup.md"
    click n2 "../modules/test_agent_team_setup.md"
    click n3 "../modules/test_agent_team_setup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_agent_team_setup](../modules/test_agent_team_setup.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `CapturingCredentialSink` | [test_agent_team_setup](../modules/test_agent_team_setup.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `team_with_unconfirmed_delivery` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |
| `team_with_unconfirmed_delivery` | type_reference | [test_agent_team_setup](../modules/test_agent_team_setup.md) | — |
| `test_uncertain_delivery_requires_explicit_new_reference_recovery` | call | [test_agent_team_setup](../modules/test_agent_team_setup.md) | 1 |

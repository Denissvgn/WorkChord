# ManifestRuleError

**Location:** `backend/app/schemas/agent_team_setup.py:125`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

A manifest or request rule broken, with a stable ``code`` so a client can word it in the reader's language.

The 422 body keeps the usual ``type``, ``loc`` and ``msg`` of the item and adds ``code`` and ``params`` beside them;
``msg`` stays the English sentence for every other client. A team setup 400 lists the same items in
``detail.errors``. Every code raised is listed once: in config/agent-team-schema-error-codes.json when the setup
page words it, otherwise in config/agent-team-request-error-codes.json.
backend/tests/test_agent_team_manifest_codes.py keeps the lists equal to the codes raised.

Parameters carry ids, counts, field names, paths, kinds and limits, never a value a user typed.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(code: str, message: str, **params: Any) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ManifestRuleError (backend/app/schemas/agent_team_setup.py)"]
    n1["ValueError"]
    n2["backend/app/routers/agent.py"]
    n3["AgentPlanningCommandContext.validate_log_safe_text (backend/app/schemas/agent_planning.py)"]
    n4["_ensure_secret_free (backend/app/schemas/agent_team_setup.py)"]
    n5["_normalize_unique_keys (backend/app/schemas/agent_team_setup.py)"]
    n6["_validate_reference (backend/app/schemas/agent_team_setup.py)"]
    n7["AgentTeamApplyRequest.confirmations_are_approved (backend/app/schemas/agent_team_setup.py)"]
    n8["AgentTeamConnectPlanRequest.validate_additional_pm (backend/app/schemas/agent_team_setup.py)"]
    n9["AgentTeamMaster.normalize_required_features (backend/app/schemas/agent_team_setup.py)"]
    n10["AgentTeamMaster.validate_complete_topology (backend/app/schemas/agent_team_setup.py)"]
    n11["AgentTeamMaster.validate_server_url (backend/app/schemas/agent_team_setup.py)"]
    n12["AgentTeamMemberSpec.normalize_declared_tool_tags (backend/app/schemas/agent_team_setup.py)"]
    n13["AgentTeamMemberSpec.normalize_model_binding_keys (backend/app/schemas/agent_team_setup.py)"]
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
    click n2 "../modules/routers_agent.md"
    click n3 "../modules/schemas_agent_planning.md"
    click n4 "../modules/agent_team_setup.md"
    click n5 "../modules/agent_team_setup.md"
    click n6 "../modules/agent_team_setup.md"
    click n7 "../modules/agent_team_setup.md"
    click n8 "../modules/agent_team_setup.md"
    click n9 "../modules/agent_team_setup.md"
    click n10 "../modules/agent_team_setup.md"
    click n11 "../modules/agent_team_setup.md"
    click n12 "../modules/agent_team_setup.md"
    click n13 "../modules/agent_team_setup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_team_setup](../modules/agent_team_setup.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent` | import | [routers_agent](../modules/routers_agent.md) | — |
| `AgentPlanningCommandContext.validate_log_safe_text` | call | [schemas_agent_planning](../modules/schemas_agent_planning.md) | 1 |
| `_ensure_secret_free` | call | [agent_team_setup](../modules/agent_team_setup.md) | 4 |
| `_normalize_unique_keys` | call | [agent_team_setup](../modules/agent_team_setup.md) | 1 |
| `_validate_reference` | call | [agent_team_setup](../modules/agent_team_setup.md) | 4 |
| `AgentTeamApplyRequest.confirmations_are_approved` | call | [agent_team_setup](../modules/agent_team_setup.md) | 1 |
| `AgentTeamConnectPlanRequest.validate_additional_pm` | call | [agent_team_setup](../modules/agent_team_setup.md) | 2 |
| `AgentTeamMaster.normalize_required_features` | call | [agent_team_setup](../modules/agent_team_setup.md) | 1 |
| `AgentTeamMaster.validate_complete_topology` | call | [agent_team_setup](../modules/agent_team_setup.md) | 9 |
| `AgentTeamMaster.validate_server_url` | call | [agent_team_setup](../modules/agent_team_setup.md) | 1 |
| `AgentTeamMemberSpec.normalize_declared_tool_tags` | call | [agent_team_setup](../modules/agent_team_setup.md) | 4 |
| `AgentTeamMemberSpec.normalize_model_binding_keys` | call | [agent_team_setup](../modules/agent_team_setup.md) | 2 |

> References: showing 12 of 18 logical references; 6 omitted by the 12-row generated summary limit.

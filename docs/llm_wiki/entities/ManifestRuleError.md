# ManifestRuleError

**Location:** `backend/app/schemas/agent_team_setup.py:124`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [agent_team_setup](../modules/agent_team_setup.md)

## Description

A manifest rule broken, with a stable ``code`` so the setup page can word it in the reader's language.

The 422 body keeps the usual ``type``, ``loc`` and ``msg`` of the item and adds ``code`` and ``params`` beside them;
``msg`` stays the English sentence for every other client. The codes are listed in
config/agent-team-schema-error-codes.json, which backend/tests/test_agent_team_manifest_codes.py keeps equal to
the codes raised here.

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
    n2["_normalize_unique_keys (backend/app/schemas/agent_team_setup.py)"]
    n3["_validate_reference (backend/app/schemas/agent_team_setup.py)"]
    n4["AgentTeamMaster.normalize_required_features (backend/app/schemas/agent_team_setup.py)"]
    n5["AgentTeamMaster.validate_complete_topology (backend/app/schemas/agent_team_setup.py)"]
    n6["AgentTeamMaster.validate_server_url (backend/app/schemas/agent_team_setup.py)"]
    n7["AgentTeamMemberSpec.normalize_declared_tool_tags (backend/app/schemas/agent_team_setup.py)"]
    n8["AgentTeamMemberSpec.normalize_model_binding_keys (backend/app/schemas/agent_team_setup.py)"]
    n9["AgentTeamMemberSpec.validate_role_compatibility (backend/app/schemas/agent_team_setup.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/agent_team_setup.md"
    click n2 "../modules/agent_team_setup.md"
    click n3 "../modules/agent_team_setup.md"
    click n4 "../modules/agent_team_setup.md"
    click n5 "../modules/agent_team_setup.md"
    click n6 "../modules/agent_team_setup.md"
    click n7 "../modules/agent_team_setup.md"
    click n8 "../modules/agent_team_setup.md"
    click n9 "../modules/agent_team_setup.md"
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
| `_normalize_unique_keys` | call | [agent_team_setup](../modules/agent_team_setup.md) | 1 |
| `_validate_reference` | call | [agent_team_setup](../modules/agent_team_setup.md) | 3 |
| `AgentTeamMaster.normalize_required_features` | call | [agent_team_setup](../modules/agent_team_setup.md) | 1 |
| `AgentTeamMaster.validate_complete_topology` | call | [agent_team_setup](../modules/agent_team_setup.md) | 9 |
| `AgentTeamMaster.validate_server_url` | call | [agent_team_setup](../modules/agent_team_setup.md) | 1 |
| `AgentTeamMemberSpec.normalize_declared_tool_tags` | call | [agent_team_setup](../modules/agent_team_setup.md) | 4 |
| `AgentTeamMemberSpec.normalize_model_binding_keys` | call | [agent_team_setup](../modules/agent_team_setup.md) | 2 |
| `AgentTeamMemberSpec.validate_role_compatibility` | call | [agent_team_setup](../modules/agent_team_setup.md) | 3 |

# ContractRuleError

**Location:** `backend/app/autonomy/canonical.py:103`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [autonomy_canonical](../modules/autonomy_canonical.md)

## Description

A contract broke a size or secrecy rule; ``rule`` and ``details`` name it without the message.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message: str, *, rule: str, **details: Any) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ContractRuleError (backend/app/autonomy/canonical.py)"]
    n1["ValueError"]
    n2["SecretMaterialError (backend/app/autonomy/canonical.py)"]
    n3["backend/app/schemas/agent_team_setup.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/autonomy_canonical.md"
    click n2 "../modules/autonomy_canonical.md"
    click n3 "../modules/agent_team_setup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [autonomy_canonical](../modules/autonomy_canonical.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |
| Subclass | `SecretMaterialError` | [autonomy_canonical](../modules/autonomy_canonical.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agent_team_setup` | import | [agent_team_setup](../modules/agent_team_setup.md) | — |

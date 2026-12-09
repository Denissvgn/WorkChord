# IntendedModel

**Location:** `frontend/src/features/agentTeamSetup/connectAgent.ts:328`
**Kind:** Interface
**Bases:** —
**Module:** [connectAgent](../modules/connectAgent.md)

## Description

The model a member's handoff intends: the default binding's catalog key, with its name (from `catalogModelName`,
so it carries the effort) and provider when the catalog names it, null when it does not. It is configured intent,
not evidence of what the runtime runs, and the catalog alias is not necessarily the runtime's model identifier.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `key` | `string` | Yes | — | — |
| `name` | `string \| null` | Yes | — | — |
| `provider` | `string \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IntendedModel (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n1["frontend/src/components/team/ConnectionSteps.tsx"]
    n2["withIntendedModel (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/connectAgent.md"
    click n1 "../modules/ConnectionSteps.md"
    click n2 "../modules/connectAgent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [connectAgent](../modules/connectAgent.md) | 0 | `key`, `name`, `provider` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectionSteps` | import | [ConnectionSteps](../modules/ConnectionSteps.md) | — |
| `withIntendedModel` | type_reference | [connectAgent](../modules/connectAgent.md) | — |

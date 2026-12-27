# RuleItem

**Location:** `frontend/src/features/agentTeamSetup/manifestLocations.ts:157`
**Kind:** Interface
**Bases:** —
**Module:** [manifestLocations](../modules/manifestLocations.md)

## Description

One broken rule as the server names it: in a 422 `detail`, a 400 `detail.errors` or a refused connection.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `path` | `string` | Yes | — | — |
| `serverMessage` | `string` | Yes | — | — |
| `type` | `unknown` | Yes | — | — |
| `code` | `string \| null` | Yes | — | — |
| `params` | `unknown` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RuleItem (frontend/src/features/agentTeamSetup/manifestLocations.ts)"]
    n1["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n2["ruleItems (frontend/src/features/agentTeamSetup/manifestLocations.ts)"]
    n3["ruleText (frontend/src/features/agentTeamSetup/manifestLocations.ts)"]
    n4["describeRuleItems (frontend/src/features/agentTeamSetup/requestFailure.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/manifestLocations.md"
    click n1 "../modules/connectAgent.md"
    click n2 "../modules/manifestLocations.md"
    click n3 "../modules/manifestLocations.md"
    click n4 "../modules/requestFailure.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [manifestLocations](../modules/manifestLocations.md) | 0 | `code`, `params`, `path`, `serverMessage`, `type` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `connectAgent` | import | [connectAgent](../modules/connectAgent.md) | — |
| `ruleItems` | type_reference | [manifestLocations](../modules/manifestLocations.md) | — |
| `ruleText` | type_reference | [manifestLocations](../modules/manifestLocations.md) | — |
| `describeRuleItems` | type_reference | [requestFailure](../modules/requestFailure.md) | — |

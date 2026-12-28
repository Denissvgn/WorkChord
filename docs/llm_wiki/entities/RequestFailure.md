# RequestFailure

**Location:** `frontend/src/features/agentTeamSetup/requestFailure.ts:10`
**Kind:** Interface
**Bases:** —
**Module:** [requestFailure](../modules/requestFailure.md)

## Description

What the page shows for a team request that failed.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `lines` | `string[]` | Yes | — | — |
| `codes` | `string[]` | Yes | — | — |
| `messages` | `string[]` | Yes | — | — |
| `unknownOutcome` | `boolean` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RequestFailure (frontend/src/features/agentTeamSetup/requestFailure.ts)"]
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n2["RequestFailureText (frontend/src/components/team/RequestFailureText.tsx)"]
    n3["describeRequestFailure (frontend/src/features/agentTeamSetup/requestFailure.ts)"]
    n4["describeRuleItems (frontend/src/features/agentTeamSetup/requestFailure.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/requestFailure.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/RequestFailureText.md"
    click n3 "../modules/requestFailure.md"
    click n4 "../modules/requestFailure.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [requestFailure](../modules/requestFailure.md) | 0 | `codes`, `lines`, `messages`, `unknownOutcome` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectAgentSteps` | import | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | — |
| `RequestFailureText` | type_reference | [RequestFailureText](../modules/RequestFailureText.md) | — |
| `describeRequestFailure` | type_reference | [requestFailure](../modules/requestFailure.md) | — |
| `describeRuleItems` | type_reference | [requestFailure](../modules/requestFailure.md) | — |

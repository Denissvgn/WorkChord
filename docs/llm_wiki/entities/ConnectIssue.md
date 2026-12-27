# ConnectIssue

**Location:** `frontend/src/features/agentTeamSetup/connectAgent.ts:404`
**Kind:** Interface
**Bases:** —
**Module:** [connectAgent](../modules/connectAgent.md)

## Description

`member` names the agent a plan blocker is about, when the plan identifies one.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `step` | `number` | Yes | — | — |
| `reason` | `ConnectIssueReason` | Yes | — | — |
| `code` | `string` | Yes | — | — |
| `member` | `string` | No | — | — |
| `memberKey` | `string` | No | — | — |
| `skillPackage` | `Pick<AgentTeamSkillPackage, 'name' \| 'version'>` | No | — | — |
| `error` | `unknown` | No | — | — |
| `item` | `RuleItem` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ConnectIssue (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n2["connectIssue (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/connectAgent.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/connectAgent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [connectAgent](../modules/connectAgent.md) | 0 | `code`, `error`, `item`, `member`, `memberKey`, `reason`, `skillPackage`, `step` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ConnectAgentSteps` | import | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) | — |
| `connectIssue` | type_reference | [connectAgent](../modules/connectAgent.md) | — |

# AgentTeamSkillPackage

**Location:** `frontend/src/types/agent.ts:1001`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamSkillPackage` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `name` | `string` | Yes | — | — |
| `version` | `string` | Yes | — | — |
| `sha256` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamSkillPackage (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/team/TeamManifestForm.tsx"]
    n2["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/TeamManifestForm.md"
    click n2 "../modules/connectAgent.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `name`, `sha256`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TeamManifestForm` | import | [TeamManifestForm](../modules/TeamManifestForm.md) | — |
| `connectAgent` | import | [connectAgent](../modules/connectAgent.md) | — |

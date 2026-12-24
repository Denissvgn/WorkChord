# AgentProfileSkillCatalogItem

**Location:** `frontend/src/types/agent.ts:164`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentProfileSkillCatalogItem` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `skill_key` | `string` | Yes | — | — |
| `skill_name` | `string` | Yes | — | — |
| `category` | `string` | Yes | — | — |
| `keywords` | `string[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentProfileSkillCatalogItem (frontend/src/types/agent.ts)"]
    n1["frontend/src/components/agent/ReviewerFeasibilityPanel.tsx"]
    n2["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/ReviewerFeasibilityPanel.md"
    click n2 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `category`, `keywords`, `skill_key`, `skill_name` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ReviewerFeasibilityPanel` | import | [ReviewerFeasibilityPanel](../modules/ReviewerFeasibilityPanel.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |

# AgentTeamStartingPoints

**Location:** `frontend/src/types/agent.ts:1072`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `AgentTeamStartingPoints` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `existing_actors_only` | `boolean` | No | — | — |
| `current` | `AgentTeamMaster \| null` | Yes | — | — |
| `template` | `AgentTeamMaster` | Yes | — | — |
| `archive_cleanup` | <pre><code>&#123;&#10;        topology&#95;revision&#58; number&#59;&#10;        actor&#95;ids&#58; number&#91;&#93;&#59;&#10;        manifest&#58; AgentTeamMaster &#124; null&#59;&#10;        needs&#95;replacement&#58; boolean&#59;&#10;    &#125; &#124; null</code></pre> | No | — | — |
| `reserved_actor_keys` | `string[]` | No | — | — |
| `topology_revision` | `number` | No | — | — |
| `role_packages` | `(AgentTeamSkillPackage & { role: AgentTeamRole })[]` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentTeamStartingPoints (frontend/src/types/agent.ts)"]
    n1["TeamManifestForm (frontend/src/components/team/TeamManifestForm.tsx)"]
    n2["buildConnectedMember (frontend/src/features/agentTeamSetup/connectAgent.ts)"]
    n3["frontend/src/services/agentService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/TeamManifestForm.md"
    click n2 "../modules/connectAgent.md"
    click n3 "../modules/agentService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `archive_cleanup`, `current`, `existing_actors_only`, `reserved_actor_keys`, `role_packages`, `template`, `topology_revision` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TeamManifestForm` | type_reference | [TeamManifestForm](../modules/TeamManifestForm.md) | — |
| `buildConnectedMember` | type_reference | [connectAgent](../modules/connectAgent.md) | — |
| `agentService` | import | [agentService](../modules/agentService.md) | — |

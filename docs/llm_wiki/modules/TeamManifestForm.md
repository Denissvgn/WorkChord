# TeamManifestForm Module

**Path:** `frontend/src/components/team/TeamManifestForm.tsx`

## Description

_Auto-generated from `frontend/src/components/team/TeamManifestForm.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `AgentRuntime` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/connectAgent` | `AGENT_RUNTIMES`, `RUNTIME_PRODUCT_NAMES`, `buildRecoveryManifest`, `newAgentIdentityNamespace`, `roleTemplate`, `runtimeOfMember` | — | compiler-dependent |
| `../../features/agentTeamSetup/manifest` | `parseAgentTeamMasterEditor` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamRole`, `AgentTeamSkillPackage`, `AgentTeamStartingPoints`, `AgentTeamStatus` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Select` | `Select` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TeamManifestForm` |
| Constants | `P`, `groups`, `roles`, `modes`, `groupForRole`, `defaultPolicy` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/common/Select.tsx"]
    n3["frontend/src/components/feedback/QueryState.tsx"]
    n4["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n5["frontend/src/components/team/TeamManifestForm.tsx"]
    n6["frontend/src/components/team/TeamRecordLink.tsx"]
    n7["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n8["frontend/src/features/agentTeamSetup/manifest.ts"]
    n9["frontend/src/services/agentService.ts"]
    n10["frontend/src/services/teamService.ts"]
    n11["frontend/src/types/agent.ts"]
    n2 --> n1
    n3 --> n0
    n4 --> n0
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n11
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n7 --> n8
    n7 --> n11
    n8 --> n11
    n9 --> n11
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/Select.md"
    click n3 "../modules/QueryState.md"
    click n4 "../modules/AgentManifestWorkflow.md"
    click n5 "../modules/TeamManifestForm.md"
    click n6 "../modules/TeamRecordLink.md"
    click n7 "../modules/connectAgent.md"
    click n8 "../modules/agentTeamSetup_manifest.md"
    click n9 "../modules/agentService.md"
    click n10 "../modules/teamService.md"
    click n11 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [TeamRecordLink](../modules/TeamRecordLink.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [agentTeamSetup_manifest](../modules/agentTeamSetup_manifest.md) |
| Outbound | [agentService](../modules/agentService.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Group](../entities/Group.md) | Type alias | 22 | `typeof groups[number]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TeamManifestForm` | <pre><code>&#40;&#123; text&#44; template&#44; rolePackages &#61; &#91;&#93;&#44; status&#44; busy&#44; onChange&#44; issues &#125;&#58; &#123;&#10;    text&#58; string&#59;&#10;    template&#63;&#58; AgentTeamMaster&#59;&#10;    rolePackages&#63;&#58; AgentTeamStartingPoints&#91;&#39;role&#95;packages&#39;&#93;&#59;&#10;    status&#63;&#58; AgentTeamStatus&#59;&#10;    busy&#58; boolean&#59;&#10;    onChange&#58; &#40;manifest&#58; AgentTeamMaster&#41; &#61;&#62; void&#59;&#10;    issues&#58; &#123; path&#58; string &#124; null&#59; message&#58; string &#125;&#91;&#93;&#59;&#10;&#125;&#41;</code></pre> | — | — |

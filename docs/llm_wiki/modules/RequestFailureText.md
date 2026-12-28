# RequestFailureText Module

**Path:** `frontend/src/components/team/RequestFailureText.tsx`

## Description

_Auto-generated from `frontend/src/components/team/RequestFailureText.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/requestFailure` | `RequestFailure` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/requestFailure` | `useRequestFailure` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `./ServerCodes` | `ServerCodes` | — | compiler-dependent |
| `react` | `ComponentProps` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `RequestErrorState`, `RequestFailureText` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/QueryState.tsx"]
    n1["frontend/src/components/team/AgentManifestWorkflow.tsx"]
    n2["frontend/src/components/team/AgentTeamRemovalDialog.tsx"]
    n3["frontend/src/components/team/AgentTeams.tsx"]
    n4["frontend/src/components/team/AgentWaitingRemovalDialog.tsx"]
    n5["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n6["frontend/src/components/team/IdentityChangeRemedy.tsx"]
    n7["frontend/src/components/team/PMProjectOwnership.tsx"]
    n8["frontend/src/components/team/RequestFailureText.tsx"]
    n9["frontend/src/components/team/ServerCodes.tsx"]
    n10["frontend/src/components/team/TeamConnect.tsx"]
    n11["frontend/src/features/agentTeamSetup/requestFailure.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n1 --> n11
    n2 --> n0
    n2 --> n8
    n3 --> n0
    n3 --> n1
    n3 --> n8
    n3 --> n11
    n4 --> n0
    n4 --> n2
    n4 --> n8
    n5 --> n1
    n5 --> n4
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n11
    n6 --> n8
    n6 --> n11
    n7 --> n0
    n7 --> n8
    n7 --> n11
    n8 --> n0
    n8 --> n9
    n8 --> n11
    n10 --> n0
    n10 --> n5
    n10 --> n8
    click n0 "../modules/QueryState.md"
    click n1 "../modules/AgentManifestWorkflow.md"
    click n2 "../modules/AgentTeamRemovalDialog.md"
    click n3 "../modules/AgentTeams.md"
    click n4 "../modules/AgentWaitingRemovalDialog.md"
    click n5 "../modules/ConnectAgentSteps.md"
    click n6 "../modules/IdentityChangeRemedy.md"
    click n7 "../modules/PMProjectOwnership.md"
    click n8 "../modules/RequestFailureText.md"
    click n9 "../modules/ServerCodes.md"
    click n10 "../modules/TeamConnect.md"
    click n11 "../modules/requestFailure.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentManifestWorkflow](../modules/AgentManifestWorkflow.md) |
| Inbound | [AgentTeamRemovalDialog](../modules/AgentTeamRemovalDialog.md) |
| Inbound | [AgentTeams](../modules/AgentTeams.md) |
| Inbound | [AgentWaitingRemovalDialog](../modules/AgentWaitingRemovalDialog.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [IdentityChangeRemedy](../modules/IdentityChangeRemedy.md) |
| Inbound | [PMProjectOwnership](../modules/PMProjectOwnership.md) |
| Inbound | [TeamConnect](../modules/TeamConnect.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [ServerCodes](../modules/ServerCodes.md) |
| Outbound | [requestFailure](../modules/requestFailure.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [RequestErrorStateProps](../entities/RequestErrorStateProps.md) | Type alias | 18 | <pre><code>Omit&#60;ComponentProps&#60;typeof QueryErrorState&#62;&#44; &#39;error&#39; &#124; &#39;message&#39; &#124; &#39;children&#39; &#124; &#39;fallback&#39;&#62; &#38; &#123;&#10;    error&#58; unknown&#59;&#10;    &#47;&#42;&#42; What could not be done&#44; said before what went wrong&#46; &#42;&#47;&#10;    lead&#63;&#58; string&#59;&#10;    &#47;&#42;&#42; The failed request changes something&#44; so a lost answer leaves the outcome unknown&#46; &#42;&#47;&#10;    write&#63;&#58; boolean&#59;&#10;&#125;</code></pre> | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `RequestFailureText` | `({ failure, lead, subject }: { failure: RequestFailure; lead?: string; subject?: string })` | — | A failed team request: what happened and what to do, with the server's codes and words in a disclosure. |
| `RequestErrorState` | `({ error, lead, write, title, ...props }: RequestErrorStateProps)` | — | The shared error box for a failed team request. |

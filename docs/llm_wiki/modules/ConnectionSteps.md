# ConnectionSteps Module

**Path:** `frontend/src/components/team/ConnectionSteps.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ConnectionSteps.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `REPO_BLOB_URL`, `RUNTIME_PRODUCT_NAMES`, `SETUP_GUIDE_URL`, `credentialFilename`, `memberConnection`, `runtimeAdapterFolder`, `runtimeOfMember`, `runtimeSnippet` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamMemberStatus` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `./ConnectionState` | `MemberConnectionSummary` | — | compiler-dependent |
| `./RuntimeIdentity` | `RuntimeIdentity` | — | compiler-dependent |
| `react` | `useEffect`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ConnectionSteps` |
| Constants | `P`, `GUIDE_START`, `GUIDE_INSTANCE` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n2["frontend/src/components/team/ConnectionState.tsx"]
    n3["frontend/src/components/team/ConnectionSteps.test.tsx"]
    n4["frontend/src/components/team/ConnectionSteps.tsx"]
    n5["frontend/src/components/team/RuntimeIdentity.tsx"]
    n6["frontend/src/components/team/TeamProfileManager.tsx"]
    n7["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n8["frontend/src/types/agent.ts"]
    n1 --> n0
    n1 --> n4
    n1 --> n7
    n1 --> n8
    n2 --> n7
    n3 --> n4
    n3 --> n8
    n4 --> n0
    n4 --> n2
    n4 --> n5
    n4 --> n7
    n4 --> n8
    n5 --> n8
    n6 --> n0
    n6 --> n2
    n6 --> n4
    n6 --> n8
    n7 --> n8
    click n0 "../modules/Button.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/ConnectionState.md"
    click n3 "../modules/ConnectionSteps.test.md"
    click n4 "../modules/ConnectionSteps.md"
    click n5 "../modules/RuntimeIdentity.md"
    click n6 "../modules/TeamProfileManager.md"
    click n7 "../modules/connectAgent.md"
    click n8 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [ConnectionSteps.test](../modules/ConnectionSteps.test.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [ConnectionState](../modules/ConnectionState.md) |
| Outbound | [RuntimeIdentity](../modules/RuntimeIdentity.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ConnectionSteps` | <pre><code>&#40;&#123; manifest&#44; member&#44; memberStatus&#44; checking &#61; false&#44; reading &#61; false&#44; onCheck &#125;&#58; &#123;&#10;    manifest&#58; AgentTeamMaster&#59;&#10;    member&#58; AgentTeamMemberSpec&#59;&#10;    &#47;&#42;&#42; The member&#39;s entry in the team status&#59; undefined when the status could not be read&#46; &#42;&#47;&#10;    memberStatus&#58; AgentTeamMemberStatus &#124; undefined&#59;&#10;    checking&#63;&#58; boolean&#59;&#10;    &#47;&#42;&#42; The status is being read for a member it does not include yet&#44; as right after the member was created&#46; &#42;&#47;&#10;    reading&#63;&#58; boolean&#59;&#10;    onCheck&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | What the Connect steps show once a member exists: the credential file, the skill package, the runtime |

# WaitingWorkNotice Module

**Path:** `frontend/src/components/tasks/WaitingWorkNotice.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/WaitingWorkNotice.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `AgentRuntime` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/connectAgent` | `RUNTIME_PRODUCT_NAMES` | — | compiler-dependent |
| `../../features/agentTeamSetup/waitingWork` | `Candidate`, `RoleWait`, `RuntimeState`, `WaitingStep` | Declaration | erased |
| `../../types/agent` | `AgentTeamRole` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../team/TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `./useWaitingWork` | `useWaitingWork` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `i18next` | `TFunction` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `WaitingWorkNotice` |
| Constants | `P`, `ROLE_KEY`, `ACTIONABLE`, `OWN_WORDS` |
| Module calls | `ACTIONABLE = Set`, `OWN_WORDS = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/tasks/TaskReadView.tsx"]
    n2["frontend/src/components/tasks/useWaitingWork.ts"]
    n3["frontend/src/components/tasks/WaitingWorkNotice.test.tsx"]
    n4["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n5["frontend/src/components/team/TeamRecordLink.tsx"]
    n6["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n7["frontend/src/features/agentTeamSetup/waitingWork.ts"]
    n8["frontend/src/types/agent.ts"]
    n9["frontend/src/types/task.ts"]
    n10["frontend/src/utils/formatDate.ts"]
    n1 --> n0
    n1 --> n4
    n1 --> n5
    n1 --> n9
    n1 --> n10
    n2 --> n7
    n2 --> n9
    n3 --> n1
    n3 --> n4
    n3 --> n8
    n4 --> n0
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n6 --> n8
    n7 --> n6
    n7 --> n8
    n7 --> n9
    n8 --> n9
    click n0 "../modules/Button.md"
    click n1 "../modules/TaskReadView.md"
    click n2 "../modules/useWaitingWork.md"
    click n3 "../modules/WaitingWorkNotice.test.md"
    click n4 "../modules/WaitingWorkNotice.md"
    click n5 "../modules/TeamRecordLink.md"
    click n6 "../modules/connectAgent.md"
    click n7 "../modules/agentTeamSetup_waitingWork.md"
    click n8 "../modules/types_agent.md"
    click n9 "../modules/types_task.md"
    click n10 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskReadView](../modules/TaskReadView.md) |
| Inbound | [WaitingWorkNotice.test](../modules/WaitingWorkNotice.test.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [useWaitingWork](../modules/useWaitingWork.md) |
| Outbound | [TeamRecordLink](../modules/TeamRecordLink.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [agentTeamSetup_waitingWork](../modules/agentTeamSetup_waitingWork.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `WaitingWorkNotice` | <pre><code>&#40;&#123; task&#44; agentAssignee&#44; assigneeProfileId&#44; awaitsApproval &#61; false &#125;&#58; &#123;&#10;    task&#58; Task&#59; agentAssignee&#58; boolean&#59; assigneeProfileId&#58; number &#124; null &#124; undefined&#59;&#10;    &#47;&#42;&#42; An owner&#39;s approval that is not recorded holds the start of this task&#46; &#42;&#47;&#10;    awaitsApproval&#63;&#58; boolean&#59;&#10;&#125;&#41;</code></pre> | — | Why agent work on this task is waiting, which role it waits for and who acts next. It only reads: |

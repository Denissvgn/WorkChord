# ConnectionSteps Module

**Path:** `frontend/src/components/team/ConnectionSteps.tsx`

## Description

The handoff view for a member that already exists: the connection state, the credential file name and folder, the skill package to install, the model the handoff intends, the runtime identity, numbered steps for the runtime host (credential, install, start, acknowledge, check) and the raw handoff. Connect renders it after an apply or when an actor is resumed from the waiting list, and the member drawer renders the same view.

The server address is shown with a keyless connectivity check, and a loopback address is flagged as usable only on the server's own machine. Copyable text uses `CopyableBlock`; no key ever appears. The intended model is read from the catalog and labelled as configured intent, not attested. Check connection reads the team status again and reports the outcome with the time of the server check, announcing a background result only when it changes; a member that only the operator can recover (unconfirmed key delivery, disabled) is offered no check. The page owns the data reads; this view only displays them.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `MemberConnectionState`, `AgentRuntime`, `IntendedModel` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/connectAgent` | `REPO_BLOB_URL`, `RUNTIME_PRODUCT_NAMES`, `SETUP_GUIDE_URL`, `credentialFilename`, `memberConnection`, `runtimeAdapterFolder`, `runtimeOfMember`, `runtimeSnippet`, `connectivityCheck`, `isLoopbackAddress`, `handoffModels`, `withIntendedModel` | — | compiler-dependent |
| `../../services/agentService` | `agentService` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamMemberStatus`, `AgentModelCatalogEntry`, `ModelEffort` | Declaration | erased |
| `../../utils/formatDate` | `formatDateTime`, `formatDateTimeWithSeconds` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `./ConnectionState` | `MemberConnectionSummary` | — | compiler-dependent |
| `./CopyableBlock` | `CopyableBlock` | — | compiler-dependent |
| `./RuntimeIdentity` | `RuntimeIdentity` | — | compiler-dependent |
| `./directoryModel` | `catalogModelName` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useEffect`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ConnectionSteps` |
| Constants | `P`, `GUIDE_START`, `GUIDE_INSTANCE`, `M` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/ConnectionSteps.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/ConnectionSteps.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (3) |
| Outbound | `frontend` (9) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [CheckResult](../entities/CheckResult.md) | Interface | 103 | — | The last check that completed, as the page reports it: when, and what it observed. |
| [CheckOutcome](../entities/CheckOutcome.md) | Type alias | 101 | `'waiting' \| 'connected' \| 'failed'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ConnectionSteps` | <pre><code>&#40;&#123; manifest&#44; member&#44; memberStatus&#44; checking &#61; false&#44; reading &#61; false&#44; checkedAt&#44; checkFailed &#61; false&#44; onCheck &#125;&#58; &#123;&#10;    manifest&#58; Pick&#60;AgentTeamMaster&#44; &#39;server&#95;url&#39; &#124; &#39;credential&#95;sink&#95;ref&#39;&#62;&#59;&#10;    member&#58; AgentTeamMemberSpec&#59;&#10;    &#47;&#42;&#42; The member&#39;s entry in the team status&#59; undefined when the status could not be read&#46; &#42;&#47;&#10;    memberStatus&#58; AgentTeamMemberStatus &#124; undefined&#59;&#10;    checking&#63;&#58; boolean&#59;&#10;    &#47;&#42;&#42; The status is being read for a member it does not include yet&#44; as right after the member was created&#46; &#42;&#47;&#10;    reading&#63;&#58; boolean&#59;&#10;    &#47;&#42;&#42; When the last server read completed&#44; in milliseconds&#59; the last server check&#44; not the runtime&#39;s own contact&#46; &#42;&#47;&#10;    checkedAt&#63;&#58; number&#59;&#10;    &#47;&#42;&#42; The last server read failed&#46; &#42;&#47;&#10;    checkFailed&#63;&#58; boolean&#59;&#10;    onCheck&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | What the Connect steps show once a member exists: the credential file, the skill package, the runtime |

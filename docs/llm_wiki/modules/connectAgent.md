# connectAgent Module

**Path:** `frontend/src/features/agentTeamSetup/connectAgent.ts`

## Description

The one place the Team page reads and reasons about a team member's connection. Members, the member drawer and Connect all call `memberConnection`, so a member reads the same wherever it is shown. Other code must reuse these helpers instead of composing its own readings.

`memberConnection` reads the server's team status alone, with no client-side time window (the server judges observation age by the topology's freshness limit), and returns the state, the next action, whether the handoff can be resumed and any runtime identity condition. The states are ordered by what the operator must do: `not_configured`, `delivery_unconfirmed` (the member exists but the server never confirmed writing its key; only credential recovery in Advanced clears it, and the member is never offered a resumed handoff), `disabled`, `identity_refused`, `identity_stale`, `awaiting_acknowledgement`, `acknowledgement_stale`, `awaiting_observation`, `observation_stale`, `connected`, plus `unknown` when the status does not cover the member. Connected is not dispatch availability. `waitingMembers` lists members whose handoff can be resumed and `recoveryMembers` lists those whose key delivery needs recovery.

Connect support: `buildConnectedMember` adds one member to the current topology (or the server template), drops a blocked earlier attempt, and checks the manifest for secrets; `connectIssue` maps a server code to the wizard step and reason; `applyOutcomeUnknown` says whether a failed apply may still have run, so the same idempotency key is retried to read its receipt; `hasPM`, `currentPM` and `replacesPendingPM` keep the single PM slot straight. `runtimeOfMember` reads the runtime from the stored runtime reference, accepting earlier spellings, and falls back to `other`.

Handoff support: `credentialFilename`, `runtimeSnippet`, `runtimeAdapterFolder`, `connectivityCheck` and `isLoopbackAddress` build the runtime-host instructions (a loopback server address works only beside the server). `withIntendedModel` adds a comment naming the model the member is meant to use, and `handoffModels` reads the bound models from the handoff; this is configured intent, never evidence of what the runtime runs.

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/agent` | `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamMemberStatus`, `AgentTeamRole`, `AgentTeamSkillPackage`, `AgentTeamStartingPoints`, `AgentTeamStatus` | Declaration | erased |
| `./manifest` | `assertAgentTeamMasterSecretFree` | — | compiler-dependent |
| `./manifestLocations` | `RuleItem` | Declaration | erased |
| `axios` | `axios` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AGENT_RUNTIMES`, `AgentRuntime`, `CONNECT_STEPS`, `ConnectIssue`, `IntendedModel`, `MemberConnection`, `MemberConnectionAction`, `MemberConnectionState`, `REPO_BLOB_URL`, `RUNTIME_PRODUCT_NAMES`, `RuntimeIdentityCondition`, `SETUP_GUIDE_URL`, `STEP_INDEX`, `applyOutcomeUnknown`, `buildConnectedMember`, `buildRecoveryManifest`, `connectIssue`, `connectivityCheck`, `credentialFilename`, `currentPM`, `handoffModels`, `hasPM`, `hasPendingPM`, `isConnected`, `isLoopbackAddress`, `memberConnection`, `newAgentIdentityNamespace`, `recoveryMembers`, `roleTemplate`, `runtimeAdapterFolder`, `runtimeOfMember`, `runtimeOfReference`, `runtimeSnippet`, `teamMembers`, `waitingMembers`, `withIntendedModel` |
| Constants | `AGENT_RUNTIMES`, `RUNTIME_PRODUCT_NAMES`, `runtimeRecordNames`, `roleRecordNames`, `runtimeSpellings`, `NEXT_ACTION`, `RESUMABLE`, `REPO_BLOB_URL`, `SETUP_GUIDE_URL`, `CONNECT_STEPS`, `STEP_INDEX`, `CREDENTIAL_FOLDER_CODE`, `DELIVERY_UNCONFIRMED_CODE` |
| Module calls | `runtimeSpellings = Map`, `RESUMABLE = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/connectAgent.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (17) |
| Outbound | `frontend` (3) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [MemberConnection](../entities/MemberConnection.md) | Interface | 105 | — | — |
| [IntendedModel](../entities/IntendedModel.md) | Interface | 355 | — | The model a member's handoff intends: the default binding's catalog key, with its name (from `catalogModelName`, |
| [ConnectIssue](../entities/ConnectIssue.md) | Interface | 404 | — | `member` names the agent a plan blocker is about, when the plan identifies one. |
| [AgentRuntime](../entities/AgentRuntime.md) | Type alias | 7 | `(typeof AGENT_RUNTIMES)[number]` | — |
| [MemberConnectionState](../entities/MemberConnectionState.md) | Type alias | 92 | <pre><code>&#124; &#39;unknown&#39; &#124; &#39;not&#95;configured&#39; &#124; &#39;delivery&#95;unconfirmed&#39; &#124; &#39;disabled&#39; &#124; &#39;identity&#95;refused&#39; &#124; &#39;identity&#95;stale&#39; &#124; &#39;awaiting&#95;acknowledgement&#39;&#10;    &#124; &#39;acknowledgement&#95;stale&#39; &#124; &#39;awaiting&#95;observation&#39; &#124; &#39;observation&#95;stale&#39; &#124; &#39;connected&#39;</code></pre> | The one reading of a team member's connection, in the order a person has to act on it: |
| [MemberConnectionAction](../entities/MemberConnectionAction.md) | Type alias | 97 | `'connect' \| 'resume' \| 'check' \| 'advanced' \| 'none'` | What to do next: start Connect, resume the handoff, check again after starting the runtime, recover or review in Advanced, or nothing. |
| [RuntimeIdentityCondition](../entities/RuntimeIdentityCondition.md) | Type alias | 103 | `'stale' \| 'changed' \| 'refused'` | A runtime identity condition shown beside the state: acknowledged under an earlier identity, replaced by another |
| [ConnectIssueReason](../entities/ConnectIssueReason.md) | Type alias | 401 | <pre><code>&#39;role&#39; &#124; &#39;runtime&#39; &#124; &#39;model&#39; &#124; &#39;sink&#39; &#124; &#39;teamChanged&#39; &#124; &#39;unavailable&#39; &#124; &#39;other&#39;&#10;    &#124; &#39;applyUnconfirmed&#39; &#124; &#39;deliveryUncertain&#39; &#124; &#39;otherDeliveryUnconfirmed&#39;</code></pre> | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `buildConnectedMember` | <pre><code>&#40;points&#58; AgentTeamStartingPoints&#44; status&#58; AgentTeamStatus&#44; role&#58; AgentTeamRole&#44; runtime&#58; AgentRuntime&#44; model&#58; string&#44; additionalPM &#61; false&#44; namespace&#63;&#58; string&#41; &#45;&#62; &#123;&#10;    team&#58; Pick&#60;AgentTeamMaster&#44; &#39;topology&#95;key&#39; &#124; &#39;credential&#95;sink&#95;ref&#39; &#124; &#39;server&#95;url&#39;&#62;&#59;&#10;    member&#58; AgentTeamMemberSpec&#59;&#10;    replacement&#63;&#58; AgentTeamMemberStatus&#59;&#10;&#125;</code></pre> | — | Build the one candidate from the server's role defaults and the chosen answers. |
| `newAgentIdentityNamespace` | `() -> string` | — | — |
| `buildRecoveryManifest` | `(current: AgentTeamMaster, actorKey: string) -> { manifest: AgentTeamMaster; member: AgentTeamMemberSpec } \| null` | — | The manifest that recovers one member's key delivery: the stored manifest unchanged except that the named member |
| `credentialFilename` | *(async)* `(member: Pick<AgentTeamMemberSpec, 'credential_ref' \| 'actor_key'>) -> Promise<string>` | — | The name the server's filesystem credential sink gives this member's file: |
| `runtimeSnippet` | `(runtime: AgentRuntime, server: string, filename: string \| null) -> string` | — | Shell setup for the runtime host: the key is read from the delivered file, never written here. |
| `withIntendedModel` | `(runtime: AgentRuntime, snippet: string, model: IntendedModel \| null) -> string` | — | A runtime setup from `runtimeSnippet` with a comment that names the intended model, placed before the start |
| `connectIssue` | `(code: string, path = '') -> ConnectIssue` | — | Places a server code beside the answer that caused it, with a plain-language reason. |
| `applyOutcomeUnknown` | `(error: unknown) -> boolean` | — | Whether a failed apply request may still have been carried out. Without a server |
| `teamMembers` | `(manifest: AgentTeamMaster)` | — | — |
| `hasPM` | `(current: AgentTeamMaster \| null, status: AgentTeamStatus)` | — | The primary seat can be declared before it is configured. |
| `currentPM` | `(current: AgentTeamMaster \| null, status: AgentTeamStatus) -> { displayName: string; actorName: string } \| null` | — | Who fills the primary seat of the active topology: the configured primary PM the team status reports, else the |
| `hasPendingPM` | `(current: AgentTeamMaster \| null, status: AgentTeamStatus)` | — | True when Connect will configure the saved PM for the first time. |
| `runtimeOfReference` | `(runtimeRef: string \| undefined) -> AgentRuntime` | — | The runtime a member was connected on, read from the runtime reference the server keeps with it. A reference |
| `runtimeOfMember` | `(member: AgentTeamMemberSpec) -> AgentRuntime` | — | — |
| `memberConnection` | `(memberStatus: AgentTeamMemberStatus \| undefined) -> MemberConnection` | — | The shared connection state of one team member, read from the server's team status alone. The server |
| `isConnected` | `(memberStatus: AgentTeamMemberStatus \| undefined)` | — | Whether the server has seen this member's runtime acknowledge its current package and reach the team in time. |
| `waitingMembers` | `(current: AgentTeamMaster \| null, status: AgentTeamStatus)` | — | Configured members whose connection can be resumed: no current acknowledgement yet, or a current one whose |
| `recoveryMembers` | `(current: AgentTeamMaster \| null, status: AgentTeamStatus)` | — | Configured members whose key delivery was not confirmed: the operator must recover the delivery in Advanced before |
| `roleTemplate` | `(template: AgentTeamMaster \| null \| undefined, role: AgentTeamRole)` | — | — |
| `runtimeAdapterFolder` | `(runtime: AgentRuntime) -> string \| null` | — | The generated role adapter in the WorkChord repository for a runtime; Pi and other runtimes have none. |
| `isLoopbackAddress` | `(server: string) -> boolean` | — | Whether a server address can only be used on the machine that runs the server. A loopback host |
| `connectivityCheck` | `(server: string) -> string` | — | A check the runtime host runs before starting: the server answers /health without a key. |
| `handoffModels` | `(member: AgentTeamMemberSpec, memberStatus: AgentTeamMemberStatus \| undefined)` | — | Which models a member's handoff binds, read from what the server holds where its handoff is known: the |

# directoryModel Module

**Path:** `frontend/src/components/team/directoryModel.ts`

## Description

_Auto-generated from `frontend/src/components/team/directoryModel.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `MemberConnection`, `RuntimeIdentityCondition` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/connectAgent` | `memberConnection` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `AgentTeamMemberStatus`, `AgentTeamStatus`, `ModelEffort` | Declaration | erased |
| `../../types/team` | `TeamMemberProfile`, `TeamMemberProfileSkill` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AgentStatus`, `CONTACT_WINDOW_MS`, `DirectoryActor`, `DirectoryConnection`, `DirectoryKind`, `DirectoryRole`, `DirectoryRow`, `RosterContact`, `RosterState`, `TeamStatusIndex`, `UNKNOWN_STATUS`, `actorName`, `agentStatus`, `buildDirectory`, `connectionLabelKey`, `distinctRole`, `indexTeamStatus`, `modelName`, `statusKnown` |
| Constants | `CONTACT_WINDOW_MS`, `ROLE_ORDER`, `ACTOR_ROLES`, `MODE_ROLES`, `CONNECTION_RANK`, `UNKNOWN_STATUS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/directoryModel.test.ts"]
    n1["frontend/src/components/team/directoryModel.ts"]
    n2["frontend/src/components/team/TeamDirectory.tsx"]
    n3["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n4["frontend/src/components/team/TeamProfileManager.tsx"]
    n5["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n6["frontend/src/pages/TeamPage.test.tsx"]
    n7["frontend/src/types/agent.ts"]
    n8["frontend/src/types/team.ts"]
    n0 --> n1
    n0 --> n7
    n0 --> n8
    n1 --> n5
    n1 --> n7
    n1 --> n8
    n2 --> n1
    n2 --> n4
    n3 --> n1
    n3 --> n4
    n3 --> n7
    n3 --> n8
    n4 --> n1
    n4 --> n7
    n4 --> n8
    n5 --> n7
    n6 --> n1
    n6 --> n7
    n6 --> n8
    click n0 "../modules/directoryModel.test.md"
    click n1 "../modules/directoryModel.md"
    click n2 "../modules/TeamDirectory.md"
    click n3 "../modules/TeamProfileManager.test.md"
    click n4 "../modules/TeamProfileManager.md"
    click n5 "../modules/connectAgent.md"
    click n6 "../modules/TeamPage.test.md"
    click n7 "../modules/types_agent.md"
    click n8 "../modules/types_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [directoryModel.test](../modules/directoryModel.test.md) |
| Inbound | [TeamDirectory](../modules/TeamDirectory.md) |
| Inbound | [TeamProfileManager.test](../modules/TeamProfileManager.test.md) |
| Inbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Inbound | [TeamPage.test](../modules/TeamPage.test.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_team](../modules/types_team.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AgentStatus](../entities/AgentStatus.md) | Interface | 33 | — | What an agent's model and connection cells show. |
| [DirectoryActor](../entities/DirectoryActor.md) | Interface | 56 | — | One agent actor as read from the roster: a profile can have several, for example a Worker and a Reviewer. |
| [DirectoryRow](../entities/DirectoryRow.md) | Interface | 62 | — | — |
| [DirectoryKind](../entities/DirectoryKind.md) | Type alias | 5 | `'person' \| 'agent'` | — |
| [DirectoryRole](../entities/DirectoryRole.md) | Type alias | 6 | `'pm' \| 'worker' \| 'reviewer'` | — |
| [RosterContact](../entities/RosterContact.md) | Type alias | 12 | `'recent_contact' \| 'no_recent_contact' \| 'never_seen' \| 'disabled'` | Where only the roster is readable, an agent's last contact within `CONTACT_WINDOW_MS`: seen within it, |
| [DirectoryConnection](../entities/DirectoryConnection.md) | Type alias | 20 | <pre><code>&#124; &#123; basis&#58; &#39;team&#39;&#59; member&#58; MemberConnection &#125;&#10;    &#124; &#123; basis&#58; &#39;roster&#39;&#59; contact&#58; RosterContact &#125;&#10;    &#124; &#123; basis&#58; &#39;none&#39; &#125;&#10;    &#124; &#123; basis&#58; &#39;unknown&#39; &#125;</code></pre> | What a connection cell shows. `team`: the shared state from the server's team status, judged by the |
| [RosterState](../entities/RosterState.md) | Type alias | 30 | `'loaded' \| 'loading' \| 'unavailable'` | Loaded: the roster was read in this request. Loading: the first read is under way. Unavailable: no key, or the read failed. |
| [TeamStatusIndex](../entities/TeamStatusIndex.md) | Type alias | 49 | `ReadonlyMap<number, AgentTeamMemberStatus> \| null` | The server's team status, by actor id; null when it cannot be read, so every agent falls back to last contact. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `connectionLabelKey` | `(connection: DirectoryConnection)` | — | The translation key of a connection cell's label; team states share their words with Connect and the drawer. |
| `indexTeamStatus` | `(status: AgentTeamStatus \| null \| undefined) -> TeamStatusIndex` | — | — |
| `modelName` | `(binding: AgentModelBinding, effortLabel: (effort: ModelEffort) => string)` | — | Two catalog entries for one runtime model differ only by effort, so a recorded effort is part of the |
| `actorName` | `(actor: AgentActorRosterItem)` | — | — |
| `agentStatus` | `(actors: AgentActorRosterItem[], rosterState: RosterState, now: number, team: TeamStatusIndex = null) -> AgentStatus` | — | The only place a model or connection is read for the directory. The connection comes from the team |
| `statusKnown` | `(status: AgentStatus \| null) -> status is AgentStatus` | — | True when a status was read from the roster rather than left Unknown. |
| `distinctRole` | `(row: DirectoryRow, entry: DirectoryActor) -> DirectoryRole \| null` | — | The role that tells this actor apart within its row, or null when it has none or shares it with another actor. |
| `buildDirectory` | `(profiles: TeamMemberProfile[], roster: AgentActorRosterItem[], rosterState: RosterState, now: number = Date.now(), team: TeamStatusIndex = null) -> DirectoryRow[]` | — | One list of everyone who can do work. A profile is an agent when its kind says so or when an |

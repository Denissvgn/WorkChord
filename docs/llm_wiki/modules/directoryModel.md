# directoryModel Module

**Path:** `frontend/src/components/team/directoryModel.ts`

## Description

_Auto-generated from `frontend/src/components/team/directoryModel.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `MemberConnection`, `RuntimeIdentityCondition` | Specifier | compiler-dependent |
| `../../features/agentTeamSetup/connectAgent` | `memberConnection` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentTeamMemberStatus`, `AgentTeamStatus`, `ModelEffort` | Declaration | erased |
| `../../types/team` | `TeamMemberProfile`, `TeamMemberProfileSkill` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ActorIdentity`, `AgentStatus`, `CONTACT_WINDOW_MS`, `ControllerState`, `DirectoryActor`, `DirectoryConnection`, `DirectoryKind`, `DirectoryRole`, `DirectoryRow`, `MODEL_EFFORT_LEVELS`, `REASONING_TIERS`, `ReasoningTier`, `RosterContact`, `RosterState`, `TeamStatusIndex`, `UNKNOWN_STATUS`, `actorIdentityLabel`, `actorName`, `agentStatus`, `buildDirectory`, `catalogModelName`, `connectionLabelKey`, `directoryRoleOf`, `distinctRole`, `indexTeamStatus`, `modelName`, `reasoningTierLabel`, `rosterActorLabel`, `statusKnown` |
| Constants | `CONTACT_WINDOW_MS`, `ROLE_ORDER`, `ACTOR_ROLES`, `MODE_ROLES`, `CONNECTION_RANK`, `MODEL_EFFORT_LEVELS`, `REASONING_TIERS`, `REASONING_TIER_BANDS`, `UNKNOWN_STATUS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentModelAdministration.tsx"]
    n1["frontend/src/components/team/ConnectAgentSteps.tsx"]
    n2["frontend/src/components/team/directoryModel.test.ts"]
    n3["frontend/src/components/team/directoryModel.ts"]
    n4["frontend/src/components/team/ModelCatalog.tsx"]
    n5["frontend/src/components/team/TeamDirectory.tsx"]
    n6["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n7["frontend/src/components/team/TeamProfileManager.tsx"]
    n8["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n9["frontend/src/pages/TeamPage.test.tsx"]
    n10["frontend/src/types/agent.ts"]
    n11["frontend/src/types/team.ts"]
    n0 --> n3
    n0 --> n4
    n0 --> n10
    n1 --> n3
    n1 --> n8
    n1 --> n10
    n2 --> n3
    n2 --> n10
    n2 --> n11
    n3 --> n8
    n3 --> n10
    n3 --> n11
    n4 --> n3
    n4 --> n10
    n5 --> n3
    n5 --> n7
    n6 --> n3
    n6 --> n7
    n6 --> n10
    n6 --> n11
    n7 --> n3
    n7 --> n10
    n7 --> n11
    n8 --> n10
    n9 --> n3
    n9 --> n10
    n9 --> n11
    click n0 "../modules/AgentModelAdministration.md"
    click n1 "../modules/ConnectAgentSteps.md"
    click n2 "../modules/directoryModel.test.md"
    click n3 "../modules/directoryModel.md"
    click n4 "../modules/ModelCatalog.md"
    click n5 "../modules/TeamDirectory.md"
    click n6 "../modules/TeamProfileManager.test.md"
    click n7 "../modules/TeamProfileManager.md"
    click n8 "../modules/connectAgent.md"
    click n9 "../modules/TeamPage.test.md"
    click n10 "../modules/types_agent.md"
    click n11 "../modules/types_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Inbound | [ConnectAgentSteps](../modules/ConnectAgentSteps.md) |
| Inbound | [directoryModel.test](../modules/directoryModel.test.md) |
| Inbound | [ModelCatalog](../modules/ModelCatalog.md) |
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
| [DirectoryRow](../entities/DirectoryRow.md) | Interface | 69 | — | — |
| [ActorIdentity](../entities/ActorIdentity.md) | Interface | 164 | — | What an actor identity label is made of; the caller passes role, runtime and model already translated. |
| [DirectoryKind](../entities/DirectoryKind.md) | Type alias | 5 | `'person' \| 'agent'` | — |
| [DirectoryRole](../entities/DirectoryRole.md) | Type alias | 6 | `'pm' \| 'worker' \| 'reviewer'` | — |
| [RosterContact](../entities/RosterContact.md) | Type alias | 12 | `'recent_contact' \| 'no_recent_contact' \| 'never_seen' \| 'disabled'` | Where only the roster is readable, an agent's last contact within `CONTACT_WINDOW_MS`: seen within it, |
| [DirectoryConnection](../entities/DirectoryConnection.md) | Type alias | 20 | <pre><code>&#124; &#123; basis&#58; &#39;team&#39;&#59; member&#58; MemberConnection &#125;&#10;    &#124; &#123; basis&#58; &#39;roster&#39;&#59; contact&#58; RosterContact &#125;&#10;    &#124; &#123; basis&#58; &#39;none&#39; &#125;&#10;    &#124; &#123; basis&#58; &#39;unknown&#39; &#125;</code></pre> | What a connection cell shows. `team`: the shared state from the server's team status, judged by the |
| [RosterState](../entities/RosterState.md) | Type alias | 30 | `'loaded' \| 'loading' \| 'unavailable'` | Loaded: the roster was read in this request. Loading: the first read is under way. Unavailable: no key, or the read failed. |
| [TeamStatusIndex](../entities/TeamStatusIndex.md) | Type alias | 49 | `ReadonlyMap<number, AgentTeamMemberStatus> \| null` | The server's team status, by actor id; null when it cannot be read, so every agent falls back to last contact. |
| [ControllerState](../entities/ControllerState.md) | Type alias | 67 | `'current' \| 'not_current' \| 'unknown'` | — |
| [ReasoningTier](../entities/directoryModel_ReasoningTier.md) | Type alias | 141 | `(typeof REASONING_TIERS)[number]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `connectionLabelKey` | `(connection: DirectoryConnection)` | — | The translation key of a connection cell's label; team states share their words with Connect and the drawer. |
| `indexTeamStatus` | `(status: AgentTeamStatus \| null \| undefined) -> TeamStatusIndex` | — | — |
| `catalogModelName` | `(entry: Pick<AgentModelCatalogEntry, 'configured_model_alias' \| 'effort'>, effortLabel: (effort: ModelEffort) => string)` | — | The display name of a catalog entry, shared by the Connect picker, its Review and final step, and the |
| `reasoningTierLabel` | `(tier: ReasoningTier, bandLabel: (band: 'routine' \| 'standard' \| 'advanced') => string)` | — | A reasoning tier with its governed band name, such as "Routine (1)". The number stays the stored value; |
| `modelName` | `(binding: AgentModelBinding, effortLabel: (effort: ModelEffort) => string)` | — | The name of a binding's catalog entry, or the stable catalog key when the entry is not attached. |
| `actorName` | `(actor: AgentActorRosterItem)` | — | — |
| `directoryRoleOf` | `(role: string) -> DirectoryRole \| null` | — | The directory role of a server actor role (`pm`, `worker`, `verifier`), or null for a role the directory does not show. |
| `actorIdentityLabel` | `({ displayName, actorName: stableName, role, runtime, model }: ActorIdentity)` | — | The one label that names an actor wherever an operator picks or reads one: the display name, the stable |
| `rosterActorLabel` | `(actor: AgentActorRosterItem, translate?: (key: string) => string)` | — | The identity label of a roster actor: its display name, stable actor name and role. With `translate` the role |
| `agentStatus` | `(actors: AgentActorRosterItem[], rosterState: RosterState, now: number, team: TeamStatusIndex = null) -> AgentStatus` | — | The only place a model or connection is read for the directory. The connection comes from the team |
| `statusKnown` | `(status: AgentStatus \| null) -> status is AgentStatus` | — | True when a status was read from the roster rather than left Unknown. |
| `distinctRole` | `(row: DirectoryRow, entry: DirectoryActor) -> DirectoryRole \| null` | — | The role that tells this actor apart within its row, or null when it has none or shares it with another actor. |
| `buildDirectory` | `(profiles: TeamMemberProfile[], roster: AgentActorRosterItem[], rosterState: RosterState, now: number = Date.now(), team: TeamStatusIndex = null) -> DirectoryRow[]` | — | One list of everyone who can do work. A profile is an agent when its kind says so or when an |

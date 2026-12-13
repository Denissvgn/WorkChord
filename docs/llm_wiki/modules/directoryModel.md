# directoryModel Module

**Path:** `frontend/src/components/team/directoryModel.ts`

## Description

The pure model behind Members and the labels shared by the Team page. `buildDirectory` turns profiles, roster actors, model bindings and the team status into rows; a row can hold several actors (for example a Worker and a Reviewer), and its connection is the one nearest to working. The connection basis is `team` (shared state), `roster` (last contact), `none` or `unknown`.

Shared helpers other code must reuse: `actorIdentityLabel` and `rosterActorLabel` name an actor the same way wherever it is picked or read (display name, stable actor name when different, then role, runtime and model); `catalogModelName` gives a catalog entry's name with its recorded effort so entries differing only by effort stay distinct; `reasoningTierLabel`, `MODEL_EFFORT_LEVELS` and `REASONING_TIERS` carry the model form vocabulary; `connectionLabelKey` names the translation of a connection cell. A PM actor is the team's current PM only when the active topology says so; what a profile may take on is shown separately.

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
| Exports | `ActorIdentity`, `AgentStatus`, `CONTACT_WINDOW_MS`, `ControllerState`, `DirectoryActor`, `DirectoryConnection`, `DirectoryKind`, `DirectoryRole`, `DirectoryRow`, `HeldRole`, `MODEL_EFFORT_LEVELS`, `REASONING_TIERS`, `ReasoningTier`, `RosterContact`, `RosterState`, `TeamStatusIndex`, `UNKNOWN_STATUS`, `actorIdentityLabel`, `actorName`, `actorShortLabel`, `agentStatus`, `buildDirectory`, `catalogModelName`, `connectionKey`, `connectionLabelKey`, `directoryRoleOf`, `distinctRole`, `heldRoles`, `indexTeamStatus`, `indexTeamStatuses`, `modelKey`, `modelName`, `profileBeneath`, `reasoningTierLabel`, `rosterActorLabel`, `rowProfileName`, `sameForAllActors`, `singleAgent`, `statusKnown` |
| Constants | `CONTACT_WINDOW_MS`, `ROLE_ORDER`, `ACTOR_ROLES`, `MODE_ROLES`, `CONNECTION_RANK`, `MODEL_EFFORT_LEVELS`, `REASONING_TIERS`, `REASONING_TIER_BANDS`, `UNKNOWN_STATUS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/directoryModel.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/directoryModel.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (17) |
| Outbound | `frontend` (3) |

> All 20 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [AgentStatus](../entities/AgentStatus.md) | Interface | 37 | — | What an agent's model and connection cells show. |
| [TeamEntry](../entities/TeamEntry.md) | Interface | 52 | — | — |
| [DirectoryActor](../entities/directoryModel_DirectoryActor.md) | Interface | 90 | — | One agent actor as read from the roster: a profile can have several, for example a Worker and a Reviewer. |
| [DirectoryRow](../entities/DirectoryRow.md) | Interface | 101 | — | — |
| [ActorIdentity](../entities/ActorIdentity.md) | Interface | 204 | — | What an actor identity label is made of; the caller passes role, runtime and model already translated. |
| [HeldRole](../entities/HeldRole.md) | Interface | 291 | — | One role held on a row, with every actor that holds it; a PM is grouped by whether it is the current PM. |
| [DirectoryKind](../entities/DirectoryKind.md) | Type alias | 9 | `'person' \| 'agent' \| 'hybrid'` | What a row is, from its profile's kind: a hybrid profile is a hybrid whether or not its agent is linked and |
| [DirectoryRole](../entities/DirectoryRole.md) | Type alias | 10 | `'pm' \| 'worker' \| 'reviewer'` | — |
| [RosterContact](../entities/RosterContact.md) | Type alias | 16 | `'recent_contact' \| 'no_recent_contact' \| 'never_seen' \| 'waiting' \| 'disabled'` | Where only the roster is readable, an agent's last contact within `CONTACT_WINDOW_MS`: seen within it, |
| [DirectoryConnection](../entities/DirectoryConnection.md) | Type alias | 24 | <pre><code>&#124; &#123; basis&#58; &#39;team&#39;&#59; member&#58; MemberConnection &#125;&#10;    &#124; &#123; basis&#58; &#39;roster&#39;&#59; contact&#58; RosterContact &#125;&#10;    &#124; &#123; basis&#58; &#39;none&#39; &#125;&#10;    &#124; &#123; basis&#58; &#39;unknown&#39; &#125;</code></pre> | What a connection cell shows. `team`: the shared state from the server's team status, judged by the |
| [RosterState](../entities/RosterState.md) | Type alias | 34 | `'loaded' \| 'loading' \| 'unavailable'` | Loaded: the roster was read in this request. Loading: the first read is under way. Unavailable: no key, or the read failed. |
| [TeamStatusIndex](../entities/TeamStatusIndex.md) | Type alias | 58 | `{ entries: ReadonlyMap<number, TeamEntry>; complete: boolean } \| null` | — |
| [ControllerState](../entities/ControllerState.md) | Type alias | 99 | `'current' \| 'not_current' \| 'unknown'` | — |
| [ReasoningTier](../entities/directoryModel_ReasoningTier.md) | Type alias | 181 | `(typeof REASONING_TIERS)[number]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `indexTeamStatuses` | `(teams: { status?: AgentTeamStatus; label?: string }[]) -> TeamStatusIndex` | — | A primary belongs to a runtime team. Only older, single-PM responses can omit the flag safely. |
| `connectionLabelKey` | `(connection: DirectoryConnection)` | — | The translation key of a connection cell's label; team states share their words with Connect and the drawer. |
| `indexTeamStatus` | `(status: AgentTeamStatus)` | — | — |
| `catalogModelName` | `(entry: Pick<AgentModelCatalogEntry, 'configured_model_alias' \| 'effort'>, effortLabel: (effort: ModelEffort) => string)` | — | The display name of a catalog entry, shared by the Connect picker, its Review and final step, and the |
| `reasoningTierLabel` | `(tier: ReasoningTier, bandLabel: (band: 'routine' \| 'standard' \| 'advanced') => string)` | — | A reasoning tier with its governed band name, such as "Routine (1)". The number stays the stored value; |
| `modelName` | `(binding: AgentModelBinding, effortLabel: (effort: ModelEffort) => string)` | — | The name of a binding's catalog entry, or the stable catalog key when the entry is not attached. |
| `actorName` | `(actor: AgentActorRosterItem)` | — | — |
| `directoryRoleOf` | `(role: string) -> DirectoryRole \| null` | — | The directory role of a server actor role (`pm`, `worker`, `verifier`), or null for a role the directory does not show. |
| `actorIdentityLabel` | `({ displayName, actorName: stableName, role, runtime, model }: ActorIdentity)` | — | The one label that names an actor wherever an operator picks or reads one: the display name, the stable |
| `rosterActorLabel` | `(actor: AgentActorRosterItem, translate?: (key: string) => string)` | — | The identity label of a roster actor: its display name, stable actor name and role. With `translate` the role |
| `rowProfileName` | `(row: DirectoryRow)` | — | The name a row's profile goes by, whatever the row is named by in the directory. |
| `singleAgent` | `(row: DirectoryRow)` | — | Single agents use their registered identity. Shared profiles keep their own heading. |
| `profileBeneath` | `(row: DirectoryRow)` | — | — |
| `agentStatus` | `(actors: AgentActorRosterItem[], rosterState: RosterState, now: number, team: TeamStatusIndex = null) -> AgentStatus` | — | The only place a model or connection is read for the directory. The connection comes from the team |
| `statusKnown` | `(status: AgentStatus \| null) -> status is AgentStatus` | — | True when a status was read from the roster rather than left Unknown. |
| `distinctRole` | `(row: DirectoryRow, entry: DirectoryActor) -> DirectoryRole \| null` | — | The role that tells this actor apart within its row, or null when it has none or shares it with another actor. |
| `actorShortLabel` | `(row: DirectoryRow, entry: DirectoryActor) -> { role: DirectoryRole } \| { name: string }` | — | What tells this actor apart within its row, kept short: its role when no other actor shares it, otherwise its |
| `heldRoles` | `(row: DirectoryRow) -> HeldRole[]` | — | The roles held on a row, each once and in role order, so two Workers on one profile read as one Worker line with a count. |
| `modelKey` | `(status: AgentStatus)` | — | What a model cell shows, as a value two statuses can be compared by. |
| `connectionKey` | `(status: AgentStatus)` | — | What a connection cell shows, its state and any runtime identity condition, as a value two statuses can be compared by. |
| `sameForAllActors` | `(row: DirectoryRow, key: (status: AgentStatus) => string)` | — | Whether every actor of a row shows the same value, so the row can show that value once for all of them. |
| `buildDirectory` | `(profiles: TeamMemberProfile[], roster: AgentActorRosterItem[], rosterState: RosterState, now: number = Date.now(), team: TeamStatusIndex = null) -> DirectoryRow[]` | — | One list of everyone who can do work. A profile is an agent when its kind says so or when an |

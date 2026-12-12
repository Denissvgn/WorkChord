import type { AgentActorRosterItem, AgentModelBinding, AgentModelCatalogEntry, AgentTeamMemberStatus, AgentTeamStatus, ModelEffort } from '../../types/agent';
import type { TeamMemberProfile, TeamMemberProfileSkill } from '../../types/team';
import { memberConnection, type MemberConnection, type RuntimeIdentityCondition } from '../../features/agentTeamSetup/connectAgent';

/**
 * What a row is, from its profile's kind: a hybrid profile is a hybrid whether or not its agent is linked and
 * the roster is readable, so it never depends on the lock state. A row with no profile is an agent.
 */
export type DirectoryKind = 'person' | 'agent' | 'hybrid';
export type DirectoryRole = 'pm' | 'worker' | 'reviewer';
/**
 * Where only the roster is readable, an agent's last contact within `CONTACT_WINDOW_MS`: seen within it,
 * not seen within it, never seen, waiting to be connected (created, not yet turned on), or disabled.
 * Last contact alone never says that an agent is connected or can take work.
 */
export type RosterContact = 'recent_contact' | 'no_recent_contact' | 'never_seen' | 'waiting' | 'disabled';

/**
 * What a connection cell shows. `team`: the shared state from the server's team status, judged by the
 * topology's freshness limit. `roster`: last contact, for an actor the team status does not cover or
 * when that status cannot be read. `none`: a profile with no agent linked. `unknown`: the roster could
 * not be read.
 */
export type DirectoryConnection =
    | { basis: 'team'; member: MemberConnection }
    | { basis: 'roster'; contact: RosterContact }
    | { basis: 'none' }
    | { basis: 'unknown' };

/** The window last contact is judged by, only where the team status does not cover an agent. */
export const CONTACT_WINDOW_MS = 15 * 60 * 1000;

/** Loaded: the roster was read in this request. Loading: the first read is under way. Unavailable: no key, or the read failed. */
export type RosterState = 'loaded' | 'loading' | 'unavailable';

/** What an agent's model and connection cells show. */
export interface AgentStatus {
    /** The default model; null when it has none, undefined when it is Unknown. */
    model: AgentModelBinding | null | undefined;
    connection: DirectoryConnection;
    /** A runtime identity condition of any actor behind this status, so a row never hides one behind another actor's state. */
    identity: RuntimeIdentityCondition | null;
}

/** The translation key of a connection cell's label; team states share their words with Connect and the drawer. */
export const connectionLabelKey = (connection: DirectoryConnection) => {
    if (connection.basis === 'team') return `agentTeamSetup.connectionState.states.${connection.member.state}`;
    if (connection.basis === 'roster') return `teamPage.connection.${connection.contact}`;
    return connection.basis === 'none' ? 'teamPage.connection.no_actor' : 'teamPage.connection.unknown';
};

interface TeamEntry {
    member: AgentTeamMemberStatus;
    teamName: string;
    controller: ControllerState;
}

export type TeamStatusIndex = { entries: ReadonlyMap<number, TeamEntry>; complete: boolean } | null;

/** A primary belongs to a runtime team. Only older, single-PM responses can omit the flag safely. */
export function indexTeamStatuses(teams: { status?: AgentTeamStatus; label?: string }[]): TeamStatusIndex {
    const entries = new Map<number, TeamEntry>();
    let complete = teams.length > 0;
    for (const { status, label } of teams) {
        if (!status) {
            complete = false;
            continue;
        }
        const managers = status.members.filter(m => m.role === 'pm' && m.configured && !m.directory_archived && m.actor_id != null);
        const primaries = managers.filter(m => m.primary_pm === true);
        const primary = primaries.length === 1 ? primaries[0]
            : managers.length === 1 && managers[0].primary_pm == null ? managers[0] : null;
        for (const member of status.members) {
            if (member.actor_id == null || member.directory_archived) continue;
            const eligible = status.topology_state !== 'disabled' && member.configured && member.role === 'pm';
            let controller: ControllerState = 'not_current';
            if (eligible && member.primary_pm !== false) {
                if (!primary) controller = 'unknown';
                else if (member === primary) controller = 'current';
            }
            entries.set(member.actor_id, { member, teamName: label ?? status.topology_key ?? '', controller });
        }
    }
    return { entries, complete };
}

export const indexTeamStatus = (status: AgentTeamStatus) => indexTeamStatuses([{ status }]);

/** One agent actor as read from the roster: a profile can have several, for example a Worker and a Reviewer. */
export interface DirectoryActor {
    actor: AgentActorRosterItem;
    role: DirectoryRole | null;
    /** Whether a PM is primary for its own team. Null for other roles. */
    controller: ControllerState | null;
    teamName?: string;
    status: AgentStatus;
}

export type ControllerState = 'current' | 'not_current' | 'unknown';

export interface DirectoryRow {
    key: string;
    kind: DirectoryKind;
    name: string;
    /** First team label in directory order for a profile with one or more primary PMs. */
    primaryTeam?: string;
    /** Absent for an agent that has no profile yet. */
    profile: TeamMemberProfile | null;
    /** Every agent actor of this row, in role order. Empty for people, and for agents whose roster could not be read. */
    actors: DirectoryActor[];
    /** What the profile's assignment modes allow it to take on, in any topology; not a role it holds now. */
    allowedRoles: DirectoryRole[];
    skills: TeamMemberProfileSkill[];
    /** The first actor's model and the connection of the actor nearest to working; null for people. */
    status: AgentStatus | null;
    /** Whether the roster behind every status on this row could be read. */
    rosterState: RosterState;
}

const ROLE_ORDER: DirectoryRole[] = ['pm', 'worker', 'reviewer'];
const ACTOR_ROLES: Record<string, DirectoryRole> = { pm: 'pm', worker: 'worker', verifier: 'reviewer' };
const MODE_ROLES: Record<string, DirectoryRole> = { ownership: 'pm', execution: 'worker', verification: 'reviewer' };

const inRoleOrder = (roles: (DirectoryRole | null | undefined)[]) => ROLE_ORDER.filter(role => roles.includes(role));

const rolePosition = (role: DirectoryRole | null) => (role ? ROLE_ORDER.indexOf(role) : ROLE_ORDER.length);

const rosterContact = (actor: AgentActorRosterItem, now: number): RosterContact => {
    // An agent created and waiting to be connected is not enabled yet; without the team status it reads as waiting, not disabled.
    if (!actor.enabled && actor.lifecycle_state === 'onboarding') return 'waiting';
    if (!actor.enabled || actor.lifecycle_state === 'disabled') return 'disabled';
    if (!actor.last_seen_at) return 'never_seen';
    const seen = Date.parse(actor.last_seen_at);
    return Number.isFinite(seen) && now - seen <= CONTACT_WINDOW_MS ? 'recent_contact' : 'no_recent_contact';
};

/** The team status when it covers this actor, otherwise the roster's last contact. */
const connectionOf = (actor: AgentActorRosterItem, team: TeamStatusIndex, now: number): DirectoryConnection => {
    const memberStatus = team?.entries.get(actor.id)?.member;
    return memberStatus ? { basis: 'team', member: memberConnection(memberStatus) } : { basis: 'roster', contact: rosterContact(actor, now) };
};

/** For a row with several actors, the connection nearest to working: connected first, then ordered by how little remains. */
const CONNECTION_RANK: string[] = [
    'connected', 'observation_stale', 'awaiting_observation', 'acknowledgement_stale', 'identity_stale', 'identity_refused', 'awaiting_acknowledgement',
    'delivery_unconfirmed', 'disabled', 'not_configured', 'unknown', 'recent_contact', 'no_recent_contact', 'never_seen', 'waiting',
];
const connectionRank = (connection: DirectoryConnection) => {
    const key = connection.basis === 'team' ? connection.member.state : connection.basis === 'roster' ? connection.contact : connection.basis;
    const index = CONNECTION_RANK.indexOf(key);
    return index < 0 ? CONNECTION_RANK.length : index;
};

/**
 * The default model of an actor, from the roster alone. The roster lists the bindings of an enabled actor and of
 * one waiting to be connected, so a waiting agent shows the model it will run; a disabled actor has none.
 */
const defaultBinding = (actor: AgentActorRosterItem): AgentModelBinding | null => {
    const usable = actor.eligible_model_bindings.filter(binding => binding.enabled);
    return usable.find(binding => binding.is_default) ?? usable[0] ?? null;
};

/**
 * The display name of a catalog entry, shared by the Connect picker, its Review and final step, and the
 * Team pages. It is the configured alias, with the recorded effort in brackets. Two entries that differ
 * only by effort keep distinct names. The caller translates the effort label.
 */
export const catalogModelName = (
    entry: Pick<AgentModelCatalogEntry, 'configured_model_alias' | 'effort'>,
    effortLabel: (effort: ModelEffort) => string,
) => {
    const { configured_model_alias: alias, effort } = entry;
    return alias && effort && effort !== 'unknown' ? `${alias} (${effortLabel(effort)})` : alias;
};

/** The reasoning-effort choices a catalog entry can record, in form order. */
export const MODEL_EFFORT_LEVELS: ModelEffort[] = ['unknown', 'low', 'medium', 'high', 'xhigh', 'max'];

/** The stored reasoning tiers, in form order. Each is shown with its governed band name. */
export const REASONING_TIERS = [1, 2, 3] as const;
export type ReasoningTier = (typeof REASONING_TIERS)[number];
const REASONING_TIER_BANDS = { 1: 'routine', 2: 'standard', 3: 'advanced' } as const;

/**
 * A reasoning tier with its governed band name, such as "Routine (1)". The number stays the stored value;
 * the caller translates the band name from the model administration tier names, which agree with the
 * masculine "reasoning tier" noun in each language.
 */
export const reasoningTierLabel = (tier: ReasoningTier, bandLabel: (band: 'routine' | 'standard' | 'advanced') => string) => (
    `${bandLabel(REASONING_TIER_BANDS[tier])} (${tier})`
);

/** The name of a binding's catalog entry, or the stable catalog key when the entry is not attached. */
export const modelName = (binding: AgentModelBinding, effortLabel: (effort: ModelEffort) => string) => (
    binding.model_catalog ? catalogModelName(binding.model_catalog, effortLabel) : binding.model_catalog_key ?? ''
);

export const actorName = (actor: AgentActorRosterItem) => actor.display_name || actor.name;

/** The directory role of a server actor role (`pm`, `worker`, `verifier`), or null for a role the directory does not show. */
export const directoryRoleOf = (role: string): DirectoryRole | null => ACTOR_ROLES[role] ?? null;

/** What an actor identity label is made of; the caller passes role, runtime and model already translated. */
export interface ActorIdentity {
    displayName?: string | null;
    /** The stable actor name: `name` in the roster, `actor_name` in the manifest. */
    actorName?: string | null;
    role?: string | null;
    runtime?: string | null;
    model?: string | null;
}

/**
 * The one label that names an actor wherever an operator picks or reads one: the display name, the stable
 * actor name in parentheses when it differs, then role, runtime and model where they are known, joined by
 * " · ". Actors that share a profile or a display name stay apart through the stable actor name. Every
 * surface that lists actors builds its label here, so the same actor reads the same everywhere.
 */
export const actorIdentityLabel = ({ displayName, actorName: stableName, role, runtime, model }: ActorIdentity) => {
    const display = displayName?.trim() || '';
    const stable = stableName?.trim() || '';
    const name = display && stable && display !== stable ? `${display} (${stable})` : display || stable;
    return [name, role, runtime, model].filter(part => Boolean(part && part.trim())).join(' · ');
};

/**
 * The identity label of a roster actor: its display name, stable actor name and role. With `translate` the role
 * is shown in the interface language (a role the directory does not know keeps its server value); without it
 * the label carries no role. Use this wherever a roster actor is named, so no surface composes its own.
 */
export const rosterActorLabel = (actor: AgentActorRosterItem, translate?: (key: string) => string) => {
    const role = directoryRoleOf(actor.role);
    return actorIdentityLabel({
        displayName: actor.display_name, actorName: actor.name,
        role: translate ? (role ? translate(`teamPage.roles.${role}`) : actor.role) : null,
    });
};

/** The name a row's profile goes by, whatever the row is named by in the directory. */
export const rowProfileName = (row: DirectoryRow) => row.profile?.display_name ?? row.name;

/** Single agents use their registered identity. Shared profiles keep their own heading. */
export const singleAgent = (row: DirectoryRow) =>
    row.kind !== 'person' && row.actors.length === 1 ? row.actors[0].actor : null;
export const profileBeneath = (row: DirectoryRow) => {
    const actor = singleAgent(row);
    return actor && row.profile && row.profile.display_name !== actorName(actor) ? row.profile.display_name : null;
};

export const UNKNOWN_STATUS: AgentStatus = { model: undefined, connection: { basis: 'unknown' }, identity: null };

/**
 * The only place a model or connection is read for the directory. The connection comes from the team
 * status where it covers the actor, and from the roster's last contact otherwise. It says Unknown
 * whenever the roster is not loaded, so actors cached from an earlier read never show a state after a
 * refresh fails.
 */
export const agentStatus = (
    actors: AgentActorRosterItem[], rosterState: RosterState, now: number, team: TeamStatusIndex = null,
): AgentStatus => {
    if (rosterState !== 'loaded') return UNKNOWN_STATUS;
    const connections = actors.map(actor => connectionOf(actor, team, now)).sort((a, b) => connectionRank(a) - connectionRank(b));
    return {
        model: actors[0] ? defaultBinding(actors[0]) : null,
        connection: connections[0] ?? { basis: 'none' },
        identity: connections.flatMap(connection => (connection.basis === 'team' && connection.member.identity ? [connection.member.identity] : []))[0] ?? null,
    };
};

/** True when a status was read from the roster rather than left Unknown. */
export const statusKnown = (status: AgentStatus | null): status is AgentStatus => status !== null && status.connection.basis !== 'unknown';

/** The role that tells this actor apart within its row, or null when it has none or shares it with another actor. */
export const distinctRole = (row: DirectoryRow, entry: DirectoryActor): DirectoryRole | null => (
    entry.role && row.actors.filter(other => other.role === entry.role).length === 1 ? entry.role : null
);

/**
 * What tells this actor apart within its row, kept short: its role when no other actor shares it, otherwise its
 * display name when no other actor of the row goes by it, otherwise its stable actor name. The full identity
 * label belongs in a title or the drawer.
 */
export const actorShortLabel = (row: DirectoryRow, entry: DirectoryActor): { role: DirectoryRole } | { name: string } => {
    const role = distinctRole(row, entry);
    if (role) return { role };
    const display = actorName(entry.actor);
    return row.actors.filter(other => actorName(other.actor) === display).length === 1 ? { name: display } : { name: entry.actor.name };
};

/** One role held on a row, with every actor that holds it; a PM is grouped by whether it is the current PM. */
export interface HeldRole {
    role: DirectoryRole;
    controller: ControllerState | null;
    entries: DirectoryActor[];
}

/** The roles held on a row, each once and in role order, so two Workers on one profile read as one Worker line with a count. */
export const heldRoles = (row: DirectoryRow): HeldRole[] => {
    const groups: HeldRole[] = [];
    for (const entry of row.actors) {
        if (!entry.role) continue;
        const group = groups.find(item => item.role === entry.role && item.controller === entry.controller);
        if (group) group.entries.push(entry);
        else groups.push({ role: entry.role, controller: entry.controller, entries: [entry] });
    }
    return groups;
};

/** What a model cell shows, as a value two statuses can be compared by. */
export const modelKey = (status: AgentStatus) => {
    if (status.model === undefined) return 'unknown';
    return status.model ? `model:${modelName(status.model, effort => effort)}` : 'none';
};

/** What a connection cell shows, its state and any runtime identity condition, as a value two statuses can be compared by. */
export const connectionKey = (status: AgentStatus) => `${connectionLabelKey(status.connection)}|${status.identity ?? ''}`;

/** Whether every actor of a row shows the same value, so the row can show that value once for all of them. */
export const sameForAllActors = (row: DirectoryRow, key: (status: AgentStatus) => string) => (
    row.actors.length > 0 && new Set(row.actors.map(entry => key(entry.status))).size === 1
);

const profileRoles = (profile: TeamMemberProfile) => inRoleOrder(profile.assignment_modes.map(mode => MODE_ROLES[mode]));

const directoryActor = (actor: AgentActorRosterItem, rosterState: RosterState, now: number, team: TeamStatusIndex): DirectoryActor => ({
    actor,
    role: ACTOR_ROLES[actor.role] ?? null,
    controller: actor.role === 'pm' ? team?.entries.get(actor.id)?.controller ?? (team?.complete ? 'not_current' : 'unknown') : null,
    teamName: team?.entries.get(actor.id)?.teamName,
    status: agentStatus([actor], rosterState, now, team),
});

/**
 * One list of everyone who can do work. A profile is an agent when its kind says so or when an
 * agent actor is linked to it; every actor linked to a profile is kept on that profile's row, and
 * an actor without a profile is listed on its own.
 */
export const buildDirectory = (
    profiles: TeamMemberProfile[],
    roster: AgentActorRosterItem[],
    rosterState: RosterState,
    now: number = Date.now(),
    team: TeamStatusIndex = null,
): DirectoryRow[] => {
    const profileIds = new Set(profiles.map(profile => profile.id));
    const actorsByProfile = new Map<number, DirectoryActor[]>();
    const unlinked: DirectoryActor[] = [];
    const names = new Map<string, number>();
    for (const actor of roster) {
        if (actor.directory_archived) continue;
        const name = actorName(actor);
        names.set(name, (names.get(name) ?? 0) + 1);
        const entry = directoryActor(actor, rosterState, now, rosterState === 'loaded' ? team : null);
        if (actor.profile_id != null && profileIds.has(actor.profile_id)) {
            actorsByProfile.set(actor.profile_id, [...(actorsByProfile.get(actor.profile_id) ?? []), entry]);
        } else {
            unlinked.push(entry);
        }
    }

    // A row's kind comes from its profile, never from its linked actors, so it reads the same locked and unlocked.
    // A person's profile keeps any actor linked to it on its row; that actor is not given work through the person.
    const agentRow = (key: string, name: string, profile: TeamMemberProfile | null, linked: DirectoryActor[], kind: DirectoryKind): DirectoryRow => {
        const actors = [...linked].sort((a, b) => rolePosition(a.role) - rolePosition(b.role) || a.actor.id - b.actor.id);
        const single = kind !== 'person' && actors.length === 1 ? actors[0].actor : null;
        const shown = single && (actorName(single) !== name || (names.get(name) ?? 0) > 1) ? rosterActorLabel(single) : name;
        const primaryTeam = actors.filter(a => a.controller === 'current')
            .map(a => a.teamName ?? '').sort((a, b) => a.localeCompare(b))[0];
        return {
            key,
            kind,
            name: shown,
            primaryTeam,
            profile,
            actors,
            allowedRoles: profile ? profileRoles(profile) : [],
            skills: profile?.skills ?? [],
            status: agentStatus(actors.map(entry => entry.actor), rosterState, now, team),
            rosterState,
        };
    };

    const rows: DirectoryRow[] = profiles.map(profile => {
        const linked = actorsByProfile.get(profile.id) ?? [];
        if (profile.profile_kind === 'human') {
            if (linked.length) return agentRow(`profile-${profile.id}`, profile.display_name, profile, linked, 'person');
        } else {
            const kind: DirectoryKind = profile.profile_kind === 'hybrid' ? 'hybrid' : 'agent';
            return agentRow(`profile-${profile.id}`, profile.display_name, profile, linked, kind);
        }
        return {
            key: `profile-${profile.id}`,
            kind: 'person',
            name: profile.display_name,
            profile,
            actors: [],
            allowedRoles: profileRoles(profile),
            skills: profile.skills,
            status: null,
            rosterState,
        };
    });
    for (const entry of unlinked) rows.push(agentRow(`actor-${entry.actor.id}`, rosterActorLabel(entry.actor), null, [entry], 'agent'));
    return rows.sort((a, b) => {
        const first = a.primaryTeam;
        const second = b.primaryTeam;
        if (first === undefined && second !== undefined) return 1;
        if (first !== undefined && second === undefined) return -1;
        return (first ?? '').localeCompare(second ?? '') || a.name.localeCompare(b.name) || a.key.localeCompare(b.key);
    });
};

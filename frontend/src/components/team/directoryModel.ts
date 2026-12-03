import type { AgentActorRosterItem, AgentModelBinding, AgentTeamMemberStatus, AgentTeamStatus, ModelEffort } from '../../types/agent';
import type { TeamMemberProfile, TeamMemberProfileSkill } from '../../types/team';
import { memberConnection, type MemberConnection, type RuntimeIdentityCondition } from '../../features/agentTeamSetup/connectAgent';

export type DirectoryKind = 'person' | 'agent';
export type DirectoryRole = 'pm' | 'worker' | 'reviewer';
/**
 * Where only the roster is readable, an agent's last contact within `CONTACT_WINDOW_MS`: seen within it,
 * not seen within it, never seen, or disabled. Last contact alone never says that an agent is connected
 * or can take work.
 */
export type RosterContact = 'recent_contact' | 'no_recent_contact' | 'never_seen' | 'disabled';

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

/** The server's team status, by actor id; null when it cannot be read, so every agent falls back to last contact. */
export type TeamStatusIndex = ReadonlyMap<number, AgentTeamMemberStatus> | null;

export const indexTeamStatus = (status: AgentTeamStatus | null | undefined): TeamStatusIndex => (
    status ? new Map(status.members.flatMap(member => (member.actor_id == null ? [] : [[member.actor_id, member] as const]))) : null
);

/** One agent actor as read from the roster: a profile can have several, for example a Worker and a Reviewer. */
export interface DirectoryActor {
    actor: AgentActorRosterItem;
    role: DirectoryRole | null;
    status: AgentStatus;
}

export interface DirectoryRow {
    key: string;
    kind: DirectoryKind;
    name: string;
    /** Absent for an agent that has no profile yet. */
    profile: TeamMemberProfile | null;
    /** Every agent actor of this row, in role order. Empty for people, and for agents whose roster could not be read. */
    actors: DirectoryActor[];
    roles: DirectoryRole[];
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
    if (!actor.enabled || actor.lifecycle_state === 'disabled') return 'disabled';
    if (!actor.last_seen_at) return 'never_seen';
    const seen = Date.parse(actor.last_seen_at);
    return Number.isFinite(seen) && now - seen <= CONTACT_WINDOW_MS ? 'recent_contact' : 'no_recent_contact';
};

/** The team status when it covers this actor, otherwise the roster's last contact. */
const connectionOf = (actor: AgentActorRosterItem, team: TeamStatusIndex, now: number): DirectoryConnection => {
    const memberStatus = team?.get(actor.id);
    return memberStatus ? { basis: 'team', member: memberConnection(memberStatus) } : { basis: 'roster', contact: rosterContact(actor, now) };
};

/** For a row with several actors, the connection nearest to working: connected first, then ordered by how little remains. */
const CONNECTION_RANK: string[] = [
    'connected', 'observation_stale', 'awaiting_observation', 'acknowledgement_stale', 'identity_stale', 'identity_refused', 'awaiting_acknowledgement',
    'disabled', 'not_configured', 'unknown', 'recent_contact', 'no_recent_contact', 'never_seen',
];
const connectionRank = (connection: DirectoryConnection) => {
    const key = connection.basis === 'team' ? connection.member.state : connection.basis === 'roster' ? connection.contact : connection.basis;
    const index = CONNECTION_RANK.indexOf(key);
    return index < 0 ? CONNECTION_RANK.length : index;
};

const defaultBinding = (actor: AgentActorRosterItem): AgentModelBinding | null => {
    const usable = actor.eligible_model_bindings.filter(binding => binding.enabled);
    return usable.find(binding => binding.is_default) ?? usable[0] ?? null;
};

/**
 * Two catalog entries for one runtime model differ only by effort, so a recorded effort is part of the
 * name, in the label the caller translates.
 */
export const modelName = (binding: AgentModelBinding, effortLabel: (effort: ModelEffort) => string) => {
    const alias = binding.model_catalog?.configured_model_alias ?? binding.model_catalog_key ?? '';
    const effort = binding.model_catalog?.effort;
    return alias && effort && effort !== 'unknown' ? `${alias} (${effortLabel(effort)})` : alias;
};

export const actorName = (actor: AgentActorRosterItem) => actor.display_name || actor.name;

export const UNKNOWN_STATUS: AgentStatus = { model: undefined, connection: { basis: 'unknown' }, identity: null };

/**
 * The only place a model or connection is read for the directory. The connection comes from the team
 * status where it covers the actor, and from the roster's last contact otherwise. It says Unknown
 * whenever the roster is not loaded, so actors cached from an earlier read never show a state after a
 * refresh fails.
 */
export const agentStatus = (actors: AgentActorRosterItem[], rosterState: RosterState, now: number, team: TeamStatusIndex = null): AgentStatus => {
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

const profileRoles = (profile: TeamMemberProfile) => inRoleOrder(profile.assignment_modes.map(mode => MODE_ROLES[mode]));

const directoryActor = (actor: AgentActorRosterItem, rosterState: RosterState, now: number, team: TeamStatusIndex): DirectoryActor => ({
    actor,
    role: ACTOR_ROLES[actor.role] ?? null,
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
    for (const actor of roster) {
        const entry = directoryActor(actor, rosterState, now, team);
        if (actor.profile_id != null && profileIds.has(actor.profile_id)) {
            actorsByProfile.set(actor.profile_id, [...(actorsByProfile.get(actor.profile_id) ?? []), entry]);
        } else {
            unlinked.push(entry);
        }
    }

    const agentRow = (key: string, name: string, profile: TeamMemberProfile | null, linked: DirectoryActor[]): DirectoryRow => {
        const actors = [...linked].sort((a, b) => rolePosition(a.role) - rolePosition(b.role) || a.actor.id - b.actor.id);
        const actorRoles = inRoleOrder(actors.map(entry => entry.role));
        return {
            key,
            kind: 'agent',
            name,
            profile,
            actors,
            roles: actorRoles.length || !profile ? actorRoles : profileRoles(profile),
            skills: profile?.skills ?? [],
            status: agentStatus(actors.map(entry => entry.actor), rosterState, now, team),
            rosterState,
        };
    };

    const rows: DirectoryRow[] = profiles.map(profile => {
        const linked = actorsByProfile.get(profile.id) ?? [];
        if (linked.length || profile.profile_kind === 'agent') return agentRow(`profile-${profile.id}`, profile.display_name, profile, linked);
        return {
            key: `profile-${profile.id}`,
            kind: 'person',
            name: profile.display_name,
            profile,
            actors: [],
            roles: profileRoles(profile),
            skills: profile.skills,
            status: null,
            rosterState,
        };
    });
    for (const entry of unlinked) rows.push(agentRow(`actor-${entry.actor.id}`, actorName(entry.actor), null, [entry]));
    return rows.sort((a, b) => a.name.localeCompare(b.name));
};

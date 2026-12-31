import type { AgentActorRosterItem, AgentAssignmentReadItem, AgentTeamMemberStatus, AgentTeamRole, AgentTeamStatus } from '../../types/agent';
import type { Task } from '../../types/task';
import { isEndedState, stateOf } from '../../utils/taskState';
import { deliveryStateOf, isAcceptedAwaiting, reviewUnknown } from '../deliveryState';
import { memberConnection, runtimeOfReference, type AgentRuntime, type MemberConnectionState } from './connectAgent';

/**
 * What open agent work is waiting for: to be sent, to be begun, to be reviewed, or to be given to a
 * reviewer. The `unread` steps are for a session that may not read the task's assignments, so it
 * cannot tell whether work was sent or who reviews it.
 */
export type WaitingStep = 'dispatch' | 'execution' | 'review' | 'reviewRouting' | 'unread' | 'reviewUnread';

/**
 * Whether one agent can take the step, as far as the reads show. `unknown` is never treated as
 * reachable, and `connected` says only that contact is current, not that work can start.
 */
export type RuntimeState = 'connected' | 'busy' | 'unknown' | 'stale' | 'unseen' | 'unacknowledged' | 'notReady' | 'unsupported' | 'setup' | 'missing';

/** Nearest to doing the step first: a role with several agents reads as the best of them. */
const RANK: RuntimeState[] = ['connected', 'busy', 'unknown', 'stale', 'unseen', 'unacknowledged', 'notReady', 'unsupported', 'setup', 'missing'];
export const bestState = (states: RuntimeState[]): RuntimeState => RANK.find(state => states.includes(state)) ?? 'missing';

const ASSIGNMENT_MODE: Record<AgentTeamRole, string> = { pm: 'ownership', worker: 'execution', verifier: 'verification' };

/** The state of the assignment that gives this task to the agent, so that its own entry is not counted as other work. */
export type OwnAssignment = 'queued' | 'accepted' | null;

export const runtimeState = (member: AgentTeamMemberStatus, own: OwnAssignment = null): RuntimeState => {
    const connection = memberConnection(member).state;
    if (connection === 'not_configured') return 'missing';
    if (connection === 'delivery_unconfirmed' || connection === 'disabled') return 'setup';
    // An outdated contract or a missing assignment mode cannot be fixed by reconnecting.
    if (member.blocker_codes.includes('stored_contract_outdated')
        || (member.handoff && !member.handoff.supported_assignment_modes.includes(ASSIGNMENT_MODE[member.role]))) return 'unsupported';
    if (connection === 'observation_stale') return 'stale';
    if (connection === 'awaiting_observation') return 'unseen';
    if (connection === 'unknown') return 'unknown';
    if (connection !== 'connected') return 'unacknowledged';
    if (!member.runtime_ready) return 'notReady';
    const busy = (member.running_runs ?? 0) > 0
        || (member.accepted_assignments ?? 0) > (own === 'accepted' ? 1 : 0)
        || (member.queued_assignments ?? 0) > (own === 'queued' ? 1 : 0);
    return busy ? 'busy' : 'connected';
};

export const liveAssignment = (rows: AgentAssignmentReadItem[], purpose: 'execution' | 'verification') =>
    rows.find(row => row.purpose === purpose && (row.state === 'queued' || row.state === 'accepted'));

/**
 * Whether a task can be waiting for an agent at all, judged from the task alone. Ended, blocked,
 * deferred and begun work waits for something else, and so does an approval held for a merge. A held
 * flag without review evidence leaves open which it is, so no wait is claimed either.
 */
export const mayWaitForAgent = (task: Task, agentAssignee: boolean) => {
    const state = stateOf(task);
    if (task.status === 'closed' || isEndedState(state) || state === 'postponed' || task.is_composite
        || isAcceptedAwaiting(deliveryStateOf(task))
        || (task.status === 'resolved' && task.accepted_awaiting_merge && reviewUnknown(task))
        || task.blocked_reason || task.effective_is_deferred) return false;
    if (task.status === 'resolved') return agentAssignee || Boolean(task.brief?.routing?.reviewer?.profile_id);
    return !task.claimed_by && !task.retained_work && (agentAssignee || Boolean(task.agent_working));
};

export const waitingStep = (
    task: Task,
    agentAssignee: boolean,
    execution: AgentAssignmentReadItem | undefined,
    verification: AgentAssignmentReadItem | undefined,
    now: number = Date.now(),
): WaitingStep | null => {
    if (!mayWaitForAgent(task, agentAssignee)) return null;
    if (task.status === 'resolved') {
        // A stale assignment is still listed, but nobody can give a verdict that counts on it.
        const review = task.delivery_evidence?.review;
        const stale = review?.state === 'stale' && review.assignment_id === verification?.id;
        return verification && !stale ? 'review' : 'reviewRouting';
    }
    // Work queued for a later date waits for the date, not for a runtime.
    if (execution?.not_before && Date.parse(execution.not_before) > now) return null;
    if (execution) return 'execution';
    return task.agent_working ? null : 'dispatch';
};

export interface TeamRead { status: AgentTeamStatus; label?: string }

export interface WaitingSources {
    teams: TeamRead[];
    /** Null when the roster could not be read. */
    roster: AgentActorRosterItem[] | null;
    /** The runtime reference of a member, by `teamKey/actorKey`. */
    runtimeRefs: ReadonlyMap<string, string>;
}

export interface Candidate {
    actorId: number | null;
    name: string;
    state: RuntimeState;
    /** The team view's own state for this member, so both places use the same words. */
    connection: MemberConnectionState | null;
    lastSeen: string | null;
    /** `other` covers an unfamiliar and a missing runtime label alike. */
    runtime: AgentRuntime;
    teamKey: string | null;
    teamName: string | null;
}

export interface RoleWait {
    role: AgentTeamRole;
    state: RuntimeState;
    candidates: Candidate[];
    /** The profile the role was looked up by, so that a role with no agent can still be opened in Team. */
    profileId?: number;
}

const roleWait = (role: AgentTeamRole, candidates: Candidate[], empty: RuntimeState = 'missing', profileId?: number): RoleWait => (
    { role, candidates, profileId, state: candidates.length ? bestState(candidates.map(item => item.state)) : empty }
);

const memberCandidate = (team: TeamRead, member: AgentTeamMemberStatus, sources: WaitingSources, own: OwnAssignment): Candidate => ({
    actorId: member.actor_id,
    name: member.display_name,
    state: runtimeState(member, own),
    connection: memberConnection(member).state,
    lastSeen: member.last_seen_at,
    runtime: runtimeOfReference(sources.runtimeRefs.get(`${team.status.topology_key}/${member.actor_key}`)),
    teamKey: team.status.topology_key,
    teamName: team.label ?? null,
});

/**
 * One actor, from the team status that covers it. Without one, only what the roster says is shown:
 * the last contact and whether the actor is turned off, never a claim that it is reachable.
 */
const actorCandidate = (
    actorId: number, role: AgentTeamRole, sources: WaitingSources, own: OwnAssignment, fallbackName: string,
): Candidate => {
    for (const team of sources.teams) {
        const member = team.status.members.find(item => item.actor_id === actorId && item.role === role);
        if (member) return memberCandidate(team, member, sources, own);
    }
    const actor = sources.roster?.find(item => item.id === actorId);
    const off = actor && (actor.directory_archived || !actor.enabled || actor.lifecycle_state === 'disabled');
    return {
        actorId,
        name: actor?.display_name || actor?.name || fallbackName,
        state: off ? 'setup' : 'unknown',
        connection: null,
        lastSeen: actor?.last_seen_at ?? null,
        runtime: 'other',
        teamKey: null,
        teamName: null,
    };
};

const profileCandidates = (profileId: number, role: 'worker' | 'verifier', sources: WaitingSources) => (sources.roster ?? [])
    .filter(actor => actor.role === role && actor.profile_id === profileId && !actor.directory_archived)
    .map(actor => actorCandidate(actor.id, role, sources, null, actor.name));

/** The members of one role in the teams that hold the named candidates. */
const teamRole = (role: AgentTeamRole, beside: Candidate[], sources: WaitingSources): Candidate[] | null => {
    const keys = new Set(beside.map(item => item.teamKey).filter(Boolean));
    const teams = sources.teams.filter(team => keys.has(team.status.topology_key));
    if (!teams.length) return null;
    return teams.flatMap(team => team.status.members
        .filter(member => member.role === role && !member.directory_archived
            // Only the primary project manager dispatches for the team.
            && (role !== 'pm' || (member.configured && member.primary_pm !== false)))
        .map(member => memberCandidate(team, member, sources, null)));
};

export interface WaitingPlan {
    step: WaitingStep;
    execution?: AgentAssignmentReadItem;
    verification?: AgentAssignmentReadItem;
    /** The assignee's profile: null without one, undefined while it is not known. */
    assigneeProfileId: number | null | undefined;
    reviewerProfileId: number | null | undefined;
    /** Whether the planned reviewer profile is a person, who has no runtime; undefined while not known. */
    reviewerIsPerson: boolean | undefined;
}

const assignmentName = (row: AgentAssignmentReadItem) => row.actor?.display_name || row.actor?.name || `#${row.actor_id}`;

/** The roles this step needs, in the order the work passes through them. */
export const waitingRoles = (plan: WaitingPlan, sources: WaitingSources): RoleWait[] => {
    const own = (row: AgentAssignmentReadItem): OwnAssignment => (row.state === 'accepted' ? 'accepted' : 'queued');
    if (plan.step === 'execution' && plan.execution) {
        return [roleWait('worker', [actorCandidate(plan.execution.actor_id, 'worker', sources, own(plan.execution), assignmentName(plan.execution))])];
    }
    if (plan.step === 'review' && plan.verification) {
        return [roleWait('verifier', [actorCandidate(plan.verification.actor_id, 'verifier', sources, own(plan.verification), assignmentName(plan.verification))])];
    }
    const workers = plan.assigneeProfileId ? profileCandidates(plan.assigneeProfileId, 'worker', sources) : [];
    const workerUnknown = sources.roster === null || plan.assigneeProfileId === undefined;
    const roles: RoleWait[] = [];
    if (plan.step === 'dispatch' || plan.step === 'unread') {
        roles.push(roleWait('worker', workers, workerUnknown ? 'unknown' : 'missing', plan.assigneeProfileId ?? undefined));
    }
    const planned = plan.reviewerProfileId ? profileCandidates(plan.reviewerProfileId, 'verifier', sources) : null;
    if (planned) {
        if (planned.length) roles.push(roleWait('verifier', planned));
        else if (plan.reviewerIsPerson !== true) {
            roles.push(roleWait('verifier', [], sources.roster === null || plan.reviewerIsPerson === undefined ? 'unknown' : 'missing',
                plan.reviewerProfileId ?? undefined));
        }
    } else {
        const reviewers = teamRole('verifier', workers, sources);
        if (reviewers) roles.push(roleWait('verifier', reviewers));
    }
    // A reviewer who is a person needs no agent to route the work to.
    if ((plan.step === 'reviewRouting' || plan.step === 'reviewUnread') && !roles.length) return [];
    const managers = teamRole('pm', [...workers, ...roles.flatMap(role => role.candidates)], sources);
    if (managers) roles.push(roleWait('pm', managers));
    return roles;
};

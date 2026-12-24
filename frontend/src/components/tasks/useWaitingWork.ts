import { useQueries, useQuery } from '@tanstack/react-query';
import type { Task } from '../../types/task';
import { agentService } from '../../services/agentService';
import { teamService } from '../../services/teamService';
import { useAdminAccess } from '../../hooks/useAdminAccess';
import { useIdentity } from '../../features/identity/identityContext';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { refusedRead } from '../../features/agentTeamSetup/teamQueries';
import {
    liveAssignment, mayWaitForAgent, waitingRoles, waitingStep, type RoleWait, type TeamRead, type WaitingStep,
} from '../../features/agentTeamSetup/waitingWork';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { useDirectoryTeams } from '../team/useDirectoryTeams';

/** How often contact is read again while the task is open, as the team view does. */
const READ_AGAIN_MS = 30_000;

/** `restricted`: the session may not read runtime contact. `failed`: it may, but the read did not succeed. */
export type ContactReads = 'reading' | 'restricted' | 'failed' | 'ready';

export interface WaitingWork {
    step: WaitingStep;
    /** Who holds the task, from the assignment read every reader of the task has. */
    assigned: { name: string; role: 'worker' | 'verifier' } | null;
    contact: ContactReads;
    roles: RoleWait[];
    retry: () => void;
}

/**
 * Why open agent work has not moved, from reads only: the task's assignments, the team status and
 * roster the team view shows, and the runtime reference of each member. Nothing here starts, sends
 * or changes work, and the team reads are shared between tasks.
 */
export const useWaitingWork = (task: Task, assignee: { agent: boolean; profileId: number | null | undefined }) => {
    const relevant = mayWaitForAgent(task, assignee.agent);
    const { hasAdminAccess } = useAdminAccess();
    const { readOnly } = useReadOnly();
    const identity = useIdentity()?.identity;
    // A read-only session changes nothing and so holds no admin view, but the server serves these
    // reads to one that belongs to an owner or operator, and to an agent's read-only admin session.
    const mayReadContact = hasAdminAccess || Boolean(identity?.agent_admin_session)
        || (identity?.access === 'observe' && (identity.workspace_role === 'owner' || identity.workspace_role === 'operator'));
    const readContact = relevant && mayReadContact;

    // feedback-policy: query loading,error,retry,empty - the notice shows loading and a retry; with nothing to say it is left out.
    const assignments = useQuery({
        queryKey: ['agent-assignments', 'person', task.id],
        queryFn: ({ signal }) => agentService.listTaskAssignmentsAsPerson(task.id, signal),
        enabled: relevant,
        refetchOnMount: 'always',
        retry: protectedQueryRetry,
    });
    const teams = useDirectoryTeams(readContact, !readOnly, READ_AGAIN_MS);
    // feedback-policy: query loading,error,retry,empty - without the roster a role with no assignment reads as unknown.
    const roster = useQuery({
        queryKey: ['agent-actor-roster', true, 'directory'],
        queryFn: () => agentService.getActorRoster(true, true),
        enabled: readContact,
        retry: false,
        refetchInterval: query => (refusedRead(query.state.error) ? false : READ_AGAIN_MS),
    });
    const keys = teams.teams.flatMap(team => (team.status?.topology_key ? [team.status.topology_key] : []));
    // feedback-policy: query loading,error,retry,empty - a runtime label that cannot be read shows as not identified.
    const topologies = useQueries({
        queries: keys.map(key => ({
            queryKey: ['agent-team-setup', 'topology', key],
            queryFn: () => agentService.getAgentTeamTopology(key),
            staleTime: 5 * 60_000,
            retry: false,
        })),
    });

    const rows = assignments.data ?? [];
    const execution = liveAssignment(rows, 'execution');
    const verification = liveAssignment(rows, 'verification');
    const rosterRows = readContact && !roster.isError && roster.fetchStatus !== 'paused' ? roster.data ?? null : null;
    const reviewerProfileId = task.brief?.routing?.reviewer?.profile_id;
    const reviewerHasAgent = rosterRows?.some(actor => actor.role === 'verifier' && actor.profile_id === reviewerProfileId);
    // A session refused the assignments, such as an agent's read-only one, still gets the contact it may read.
    const withoutAssignments = relevant && mayReadContact && assignments.isError && refusedRead(assignments.error);
    // An assignment changes without a new task version, so a read kept from an earlier view may name
    // a reviewer the task no longer has. Only a read made for this view names a wait.
    let step = assignments.isSuccess && assignments.isFetchedAfterMount ? waitingStep(task, assignee.agent, execution, verification) : null;
    if (withoutAssignments) step = task.status === 'resolved' ? 'reviewUnread' : 'unread';
    const toReviewer = step === 'reviewRouting' || step === 'reviewUnread';
    // A planned reviewer with no agent may be a person, whom no runtime holds up.
    const needsProfiles = Boolean(reviewerProfileId) && !reviewerHasAgent
        && (toReviewer || ((step === 'dispatch' || step === 'unread') && readContact && rosterRows !== null));
    // feedback-policy: query loading,error,retry,empty - until the profile kind is known a reviewer with no agent reads as unknown.
    const profiles = useQuery({ queryKey: ['teamMemberProfiles'], queryFn: teamService.getProfiles, enabled: needsProfiles });
    const reviewerKind = profiles.data?.find(profile => profile.id === reviewerProfileId)?.profile_kind;
    const held = step === 'execution' ? execution : step === 'review' ? verification : undefined;

    let contact: ContactReads = 'ready';
    if (!mayReadContact) contact = 'restricted';
    else if (teams.reading || (roster.isLoading || needsProfiles && profiles.isLoading) && !teams.paused) contact = 'reading';
    // Team statuses and the roster stand in for each other, but with neither there is nothing to show.
    else if (teams.paused || roster.fetchStatus === 'paused' || (!teams.teams.length && (teams.errors.length > 0 || roster.isError))) {
        contact = [...teams.errors, roster.error].some(refusedRead) ? 'restricted' : 'failed';
    }

    const reads: TeamRead[] = teams.teams.flatMap(team => (team.status ? [{ status: team.status, label: keys.length > 1 ? team.label : undefined }] : []));
    const runtimeRefs = new Map(topologies.flatMap(query => (query.data?.members ?? [])
        .map(member => [`${query.data!.topology_key}/${member.actor_key}`, member.runtime_ref] as const)));
    const roles = step && contact === 'ready' ? waitingRoles({
        step, execution, verification, reviewerProfileId,
        assigneeProfileId: assignee.profileId,
        reviewerIsPerson: reviewerHasAgent ? false : reviewerKind === undefined ? undefined : reviewerKind === 'human',
    }, { teams: reads, roster: rosterRows, runtimeRefs }) : [];
    // A review that a person gives is not an agent wait. Until that is known, nothing is claimed.
    const personReview = toReviewer && (contact === 'reading' || (needsProfiles && profiles.isLoading)
        || (!reviewerHasAgent && reviewerKind === 'human') || (contact === 'ready' && roles.length === 0));

    const work: WaitingWork | null = step && !personReview ? {
        step,
        assigned: held ? {
            name: held.actor?.display_name || held.actor?.name || `#${held.actor_id}`,
            role: held.purpose === 'verification' ? 'verifier' : 'worker',
        } : null,
        contact,
        roles,
        retry: () => { teams.refetch(); void roster.refetch(); },
    } : null;

    return {
        work,
        /** The assignment read did not succeed, so whether the task waits is not known. */
        unreadable: relevant && assignments.isError && !withoutAssignments
            ? (refusedRead(assignments.error) ? 'refused' as const : 'failed' as const) : null,
        retryAssignments: () => { void assignments.refetch(); },
    };
};

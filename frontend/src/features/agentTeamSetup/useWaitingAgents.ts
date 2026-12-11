import { useQuery } from '@tanstack/react-query';
import { agentService } from '../../services/agentService';
import { waitingMembers } from './connectAgent';
import { teamStartingPointsKey, teamStatusKey } from './teamQueries';

/** A read refused for its credential (401 or 403), which reading again will not change. */
export const refusedRead = (error: unknown) => {
    const status = (error as { response?: { status?: number } } | null)?.response?.status;
    return status === 401 || status === 403;
};

/**
 * The team status and topology the Connect steps read, under the same query keys, so a drawer and the
 * Connect page share one set of reads. Nothing is read without the admin key.
 */
export const useWaitingAgents = (enabled: boolean, { refetchInterval, topologyKey }: { refetchInterval?: number; topologyKey?: string } = {}) => {
    // feedback-policy: query loading,error,retry,empty - the drawer renders no steps until the status is read; Members falls back to last contact.
    const status = useQuery({
        queryKey: teamStatusKey(topologyKey),
        // A rejected admin key leaves Members on last contact and the drawer without steps; it does not end the session.
        queryFn: () => topologyKey ? agentService.getAgentTeamStatus(topologyKey) : agentService.getAgentTeamStatus(),
        enabled,
        retry: false,
        // A second observer that mounts on a failed read does not start another one: a read under way would put a
        // query without data back to pending, and every view that waits for the first read would show it again.
        // Only the interval reads the status again.
        retryOnMount: false,
        // The server judges observation age at read time, so a view that shows it reads the status again while open.
        // Only a refused key stops the reads; after any other failure the next read can recover the team state.
        refetchInterval: query => (refetchInterval && !refusedRead(query.state.error) ? refetchInterval : false),
    });
    // feedback-policy: query loading,error,retry,empty - the topology is read only when the team can be changed, as in Connect.
    const points = useQuery({
        queryKey: teamStartingPointsKey(topologyKey),
        queryFn: () => topologyKey ? agentService.getAgentTeamStartingPoints(topologyKey) : agentService.getAgentTeamStartingPoints(),
        enabled: enabled && status.data?.can_mutate === true,
        retry: false,
    });
    const manifest = points.data?.current ?? null;
    const waiting = status.data && manifest ? waitingMembers(manifest, status.data) : [];
    return { status, manifest, waiting };
};

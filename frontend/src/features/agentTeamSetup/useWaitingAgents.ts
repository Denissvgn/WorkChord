import { useQuery } from '@tanstack/react-query';
import { agentService } from '../../services/agentService';
import { waitingMembers } from './connectAgent';
import { teamStartingPointsKey, teamStatusOptions } from './teamQueries';

/** The drawer shares status with Members and fetches the manifest only for setup. */
export const useWaitingAgents = (enabled: boolean, { topologyKey }: { topologyKey?: string } = {}) => {
    // feedback-policy: query loading,error,retry,empty - no steps until status is available.
    const status = useQuery({ ...teamStatusOptions(topologyKey), enabled });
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

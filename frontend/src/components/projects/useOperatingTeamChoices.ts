import { useQuery } from '@tanstack/react-query';
import { actorDirectoryKey, operatingTeamKey, operatingTeamService } from '../../services/operatingTeamService';

export function useOperatingTeamChoices() {
    // feedback-policy: query loading,error,retry,empty
    const teams = useQuery({ queryKey: operatingTeamKey, queryFn: operatingTeamService.list });
    // feedback-policy: query loading,error,retry,empty
    const policy = useQuery({
        queryKey: [...actorDirectoryKey, 'policy'],
        queryFn: ({ signal }) => operatingTeamService.directory({ limit: 1 }, signal),
    });
    const choices = teams.data?.filter(team => !team.archived && (team.members.length > 0 || !team.roster_complete)) ?? [];
    return { teams, policy, choices, pending: teams.isPending || policy.isPending, error: teams.error || policy.error };
}

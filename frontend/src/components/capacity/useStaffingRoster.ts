import { useMemo } from 'react';
import { useQuery } from '@tanstack/react-query';
import { actorDirectoryKey, operatingTeamKey, operatingTeamService } from '../../services/operatingTeamService';
import { projectService } from '../../services/projectService';

export function useStaffingRoster(projectId?: number | null, enabled = true) {
    // feedback-policy: query loading,error,retry,empty
    const project = useQuery({ queryKey: ['project', projectId], queryFn: () => projectService.getById(projectId!), enabled: enabled && projectId != null });
    const teamId = project.data?.effective_team_id ?? undefined;
    // feedback-policy: query loading,error,retry,empty
    const directory = useQuery({
        queryKey: [...actorDirectoryKey, 'staffing', projectId ?? null, teamId ?? null, project.data?.team_revision],
        queryFn: ({ signal }) => operatingTeamService.roster(teamId, signal),
        enabled: enabled && (projectId == null || project.isSuccess),
    });
    // feedback-policy: query loading,error,retry,empty
    const teams = useQuery({ queryKey: operatingTeamKey, queryFn: operatingTeamService.list, enabled: enabled && teamId != null });
    const unresolved = projectId != null && directory.data?.required && teamId == null;
    const actors = useMemo(() => unresolved ? [] : directory.data?.items.filter(actor => actor.available && actor.profile_id != null) ?? [], [unresolved, directory.data]);
    const scope = teams.data?.find(team => team.id === teamId)?.name;
    const error = project.error || directory.error || teams.error;
    return {
        actors, project, directory, teams, unresolved, error, teamId, scope,
        pending: enabled && ((projectId != null && project.isPending) || directory.isPending),
        ready: directory.isSuccess && !error && !unresolved,
    };
}

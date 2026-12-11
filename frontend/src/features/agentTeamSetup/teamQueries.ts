import { useQuery } from '@tanstack/react-query';
import { agentService } from '../../services/agentService';
import type { AgentTeamSetupTarget } from '../../types/agent';

export const TEAM_TARGETS_KEY = ['agent-team-setup', 'setup-targets'] as const;
export const teamStatusKey = (teamKey?: string) => teamKey
    ? ['agent-team-setup', 'status', teamKey] as const
    : ['agent-team-setup', 'current'] as const;
export const teamStartingPointsKey = (teamKey?: string) => teamKey
    ? ['agent-team-setup', 'starting-points', teamKey] as const
    : ['agent-team-setup', 'starting-points'] as const;

export function useTeamTargets(enabled: boolean) {
    // feedback-policy: query loading,error,retry,empty - the wizard and directory own target selection and creation.
    return useQuery({
        queryKey: TEAM_TARGETS_KEY,
        queryFn: () => agentService.getAgentTeamSetupTargets(),
        enabled,
        retry: false,
    });
}

export function teamLabel(team: AgentTeamSetupTarget, targets: AgentTeamSetupTarget[]): string {
    const name = team.display_name ?? team.topology_key;
    return targets.some(other => other.topology_key !== team.topology_key && (other.display_name ?? other.topology_key) === name)
        ? `${name} (${team.topology_key})` : name;
}

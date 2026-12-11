import { useQuery } from '@tanstack/react-query';
import { agentService } from '../../services/agentService';
import type { ScopeIteration, ScopeProject } from '../../features/scope/workScope';
import { useAdminAccess, useKeylessReader } from '../../hooks/useAdminAccess';
import { useAgentAccess } from '../../hooks/useAgentAccess';
import { getApiErrorStatus } from '../../utils/apiError';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import { isGraphLimitError } from '../../utils/graphLimitError';

export function usePipeline(
    project: ScopeProject | undefined,
    iteration: ScopeIteration | undefined,
    reviewIterations: ScopeIteration[],
) {
    const { hasAdminAccess } = useAdminAccess();
    const { hasAgentKey } = useAgentAccess();
    const reader = useKeylessReader();
    const canRead = hasAdminAccess || hasAgentKey || reader.workViews;
    const scopes = [...new Set([iteration, ...reviewIterations])];
    // feedback-policy: query loading,error,retry,empty - Overview owns the counts, error and empty states.
    const query = useQuery({
        queryKey: ['agent-pipeline', 'counts', project, scopes],
        queryFn: ({ signal }) => Promise.all(scopes.map(async scope => {
            const { counts } = await agentService.getPipelinePage({
                project_id: typeof project === 'number' ? project : undefined,
                iteration_id: typeof scope === 'number' ? scope : undefined,
                backlog: scope === 'backlog' || undefined,
                limit: 1,
            }, signal);
            return { iteration: scope, counts };
        })),
        enabled: canRead,
        retry: (count, error) => !isGraphLimitError(error) && protectedQueryRetry(count, error),
        refetchInterval: ({ state }) => !isGraphLimitError(state.error) ? 5000 : false,
        refetchOnWindowFocus: ({ state }) => !isGraphLimitError(state.error),
        refetchOnReconnect: ({ state }) => !isGraphLimitError(state.error),
    });
    const status = getApiErrorStatus(query.error);
    const usableData = !canRead || (query.isError && (status === 401 || status === 403)) ? undefined : query.data;
    return { ...query, usableData, canRead };
}

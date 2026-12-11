import { type InfiniteData, useInfiniteQuery, useQueryClient } from '@tanstack/react-query';
import { useAdminAccess, useKeylessReader } from '../../hooks/useAdminAccess';
import { useAgentAccess } from '../../hooks/useAgentAccess';
import { agentService } from '../../services/agentService';
import { type AgentPipelineColumn, type AgentPipelinePage, PIPELINE_COLUMNS } from '../../types/agent';
import { getApiErrorStatus } from '../../utils/apiError';
import { isGraphLimitError } from '../../utils/graphLimitError';
import { protectedQueryRetry } from '../../utils/protectedQueries';
import type { ScopeIteration, ScopeProject } from '../../features/scope/workScope';
import type { TaskFilters } from './TaskFiltersBar';

type PagePosition = { stage?: AgentPipelineColumn; cursor?: string };

export function usePipelineBoard(enabled: boolean, {
    project, iteration, stage, search, agent, filters,
}: {
    project: ScopeProject | undefined;
    iteration: ScopeIteration | undefined;
    stage: string | null;
    search: string;
    agent: string;
    filters: TaskFilters;
}) {
    const { hasAdminAccess } = useAdminAccess();
    const { hasAgentKey } = useAgentAccess();
    const reader = useKeylessReader();
    const canRead = hasAdminAccess || hasAgentKey || reader.workViews;
    const requestedStage = PIPELINE_COLUMNS.find(column => column === stage);
    const params = {
        project_id: typeof project === 'number' ? project : undefined,
        iteration_id: typeof iteration === 'number' ? iteration : undefined,
        backlog: iteration === 'backlog',
        search, agent,
        filter_project_id: filters.projectId,
        assignee_id: filters.assigneeId,
        milestone_id: filters.milestoneId,
        priority: filters.priority,
        status: filters.status,
        has_dependency: filters.hasDependency,
        is_overdue: filters.isOverdue,
        is_iteration_overflow: filters.isIterationOverflow,
        is_blocked: filters.isBlocked,
        agent_ready: filters.agentReady,
        needs_attention: filters.needsAttention,
        planning_issue: filters.planningIssue,
        start_date_from: filters.startDateFrom || undefined,
        start_date_to: filters.startDateTo || undefined,
        end_date_from: filters.endDateFrom || undefined,
        end_date_to: filters.endDateTo || undefined,
        label_slugs: filters.labelSlugs,
        label_group_keys: filters.labelGroupKeys,
    };
    const queryKey = ['agent-pipeline', 'column', requestedStage, params] as const;
    const queryClient = useQueryClient();
    // feedback-policy: query loading,error,retry,empty - PipelineView handles first load, stale pages and manual recovery.
    const query = useInfiniteQuery({
        queryKey,
        queryFn: ({ pageParam, signal }) => agentService.getPipelinePage({ ...params, ...pageParam }, signal),
        enabled: enabled && canRead,
        initialPageParam: { stage: requestedStage } as PagePosition,
        getNextPageParam: page => page.next_cursor ? { stage: page.stage, cursor: page.next_cursor } : undefined,
        retry: (count, error) => !isGraphLimitError(error) && protectedQueryRetry(count, error),
        refetchInterval: ({ state }) => !isGraphLimitError(state.error) && (state.data?.pages.length ?? 0) <= 1 ? 5000 : false,
        refetchOnWindowFocus: ({ state }) => !isGraphLimitError(state.error) && (state.data?.pages.length ?? 0) <= 1,
        refetchOnReconnect: ({ state }) => !isGraphLimitError(state.error) && (state.data?.pages.length ?? 0) <= 1,
    });
    const status = getApiErrorStatus(query.error);
    const data = canRead && status !== 401 && status !== 403 ? query.data : undefined;
    const pages = data?.pages ?? [];
    const first = pages[0];
    const rows = new Map<number, AgentPipelinePage['items'][number]>();
    for (const page of pages) {
        for (const task of page.items) rows.set(task.id, task);
    }

    return {
        ...query,
        canRead,
        page: first ? { ...first, items: [...rows.values()] } : undefined,
        agents: first?.agents ?? [],
        hasLoadedAdditionalPages: pages.length > 1,
        refresh: () => {
            if (pages.length > 1) {
                queryClient.setQueryData<InfiniteData<AgentPipelinePage, PagePosition>>(queryKey, current => current && ({
                    pages: current.pages.slice(0, 1),
                    pageParams: current.pageParams.slice(0, 1),
                }));
            }
            return query.refetch();
        },
    };
}

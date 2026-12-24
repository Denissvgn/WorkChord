import { useQuery } from '@tanstack/react-query';
import type { Task, TaskDetail } from '../../types/task';
import { evidenceReviewer } from './useAgentRowFacts';
import { taskService } from '../../services/taskService';

/** The reviewer detail of a submitted task; shared by every part of the page that names who decides acceptance. */
// feedback-policy: query loading,error,retry,empty - consumers show loading, an error with retry, and fall back to the "anyone" wording only once data is known.
export const useTaskReviewer = (task: Task) => useQuery({
    queryKey: ['taskReviewer', task.id, task.version],
    queryFn: () => taskService.getDetail(task.id, { limit: 1 }),
    enabled: task.status === 'resolved',
    staleTime: 30_000,
});

/**
 * Who reviews, from the task's own read while its evidence can say, so the panel does not set an
 * older reviewer read beside a newer label. `known` says that no reviewer read is needed for it.
 */
export const reviewerOf = (task: Task, detail: TaskDetail | undefined) => {
    const own = task.delivery_evidence;
    const stale = (own ?? detail?.task.delivery_evidence)?.review.state === 'stale';
    const named = own ? evidenceReviewer(own) : undefined;
    return { stale, known: (stale && Boolean(own)) || named !== undefined, name: named === undefined ? detail?.reviewer_name : named };
};

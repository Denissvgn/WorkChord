import { useMemo } from 'react';
import { useQueries } from '@tanstack/react-query';
import { taskService } from '../../services/taskService';
import { taskAgentDispatchState } from '../../features/agentDispatch';
import type { AgentDispatchState } from '../../features/agentDispatch';
import type { DeliveryFacts } from '../../features/deliveryState';
import type { Task, TaskDeliveryEvidence, TaskStatus } from '../../types/task';
import type { TaskRowAssigneeOption } from './TaskRow';

/** How many submitted tasks one reviewer read covers; a longer list is read in several pages. */
export const REVIEWER_PAGE_SIZE = 20;

/**
 * A row the page shows. A Reviewer is read for a submitted one only when its own read says nothing
 * about the review. `evidenceOnly` rules that read out: the row's evidence alone may name a reviewer,
 * because it comes from a list that is read once for all rows, or is not there to be believed.
 */
export interface DisplayedTask { id: number; status: TaskStatus; delivery_evidence?: TaskDeliveryEvidence | null; evidenceOnly?: boolean }

/**
 * The reviewer the review evidence names: the agent of a live assignment or approval, null while
 * any authorized person may review, and undefined when no one is to be named, such as for an
 * assignment that no longer covers the task.
 */
export const evidenceReviewer = ({ review }: TaskDeliveryEvidence): string | null | undefined => {
    if (review.state === 'unassigned') return null;
    return review.state === 'assigned' || review.state === 'approved' ? review.reviewer_name ?? undefined : undefined;
};

export interface AgentRowFacts {
    /** Reviewer per submitted task that has been read: the agent holding the review, or null when any authorized person reviews. */
    reviewerById: Map<number, string | null>;
    /** True while any displayed task is submitted, so every row keeps a Reviewer cell and the columns line up. */
    reviewerColumn: boolean;
}

/**
 * What a task row needs beside the task to show the agent status line and the Reviewer.
 *
 * The Reviewer of a displayed submitted task comes from the review evidence its own list read
 * carries, so no request is made for it. Without that evidence it comes from the task detail read,
 * which names the agent holding the live review: reads go only for the tasks shown, in pages of
 * REVIEWER_PAGE_SIZE ids, so a long list is covered without one unbounded request. `known` holds
 * reviewers a page already read in its own list (My Work returns them), which are not read again.
 * Whether the agent is connected comes with the assignee options, from the team read every reader has.
 */
export const useAgentRowFacts = (tasks: DisplayedTask[], known?: ReadonlyMap<number, string | null>): AgentRowFacts => {
    const submittedKey = [...new Set(tasks.filter(task => task.status === 'resolved').map(task => task.id))].sort((a, b) => a - b).join(',');
    const submittedIds = useMemo(() => (submittedKey === '' ? [] : submittedKey.split(',').map(Number)), [submittedKey]);
    // Rows of this render that need no read: their evidence answers, or nothing else may.
    const answered = new Map<number, string | null | undefined>(tasks.flatMap(task => (task.status === 'resolved' && (task.delivery_evidence || task.evidenceOnly))
        ? [[task.id, task.delivery_evidence ? evidenceReviewer(task.delivery_evidence) : undefined] as const] : []));
    const answeredKey = JSON.stringify([...answered].map(([id, name]) => [id, name === undefined ? false : name]));
    // eslint-disable-next-line react-hooks/exhaustive-deps
    const toRead = useMemo(() => submittedIds.filter(id => !known?.has(id) && !answered.has(id)), [submittedIds, known, answeredKey]);
    const pages = useMemo(() => {
        const chunks: number[][] = [];
        for (let start = 0; start < toRead.length; start += REVIEWER_PAGE_SIZE) chunks.push(toRead.slice(start, start + REVIEWER_PAGE_SIZE));
        return chunks;
    }, [toRead]);
    // feedback-policy: query loading,error,retry,empty - optional row detail: while loading or after a failure the row keeps an empty Reviewer cell instead of guessing a name.
    const reviewerQueries = useQueries({
        queries: pages.map(ids => ({
            queryKey: ['tasks', 'reviewers', ids.join(',')],
            queryFn: async ({ signal }: { signal: AbortSignal }) => {
                // One task that cannot be read leaves only its own cell empty.
                const reads = await Promise.allSettled(ids.map(id => taskService.getDetail(id, { limit: 1 }, signal)));
                return reads.flatMap((read, index) => read.status === 'fulfilled' ? [[ids[index], read.value.reviewer_name ?? null] as const] : []);
            },
            staleTime: 30_000,
            refetchOnMount: 'always' as const,
        })),
    });
    // A review changes without a new task version, so a reviewer read counts only when it was made
    // for this view and its latest attempt succeeded.
    const counted = reviewerQueries.map(query => query.isSuccess && query.isFetchedAfterMount);

    // The query array is new on every render; the time of the last load says when its data changed.
    const reviewerStamp = reviewerQueries.map((query, index) => `${query.dataUpdatedAt}:${counted[index]}`).join(',');
    const reviewerById = useMemo(() => {
        const map = new Map<number, string | null>();
        submittedIds.forEach(id => { if (known?.has(id)) map.set(id, known.get(id) ?? null); });
        reviewerQueries.forEach((query, index) => { if (counted[index]) query.data?.forEach(([id, name]) => map.set(id, name)); });
        // The evidence of the row is newer and narrower than either: it counts no stale assignment.
        answered.forEach((name, id) => { if (name === undefined) map.delete(id); else map.set(id, name); });
        return map;
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [reviewerStamp, submittedIds, known, answeredKey]);

    return { reviewerById, reviewerColumn: submittedIds.length > 0 };
};

/**
 * The kind of a task's assignee: from the team read once it has the assignee's row, otherwise
 * from the task itself, so a task given to an agent is known as one while the team read loads
 * or after it fails.
 */
export const assigneeKind = (
    assignee: { id: number; kind?: TaskRowAssigneeOption['kind'] | null } | null | undefined,
    option: TaskRowAssigneeOption | undefined,
): TaskRowAssigneeOption['kind'] => option?.kind ?? assignee?.kind ?? undefined;

/**
 * The agent status line and the Reviewer for one row. The status line is for an agent
 * assignee only; the Reviewer is named once the task is submitted. While any displayed task is
 * submitted, other rows keep an empty reviewer cell so the columns line up; with none, the
 * cell is left out and the title keeps the room. Until the team read says whether the agent is
 * connected, an agent assignee with nothing sent shows the unknown line.
 */
export const agentRowValues = (
    task: DeliveryFacts & Pick<Task, 'id'> & { assignee?: { id: number; kind?: TaskRowAssigneeOption['kind'] | null } | null },
    options: TaskRowAssigneeOption[] | undefined,
    facts: AgentRowFacts,
): { dispatch: AgentDispatchState | null; reviewer: { name: string | null } | null | undefined } => {
    const option = task.assignee ? options?.find(candidate => candidate.id === task.assignee?.id) : undefined;
    const dispatch = assigneeKind(task.assignee, option) === 'agent' ? taskAgentDispatchState(task, option?.agentConnected) : null;
    const reviewer = !facts.reviewerColumn ? undefined
        : task.status === 'resolved' && facts.reviewerById.has(task.id) ? { name: facts.reviewerById.get(task.id) ?? null } : null;
    return { dispatch, reviewer };
};

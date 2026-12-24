import { useQueries } from '@tanstack/react-query';
import { taskService } from '../../services/taskService';
import type { Task, TaskDeliveryEvidence, TaskStatus } from '../../types/task';

/** A row of a view whose own read may carry no review evidence: a Gantt row or a pipeline card. */
export interface UnevidencedRow {
    id: number;
    status: TaskStatus;
    version?: number;
    iteration_id?: number | null;
    accepted_awaiting_merge?: boolean;
    delivery_evidence?: TaskDeliveryEvidence | null;
    children?: UnevidencedRow[];
}

/** The iteration list's row for a submitted task, and whether the list that may hold it is still on its way. */
export interface ListedDelivery { row: Task | null; pending: boolean }

const flatten = <T extends { children?: T[] }>(rows: readonly T[]): T[] => rows.flatMap(row => [row, ...flatten(row.children ?? [])]);

/**
 * What the iteration task lists say about the submitted tasks among `rows`, nested ones included.
 * The lists are the ones the Tasks page reads, so one read per iteration serves all its rows.
 *
 * A review changes without a new task version, so a list counts only when it was read for this view
 * and its latest attempt succeeded: one kept from before, or kept after a failure, proves nothing.
 * `rowsNameHeld` says the rows carry their own held flag, as Gantt rows do; a list row that
 * disagrees with it was read at another moment and is left out.
 */
export const useListedDelivery = (
    rows: readonly UnevidencedRow[],
    { iterationId = null, rowsNameHeld = false }: { iterationId?: number | null; rowsNameHeld?: boolean } = {},
) => {
    const iterationOf = (row: UnevidencedRow) => row.iteration_id ?? iterationId;
    const needs = (row: UnevidencedRow) => row.status === 'resolved' && !row.delivery_evidence && iterationOf(row) !== null;
    const ids = [...new Set(flatten(rows).filter(needs).map(row => iterationOf(row)!))].sort((a, b) => a - b);
    // feedback-policy: query loading,error,retry,empty - without the list a row keeps what its own read proves and reads as Implemented.
    const lists = useQueries({
        queries: ids.map(id => ({ queryKey: ['tasks', id], queryFn: () => taskService.getByIteration(id), refetchOnMount: 'always' as const })),
    });
    const listed = new Map(lists.flatMap(list => (list.isSuccess && list.isFetchedAfterMount ? flatten(list.data) : [])).map(task => [task.id, task]));
    return (task: UnevidencedRow): ListedDelivery => {
        if (!needs(task)) return { row: null, pending: false };
        const list = lists[ids.indexOf(iterationOf(task)!)];
        const row = listed.get(task.id);
        const same = row && row.status === 'resolved' && row.version === task.version
            && (!rowsNameHeld || Boolean(row.accepted_awaiting_merge) === Boolean(task.accepted_awaiting_merge));
        return { row: same ? row : null, pending: Boolean(list && !list.isFetchedAfterMount && list.isFetching) };
    };
};

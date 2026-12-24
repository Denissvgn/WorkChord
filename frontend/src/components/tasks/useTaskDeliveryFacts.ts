import { useQuery } from '@tanstack/react-query';
import { taskService } from '../../services/taskService';
import { deliveryStateOf } from '../../features/deliveryState';
import type { Task } from '../../types/task';
import type { GanttTask } from '../../types/gantt';

const findTask = (tasks: Task[], id: number): Task | undefined => {
    for (const task of tasks) {
        const found = task.id === id ? task : findTask(task.children ?? [], id);
        if (found) return found;
    }
    return undefined;
};

/**
 * The row of the iteration's task list for a submitted task whose own read carries no review
 * evidence, such as a Gantt row. It is the list the Tasks page reads, so one read serves every
 * such row, and the row counts only while it describes the same version of the task.
 */
export const useTaskDeliveryFacts = (task: Task | GanttTask, iterationId: number | null) => {
    const version = (task as Partial<Task>).version;
    const needed = task.status === 'resolved' && !(task as Partial<Task>).delivery_evidence && iterationId !== null;
    // feedback-policy: query loading,error,retry,empty - without the list the row keeps what its own read proves and reads as Implemented.
    const list = useQuery({
        queryKey: ['tasks', iterationId],
        queryFn: () => taskService.getByIteration(iterationId!),
        enabled: needed,
        select: tasks => findTask(tasks, task.id) ?? null,
    });
    const row = needed && list.data && list.data.status === 'resolved' && list.data.version === version ? list.data : null;
    return { row, pending: needed && list.isLoading };
};

/**
 * Rows held as accepted whose pass the same list's evidence says no longer stands: its review was
 * canceled or went stale, or the pull request moved past the submitted commit.
 */
export const useLapsedAcceptances = (tasks: GanttTask[], iterationId: number): ReadonlySet<number> => {
    const held = tasks.filter(task => task.accepted_awaiting_merge);
    // feedback-policy: query loading,error,retry,empty - without the list the row's own current-pass flag stands.
    const list = useQuery({
        queryKey: ['tasks', iterationId],
        queryFn: () => taskService.getByIteration(iterationId),
        enabled: held.length > 0,
    });
    return new Set(held.filter(task => {
        const row = findTask(list.data ?? [], task.id);
        return row !== undefined && row.version === task.version && deliveryStateOf(row) !== 'acceptedAwaitingMerge';
    }).map(task => task.id));
};

import type { TaskStatus } from '../types/task';

/**
 * The direct status moves the server allows without review evidence (TaskStatusService.VALID_TRANSITIONS).
 * Closing records acceptance, so it is done with Accept in the work panel, never as a plain status move.
 */
export const TASK_TRANSITIONS: Record<TaskStatus, TaskStatus[]> = {
    planned: ['active'],
    active: ['resolved'],
    resolved: ['active'],
    postponed: [],
    closed: [],
};

export const canTransition = (from: TaskStatus, to: TaskStatus) => TASK_TRANSITIONS[from]?.includes(to) ?? false;

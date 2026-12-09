import type { BriefCriterion, Task } from '../../types/task';

/**
 * Whether a task is closed as accepted. Its criteria are final: an accepted review records no result per criterion,
 * and progress can no longer be written, so a criterion without completed progress is not pending but accepted
 * without per-criterion evidence.
 */
export const isClosedAccepted = (task: Pick<Task, 'status' | 'accepted_at'>) => task.status === 'closed' && Boolean(task.accepted_at);

/** The completed progress recorded for the criterion's current revision, if any. */
export const completedProgress = (task: Pick<Task, 'progress'>, criterion: Pick<BriefCriterion, 'id' | 'revision'>) =>
    task.progress?.criteria.find(item => item.criterion_id === criterion.id && item.criterion_revision === criterion.revision && item.state === 'completed');

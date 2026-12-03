import type { Task } from '../../types/task';
import {
    withPlanReturn,
} from './planningReturn';
import type { PlanningStepId } from './planningReturn';

export const PLANNING_TASK_ISSUE_PARAM = 'planningIssue';
export const PLANNING_ITERATION_PARAM = 'iterationId';

const PLANNING_TASK_ISSUES = [
    'unassigned',
    'missing-effort',
    'any',
    'unscheduled',
    'at-risk',
    'agent-definition',
] as const;

export type PlanningTaskIssue = typeof PLANNING_TASK_ISSUES[number];

export const parsePlanningTaskIssue = (
    value: unknown,
): PlanningTaskIssue | null => (
    typeof value === 'string'
    && PLANNING_TASK_ISSUES.includes(value as PlanningTaskIssue)
        ? value as PlanningTaskIssue
        : null
);

export const parsePlanningIterationId = (value: unknown): number | null => {
    if (typeof value !== 'string' || !/^[1-9]\d*$/.test(value)) return null;
    const parsed = Number(value);
    return Number.isSafeInteger(parsed) ? parsed : null;
};

export const isPlanningLeafTask = (task: Task) => (
    !(task.effective_is_deferred ?? task.is_deferred)
    && !task.canceled_at
    && !task.is_composite
    && !task.children?.length
);

/** The server's rule (app/services/planning_issues.py): only planned leaves are scheduling gaps. */
const isPlanningGapCandidate = (task: Task) => task.status === 'planned' && isPlanningLeafTask(task);

/** An agent is working on it, so it is not unassigned, but it still has no capacity row. */
export const isAgentWorkingWithoutCapacity = (task: Task) => (
    isPlanningGapCandidate(task) && !task.assignee && Boolean(task.agent_working)
);

export const hasPositivePlanningEffort = (value: number | null): value is number => (
    Number.isFinite(value) && value !== null && value > 0
);

/** Resolved and closed work is finished, so it is never at risk. */
export const isFinished = (task: Pick<Task, 'status'>) => task.status === 'resolved' || task.status === 'closed';

type DeliveryFields = Pick<Task, 'is_overdue' | 'is_delayed' | 'is_outside_constraints'>
    & Partial<Pick<Task, 'start_date' | 'end_date' | 'min_start_date' | 'max_end_date'>>;

/** The flag the schedule view sends, or the same rule from the dates the Tasks list receives. */
export const isOutsideDateLimits = (task: DeliveryFields) => Boolean(
    task.is_outside_constraints
    || (task.start_date && task.min_start_date && task.start_date < task.min_start_date)
    || (task.end_date && task.max_end_date && task.end_date > task.max_end_date),
);

/** A late, unstarted or out-of-limits schedule signal. */
export const hasDeliverySignal = (task: DeliveryFields) => (
    Boolean(task.is_overdue || task.is_delayed || isOutsideDateLimits(task))
);

/** A planned agent task whose own readiness says its definition is incomplete (the server's rule, one result). */
export const hasAgentDefinitionGap = (task: Task) => (
    isPlanningGapCandidate(task)
    && task.assignee?.kind === 'agent'
    && !task.blocked_reason
    && task.agent_readiness?.definition_ready === false
);

export const taskMatchesPlanningIssue = (
    task: Task,
    issue: PlanningTaskIssue,
) => {
    if (issue === 'agent-definition') return hasAgentDefinitionGap(task);
    if (issue === 'at-risk') return isPlanningLeafTask(task) && !isFinished(task) && hasDeliverySignal(task);
    if (!isPlanningGapCandidate(task)) return false;
    if (issue === 'unscheduled') return !task.start_date || !task.end_date;
    const isUnassigned = !task.assignee && !task.agent_working;
    const isMissingEffort = !hasPositivePlanningEffort(task.effort_days);

    if (issue === 'unassigned') return isUnassigned;
    if (issue === 'missing-effort') return isMissingEffort;
    return isUnassigned || isMissingEffort;
};

export const planningIssueTasksHref = ({
    issue,
    iterationId,
    returnStepId,
}: {
    issue: PlanningTaskIssue;
    iterationId: number;
    returnStepId: PlanningStepId;
}) => withPlanReturn('/tasks', returnStepId, {
    // Both planning gaps open the matching work in selection mode.
    ...(issue === 'unassigned' || issue === 'missing-effort' ? { mode: 'bulk' } : {}),
    [PLANNING_TASK_ISSUE_PARAM]: issue,
    ...(iterationId > 0
        ? { [PLANNING_ITERATION_PARAM]: String(iterationId) }
        : {}),
});

import { TeamRecordLink } from '../team/TeamRecordLink';
import { Bot, User } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import type { Task } from '../../types/task';
import type { GanttTask } from '../../types/gantt';
import { AGENT_DISPATCH_LABEL_KEY } from '../../features/agentDispatch';
import { useTaskAssigneeDisplay } from './useTaskAssigneeDisplay';
import type { ListedDelivery } from './useTaskDeliveryFacts';
import { formatEffortDays } from '../../utils/workNumbers';

/** The same capacity identity and dispatch line used by the task row, with its Reviewer beside it. */
export const TaskAssigneeDisplay = ({ task, iterationId, bar = false, durationDays, linkProfile = false, listed }: { task: Task | GanttTask; iterationId: number | null; bar?: boolean; linkProfile?: boolean; durationDays?: number; listed?: ListedDelivery }) => {
    const { t, i18n } = useTranslation();
    const { dispatch, reviewer, kind, profileId } = useTaskAssigneeDisplay(task, iterationId, linkProfile, listed);
    const Icon = kind === 'agent' ? Bot : User;
    return <span data-task-people={task.id} className={`inline-flex min-w-0 items-start gap-3 text-xs ${bar ? 'max-w-full rounded bg-surface-card px-1 text-content-primary' : 'text-content-secondary'}`}>
        <span data-assignee-cell="" className="flex min-w-0 flex-col">
            <span className="flex min-w-0 items-center gap-1">
                <Icon aria-hidden="true" className="h-3.5 w-3.5 shrink-0" />
                <span className="truncate" title={task.assignee?.name ?? t('common.unassigned')}><span className="sr-only">{t('taskList.assignee')}: </span>{linkProfile && profileId && task.assignee ? <TeamRecordLink taskId={task.id} target={{ tab: 'members', profileId }}>{task.assignee.name}</TeamRecordLink> : task.assignee?.name ?? t('common.unassigned')}</span>
                {durationDays !== undefined && <span className="shrink-0">· {formatEffortDays(durationDays, i18n.language)}</span>}
            </span>
            {dispatch && <span data-agent-dispatch={dispatch} className="truncate pl-4.5 text-wc-micro" title={t(AGENT_DISPATCH_LABEL_KEY[dispatch])}>{t(AGENT_DISPATCH_LABEL_KEY[dispatch])}</span>}
        </span>
        {reviewer && <span data-reviewer-cell="" className="min-w-0 truncate" title={reviewer.name ? t('taskList.reviewerName', { name: reviewer.name }) : t('taskList.reviewerAnyoneTitle')}>
            {reviewer.name ? t('taskList.reviewerName', { name: reviewer.name }) : t('taskList.reviewerAnyone')}
        </span>}
    </span>;
};

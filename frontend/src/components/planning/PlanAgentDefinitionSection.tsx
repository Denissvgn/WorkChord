import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { planningIssueTasksHref } from '../../features/planningMasters/planningTaskIssues';
import { useScopeLink } from '../../features/scope/useScopeLink';
import { OVERVIEW_TASK_PARAM } from '../../features/overview/overviewTaskThread';
import { TASK_FIELD_PARAM } from '../tasks/taskStateChip';
import type { DefinitionField } from '../tasks/taskStateChip';
import type { AgentDefinitionBlocker } from '../../types/iteration';

const FIELD_BY_KEY: Readonly<Record<string, DefinitionField>> = { labels: 'labels', description: 'brief', effort_priority: 'effort' };
const FIELD_LABEL_KEY: Record<DefinitionField, string> = {
    labels: 'taskList.definitionFix.labels',
    brief: 'taskList.definitionFix.brief',
    effort: 'taskList.definitionFix.effort',
};

/**
 * Planned agent tasks that fail the agent definition check, as the server's planning readiness lists them:
 * the same tasks and reasons the Tasks list shows. The list is bounded; the count is complete.
 */
export const PlanAgentDefinitionSection = ({ iterationId, count, blockers }: {
    iterationId: number;
    count: number;
    blockers: AgentDefinitionBlocker[];
}) => {
    const { t } = useTranslation();
    const scopeLink = useScopeLink();
    if (count <= 0) return null;
    const href = (id: number, field?: DefinitionField) => scopeLink(
        `/tasks?${OVERVIEW_TASK_PARAM}=${id}${field ? `&${TASK_FIELD_PARAM}=${field}` : ''}`,
    );
    return (
        <section aria-labelledby="plan-agent-definition" className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
                <h3 id="plan-agent-definition" className="font-semibold">{t('plan.master.agentDefinition')} · {count}</h3>
                <Link className="text-action underline" to={scopeLink(planningIssueTasksHref({ issue: 'agent-definition', iterationId, returnStepId: 'blockers' }))}>
                    {t('plan.master.openAgentDefinitionTasks', { count })}
                </Link>
            </div>
            <ul className="divide-y divide-border">
                {blockers.map(blocker => (
                    <li key={blocker.task_id} className="space-y-1 py-2">
                        <Link className="font-medium underline" to={href(blocker.task_id)}>{blocker.task_title}</Link>
                        <ul className="space-y-0.5 text-sm text-content-secondary">
                            {blocker.criteria.map(item => {
                                const field = FIELD_BY_KEY[item.key];
                                return (
                                    <li key={item.key}>
                                        {item.reason}
                                        {field && (
                                            <>
                                                {' '}
                                                <Link className="text-action underline" to={href(blocker.task_id, field)}
                                                    aria-label={t('plan.master.agentDefinitionEdit', { field: t(FIELD_LABEL_KEY[field]), task: blocker.task_title })}>
                                                    {t(FIELD_LABEL_KEY[field])}
                                                </Link>
                                            </>
                                        )}
                                    </li>
                                );
                            })}
                        </ul>
                    </li>
                ))}
            </ul>
            {count > blockers.length && <p className="text-sm text-content-secondary">{t('plan.master.agentDefinitionMore', { count: count - blockers.length })}</p>}
        </section>
    );
};

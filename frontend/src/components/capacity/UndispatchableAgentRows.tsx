import { useTranslation } from 'react-i18next';
import { ArrowRight } from 'lucide-react';
import { ButtonLink } from '../common/ButtonLink';
import { useScopeLink } from '../../features/scope/useScopeLink';
import type { UndispatchableAgentRow } from '../../types/iteration';

/**
 * Agent rows that carry open work but have no agent a PM can dispatch, as planning readiness reports them.
 * Reported, not enforced: the schedule can still be saved. The next action is connecting an agent in Team.
 */
export const UndispatchableAgentRows = ({ rows }: { rows: UndispatchableAgentRow[] }) => {
    const { t } = useTranslation();
    const scopeLink = useScopeLink();
    if (rows.length === 0) return null;
    return (
        <section aria-labelledby="capacity-undispatchable" role="status"
            className="space-y-3 rounded-md border border-feedback-warning-border bg-feedback-warning-muted p-4">
            <div className="space-y-1">
                <h3 id="capacity-undispatchable" className="font-semibold text-feedback-warning-foreground">
                    {t('capacity.undispatchable.title')} · {rows.length}
                </h3>
                <p className="text-sm text-content-secondary">{t('capacity.undispatchable.body')}</p>
            </div>
            <ul className="divide-y divide-border">
                {rows.map(row => (
                    <li key={row.team_member_id} className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 py-2">
                        <span className="font-medium">
                            {row.profile_name && row.profile_name !== row.row_name
                                ? t('capacity.undispatchable.rowWithProfile', { row: row.row_name, profile: row.profile_name })
                                : row.row_name}
                        </span>
                        <span className="text-sm text-content-secondary">
                            {t(`capacity.undispatchable.reason.${row.reason}`)}
                            {' · '}
                            {t('capacity.undispatchable.openTasks', { count: row.open_task_count })}
                        </span>
                    </li>
                ))}
            </ul>
            <ButtonLink to={scopeLink('/team?tab=connect')} variant="secondary">
                {t('capacity.undispatchable.connect')}
                <ArrowRight aria-hidden="true" size={14} />
            </ButtonLink>
        </section>
    );
};

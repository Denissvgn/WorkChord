import { useTranslation } from 'react-i18next';
import type { CapacityIssue } from '../../types/gantt';
import { formatDate } from '../../utils/formatDate';

/**
 * Lists what blocks a schedule: for a shared-capacity conflict the person, the days in conflict and the iterations
 * that share them; any other issue shows the server's sentence.
 */
export const CapacityIssueList = ({ issues }: { issues: CapacityIssue[] }) => {
    const { t, i18n } = useTranslation();
    if (issues.length === 0) return null;
    const day = (value: string) => formatDate(value, i18n.language);
    return <section aria-label={t('planSchedule.capacityIssues')} className="space-y-2">
        <h3 className="text-sm font-semibold">{t('planSchedule.capacityIssues')}</h3>
        <ul className="plan-schedule-reasons">{issues.map((issue, index) => {
            const ranges = (issue.date_ranges ?? []).map(row => row.start_date === row.end_date ? day(row.start_date) : `${day(row.start_date)} – ${day(row.end_date)}`);
            if (issue.code !== 'shared_capacity_overallocated' || ranges.length === 0) return <li key={index}>{issue.message}</li>;
            const sharing = (issue.iterations ?? []).map(row => row.name).join(', ');
            return <li key={index}>
                <p>{t('planSchedule.capacityConflict', { profile: issue.profile_name ?? t('planSchedule.capacityConflictProfile', { id: issue.profile_id }), ranges: ranges.join(', ') })}</p>
                {sharing && <p>{t('planSchedule.capacitySharedBy', { iterations: sharing })}</p>}
                {Boolean(issue.hidden_iteration_count) && <p>{t('planSchedule.capacityHidden', { count: issue.hidden_iteration_count })}</p>}
                <p>{issue.message}</p>
            </li>;
        })}</ul>
    </section>;
};

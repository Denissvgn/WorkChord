import type { ReactNode } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { iterationService } from '../../services/iterationService';
import type { CapacityIssue, CapacityIssueIteration } from '../../types/gantt';
import { getApiErrorMessage, getApiErrorStatus } from '../../utils/apiError';
import { formatDate } from '../../utils/formatDate';

/**
 * Lists what blocks a schedule: for a shared-capacity conflict the person, the days in conflict and the iterations
 * that share them; a calendar, profile or allocation issue is worded from its fields, and an issue this list does not know shows the server's sentence. A sharing iteration whose work is all finished is
 * named as closable, with a close action for a reader who may close it. A calendar year the forecast reaches is
 * named as the forecast's, with its last forecast date. Saved commitments over a person's productive capacity name
 * the person, the days and the tasks committed on them: a refusal when the schedule adds to them, with what would
 * resolve it, and a note when they predate the schedule and it adds nothing there. The rebaseline reason field that
 * remedy names is drawn under the first such refusal.
 */
export const CapacityIssueList = ({ issues, onIterationClosed, readOnlyReason, rebaselineField, title }: {
    issues: CapacityIssue[];
    /** Heading and accessible name of the list; without one, that capacity needs attention. */
    title?: string;
    /** The rebaseline reason field, drawn once, under the first saved-commitment refusal. */
    rebaselineField?: ReactNode;
    /** Why this session may close nothing (a read-only session); each close action says it. */
    readOnlyReason?: string | null;
    /** Called after a finished iteration named here is closed; the shown schedule is then out of date. */
    onIterationClosed?: (name: string) => void;
}) => {
    const { t, i18n } = useTranslation();
    const client = useQueryClient();
    // feedback-policy: mutation pending,inline - disable a repeat close and show the refusal beside the conflict.
    const close = useMutation({
        mutationFn: (row: CapacityIssueIteration) => iterationService.close(row.iteration_id, row.revision ?? 0),
        onSuccess: (_result, row) => onIterationClosed?.(row.name),
        onSettled: () => Promise.all(['iterations', 'planning-navigation-summary', 'profile-capacity',
            'workload', 'capacity', 'plan-schedule-workloads', 'gantt', 'iterationSummary', 'projectSummary'].map(key =>
            client.invalidateQueries({ queryKey: [key] }))),
    });
    if (issues.length === 0) return null;
    const day = (value: string) => formatDate(value, i18n.language);
    const firstOverflow = issues.findIndex(issue => issue.code === 'committed_capacity_exceeded' && (issue.date_ranges ?? []).length > 0);
    const heading = title ?? t('planSchedule.capacityIssues');
    return <section aria-label={heading} className="space-y-2">
        <h3 className="text-sm font-semibold">{heading}</h3>
        <ul className="plan-schedule-reasons">{issues.map((issue, index) => {
            if (issue.code === 'calendar_outside_year' && issue.scope === 'forecast' && issue.forecast_date && issue.missing_calendar_years?.length) {
                return <li key={index}>{t('planSchedule.forecastOutsideYear', { year: issue.missing_calendar_years[0], date: day(issue.forecast_date) })}</li>;
            }
            const ranges = (issue.date_ranges ?? []).map(row => row.start_date === row.end_date ? day(row.start_date) : `${day(row.start_date)} – ${day(row.end_date)}`);
            const profile = issue.profile_name ?? t('planSchedule.capacityConflictProfile', { id: issue.profile_id });
            const years = issue.missing_calendar_years?.length ? issue.missing_calendar_years.join(', ') : null;
            if (issue.code === 'calendar_outside_year') {
                return <li key={index}>
                    <p>{t('planSchedule.calendarOutsideYear')}</p>
                    {years && <p>{t('planSchedule.calendarMissingYears', { years })}</p>}
                </li>;
            }
            if (issue.code === 'capacity_profile_required') return <li key={index}>{t('planSchedule.profileRequired')}</li>;
            if (issue.code === 'calendar_reconciliation_required') {
                return <li key={index}>
                    <p>{t('planSchedule.calendarReconciliation', { profile })}</p>
                    {years && <p>{t('planSchedule.calendarMissingYears', { years })}</p>}
                </li>;
            }
            if (issue.code === 'commitment_calendar_coverage_missing') return <li key={index}>{t('planSchedule.commitmentCoverageMissing', { profile })}</li>;
            if (issue.code === 'schedule_outside_allocation') {
                const tasks = (issue.task_ids ?? []).map(id => `#${id}`).join(', ');
                return <li key={index}>
                    <p>{t('planSchedule.scheduleOutsideAllocation')}</p>
                    {tasks && <p>{t('planSchedule.scheduleOutsideTasks', { tasks })}</p>}
                </li>;
            }
            if (issue.code === 'committed_capacity_preexisting' && ranges.length > 0) {
                return <li key={index}>{t('planSchedule.commitmentPreexisting', { profile, ranges: ranges.join(', ') })}</li>;
            }
            if (issue.code === 'committed_capacity_exceeded' && ranges.length > 0) {
                const held = (issue.tasks ?? []).map(task => `${task.title} (${task.iteration_name})`).join('; ');
                return <li key={index}>
                    <p>{t('planSchedule.commitmentConflict', { profile, ranges: ranges.join(', ') })}</p>
                    {held && <p>{t('planSchedule.commitmentHeldBy', { tasks: held })}</p>}
                    {Boolean(issue.hidden_task_count) && <p>{t('planSchedule.capacityHidden', { count: issue.hidden_task_count })}</p>}
                    <p>{t(!rebaselineField ? 'planSchedule.commitmentRemedyWithoutReason'
                        : index === firstOverflow ? 'planSchedule.commitmentRemedy' : 'planSchedule.commitmentRemedyFieldAbove')}</p>
                    {index === firstOverflow && rebaselineField && <div className="pt-2">{rebaselineField}</div>}
                </li>;
            }
            if (issue.code !== 'shared_capacity_overallocated' || ranges.length === 0) return <li key={index}>{issue.message}</li>;
            const sharing = (issue.iterations ?? []).map(row => row.name).join(', ');
            const finished = (issue.iterations ?? []).filter(row => row.closable && !row.is_current);
            const closable = finished.filter(row => row.can_close && row.revision !== undefined);
            return <li key={index}>
                <p>{t('planSchedule.capacityConflict', { profile, ranges: ranges.join(', ') })}</p>
                {sharing && <p>{t('planSchedule.capacitySharedBy', { iterations: sharing })}</p>}
                {Boolean(issue.hidden_iteration_count) && <p>{t('planSchedule.capacityHidden', { count: issue.hidden_iteration_count })}</p>}
                {finished.length > 0 && <p>{t('planSchedule.capacityFinished', { iterations: finished.map(row => row.name).join(', ') })}</p>}
                {closable.length > 0 && <div className="flex flex-wrap items-center gap-2">{closable.map(row =>
                    <DisabledControl key={row.iteration_id} reason={readOnlyReason} disabled={close.isPending}>
                        {props => <Button {...props} variant="secondary" size="sm"
                            isLoading={close.isPending && close.variables?.iteration_id === row.iteration_id}
                            onClick={() => close.mutate(row)}>
                            {t('planSchedule.closeFinished', { name: row.name })}
                        </Button>}
                    </DisabledControl>)}</div>}
                {close.isError && close.variables && finished.some(row => row.iteration_id === close.variables?.iteration_id) &&
                    <p role="alert">{getApiErrorStatus(close.error) === 409
                        // The iteration changed after this schedule was calculated: resending the same revision cannot succeed.
                        ? t('planSchedule.closeFinishedStale', { name: close.variables.name })
                        : getApiErrorMessage(close.error, t('planSchedule.closeFinishedFailed', { name: close.variables.name }))}</p>}
                {finished.length === 0 && <p>{issue.message}</p>}
            </li>;
        })}</ul>
    </section>;
};

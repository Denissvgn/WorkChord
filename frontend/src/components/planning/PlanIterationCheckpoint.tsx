import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { planningNavigationSummaryKey } from '../../features/planningMasters/usePlanningNavigationSummary';
import { useIterationPanels } from '../../features/planningMasters/useIterationPanels';
import { calendarService } from '../../services/calendarService';
import { iterationService } from '../../services/iterationService';
import { getApiErrorMessage } from '../../utils/apiError';
import type { Iteration, IterationClosure, IterationPlanningReadinessSummary } from '../../types/iteration';
import { formatDate } from '../../utils/formatDate';
import { formatDecimal } from '../../utils/workNumbers';

/**
 * The body of the Iteration checkpoint: what the iteration in scope is, and the actions that manage
 * iterations without leaving Plan. The checkpoint's state comes from the server; this only shows facts.
 */
export const PlanIterationCheckpoint = ({ iteration, closure, done, calendarOutsideYear = false, readinessCalendarName }: { iteration: Iteration | null; closure?: IterationClosure; done: boolean; calendarOutsideYear?: boolean; readinessCalendarName?: string | null }) => {
    const { t, i18n } = useTranslation();
    const panels = useIterationPanels();
    const client = useQueryClient();
    const readOnly = useReadOnly();
    // feedback-policy: mutation pending,inline - disable a repeat close and show the refusal beside the action.
    const close = useMutation({
        mutationFn: ({ id, revision }: { id: number; revision: number }) => iterationService.close(id, revision),
        onSuccess: (result, { id }) => {
            const key = planningNavigationSummaryKey(id);
            // Keeps the time of the server's answer: only the closure is new here.
            client.setQueryData<IterationPlanningReadinessSummary>(key, summary =>
                summary && { ...summary, closure: result }, { updatedAt: client.getQueryState(key)?.dataUpdatedAt });
        },
        onSettled: () => Promise.all(['iterations', 'planning-navigation-summary', 'profile-capacity',
            'workload', 'capacity', 'plan-schedule-workloads', 'gantt', 'iterationSummary', 'projectSummary'].map(key =>
            client.invalidateQueries({ queryKey: [key] }))),
    });
    const releasedRows = closure?.released_hours_by_row ?? [];
    // The rows are computed on read; once a row changes after the close they no longer add up to the recorded total.
    const releasedSum = releasedRows.some(row => row.hours === null) ? null
        : releasedRows.reduce((sum, row) => sum + (row.hours ?? 0), 0);
    const recorded = closure?.released_hours ?? null;
    const rowsChanged = releasedRows.length > 0 && (recorded === null || releasedSum === null
        ? recorded !== releasedSum : Math.abs(releasedSum - recorded) > 0.005);
    const blockers = Object.entries(closure?.blocking_tasks ?? {}).map(([status, count]) =>
        `${count} ${status === 'resolved' ? t('plan.page.awaitingReview') : t(`statuses.${status}`)}`);

    // feedback-policy: query loading,error,retry,empty - the calendar row shows its id until the name is known.
    const calendars = useQuery({ queryKey: ['calendars'], queryFn: calendarService.getAll, staleTime: 60_000, enabled: iteration !== null });
    // feedback-policy: query loading,error,retry,empty - All iterations stays until the list is known to be empty.
    const iterations = useQuery({ queryKey: ['iterations'], queryFn: iterationService.getAll, staleTime: 60_000 });
    // With no iteration at all, All iterations has nothing to list: New iteration is the one action.
    const hasIterations = iterations.data === undefined || iterations.data.length > 0;
    const calendarName = iteration
        ? calendars.data?.find(calendar => calendar.id === iteration.calendar_id)?.name
            ?? t('plan.page.calendarFallback', { id: iteration.calendar_id })
        : '';
    const calendarYear = calendars.data?.find(calendar => calendar.id === iteration?.calendar_id)?.year;
    const startYear = iteration?.start_date.slice(0, 4);
    const endYear = iteration?.end_date.slice(0, 4);
    const missingYear = iteration?.missing_calendar_years?.[0]
        ?? (calendarYear && String(calendarYear) === startYear ? endYear : startYear);
    const selectedZone = calendars.data?.find(calendar => calendar.id === iteration?.calendar_id)?.timezone;
    const canSelectYear = calendars.data?.some(calendar => calendar.year === Number(missingYear) && calendar.timezone === selectedZone);
    // One primary action per page: the open, incomplete checkpoint's own.
    const primary = !done;

    return (
        <>
            {iteration ? (
                <section className="plan-checkpoint-evidence" aria-labelledby="plan-section-iteration-evidence">
                    <h3 id="plan-section-iteration-evidence">{t('plan.page.evidence')}</h3>
                    <dl>
                        <div><dt>{t('plan.page.iteration')}</dt><dd>{iteration.name}</dd></div>
                        <div>
                            <dt>{t('plan.page.dates')}</dt>
                            <dd>{formatDate(iteration.start_date, i18n.language)} – {formatDate(iteration.end_date, i18n.language)}</dd>
                        </div>
                        <div><dt>{t('plan.master.workingDays')}</dt><dd>{t('plan.master.daysCount', { count: iteration.working_days })}</dd></div>
                        <div><dt>{t('iterations.calendar')}</dt><dd>{calendarName}</dd></div>
                        <div>
                            <dt>{t('plan.page.project')}</dt>
                            <dd>
                                {iteration.project
                                    ? <Link className="plan-evidence-link" to={`/projects/${iteration.project.id}`}>{iteration.project.name}</Link>
                                    : t('iterations.unscopedShort')}
                            </dd>
                        </div>
                    </dl>
                </section>
            ) : (
                <p className="plan-section-waiting">{t('plan.page.noIterationBody')}</p>
            )}
            {closure?.closed_on && <p role="status">{t(closure.released_hours === null
                ? 'plan.page.closedUnknownHours' : 'plan.page.closedReleasedHours', {
                date: formatDate(closure.closed_on, i18n.language), hours: formatDecimal(closure.released_hours, i18n.language, 2),
            })}</p>}
            {closure?.closed_on && Boolean(releasedRows.length) && <>
                <ul aria-label={t('plan.page.releasedByRow')} className="text-sm">
                    {releasedRows.map(row => <li key={row.team_member_id}>{row.hours === null
                        ? t('plan.page.releasedRowUnknown', { row: row.row_name })
                        : t('plan.page.releasedRow', { row: row.row_name, hours: formatDecimal(row.hours, i18n.language, 2) })}</li>)}
                </ul>
                {rowsChanged && <p className="text-sm text-content-secondary">{t('plan.page.releasedRowsChanged')}</p>}
            </>}
            {closure?.can_manage && !closure.closed_on && blockers.length > 0 &&
                <p>{t('plan.page.closureBlocked', { states: blockers.join(', ') })}</p>}
            {close.isError && <p role="alert">{getApiErrorMessage(close.error, t('plan.page.closeFailed'))}</p>}
            {calendarOutsideYear && <p>{t('plan.page.calendarOutsideYear', { calendar: readinessCalendarName ?? calendarName })} {canSelectYear
                ? t('plan.page.selectCoveringCalendar', { year: missingYear })
                : <Link className="plan-evidence-link" to={`/settings?tab=work_calendar&create=1${missingYear ? `&year=${missingYear}` : ''}`}>{t('plan.page.createCoveringCalendar')}</Link>}</p>}
            <div className="plan-section-owner flex flex-wrap items-center gap-2">
                {iteration && closure?.can_manage && !closure.closed_on &&
                    <DisabledControl reason={readOnly.reason} disabled={blockers.length > 0 || close.isPending}>
                        {props => (
                            <Button {...props} variant="secondary"
                                onClick={() => close.mutate({ id: iteration.id, revision: closure.revision })}>
                                {t('plan.page.closeIteration')}
                            </Button>
                        )}
                    </DisabledControl>}
                {iteration ? (
                    <DisabledControl reason={readOnly.reason}>
                        {props => <Button {...props} variant="secondary" onClick={() => panels.openEdit(iteration.id)}>{t('iterations.editIteration')}</Button>}
                    </DisabledControl>
                ) : null}
                <DisabledControl reason={readOnly.reason}>
                    {props => <Button {...props} variant={primary ? 'primary' : 'secondary'} onClick={panels.openCreate}>{t('iterations.newIteration')}</Button>}
                </DisabledControl>
                {hasIterations && <Button variant="secondary" onClick={panels.openList}>{t('iterations.allIterations')}</Button>}
            </div>
        </>
    );
};

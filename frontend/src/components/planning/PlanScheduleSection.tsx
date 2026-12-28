import { ButtonLink } from '../common/ButtonLink';
import { Fragment, useId, useState, useSyncExternalStore } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { Link } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { Button } from '../common/Button';
import { Textarea } from '../common/Textarea';
import { DisabledControl } from '../common/DisabledControl';
import { DisabledReason } from '../common/DisabledReason';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import { ganttService } from '../../services/ganttService';
import { usePlanScheduleWorkloads } from '../../features/planningMasters/usePlanScheduleWorkloads';
import { withPlanReturn } from '../../features/planningMasters/planningReturn';
import { useScopeLink } from '../../features/scope/useScopeLink';
import type { GanttResponse, GanttTask, IdleGap, RowDays } from '../../types/gantt';
import { unscheduledReasonText } from '../gantt/unscheduledReason';
import { scheduleLeaves } from '../../features/planningMasters/scheduleEvidence';
import { ADVISORY_CAPACITY_ISSUE_CODES, blockingCapacityIssues } from '../../features/planningMasters/scheduleCapacityIssues';
import { listsOverflow, reasonToSend, scheduleApplyState, type ScheduleApplyState, type ScheduleCalculation } from '../../features/planningMasters/scheduleApply';
import type { Iteration } from '../../types/iteration';
import type { Task } from '../../types/task';
import type { TeamMember } from '../../types/team';
import { formatDate } from '../../utils/formatDate';
import { formatDecimal } from '../../utils/workNumbers';
import { getApiCapacityIssues, getApiErrorMessage, getApiErrorStatus, normalizeApiError } from '../../utils/apiError';
import { CapacityIssueList } from './CapacityIssueList';
import type { CapacityIssue } from '../../types/gantt';

/** The server's refusals of a calculation or an apply that another change made stale. */
const PLAN_MOVED_CODES: ReadonlySet<string> = new Set(['iteration_version_conflict', 'planning_version_conflict']);
const planMoved = (cause: unknown): boolean => (
    getApiErrorStatus(cause) === 409 && PLAN_MOVED_CODES.has(normalizeApiError(cause, '').code ?? '')
);

/** The sentence under a disabled Apply; a state that is not listed needs none. */
const APPLY_SENTENCES: Partial<Record<ScheduleApplyState, string>> = {
    planUnread: 'planSchedule.applyPlanUnread',
    planChanged: 'planSchedule.applyPlanChanged',
    blocked: 'planSchedule.applyBlocked',
    reasonForbidden: 'planSchedule.reasonCheckForbidden',
    reasonRemoved: 'planSchedule.applyReasonRemoved',
    reasonUnchecked: 'planSchedule.applyReasonUnchecked',
    needsReason: 'planSchedule.applyNeedsRebaselineReason',
    stillBlocked: 'planSchedule.applyStillBlocked',
};

type ListedTask = Pick<Task, 'id' | 'start_date' | 'end_date' | 'is_deferred' | 'effective_is_deferred'> & { children?: ListedTask[] };

/**
 * Sorts the iteration's tasks into deferred and scheduled work. Deferred tasks are backlog work: they stay in list
 * views and never count in schedule checks. A subtask of a deferred task is deferred too. Works on a nested tree and
 * on a flattened list that keeps each task's subtasks.
 */
const sortByDeferral = (tasks: ListedTask[]) => {
    const deferred = new Set<number>();
    const scheduled = new Map<number, ListedTask>();
    const visit = (task: ListedTask, inherited: boolean) => {
        const isDeferred = inherited || Boolean(task.effective_is_deferred ?? task.is_deferred);
        if (isDeferred) deferred.add(task.id); else scheduled.set(task.id, task);
        task.children?.forEach(child => visit(child, isDeferred));
    };
    tasks.forEach(task => visit(task, false));
    deferred.forEach(id => scheduled.delete(id));
    return { deferred, scheduled: [...scheduled.values()] };
};

/** Ids of the tasks a calculated schedule gives a start and an end date, parent tasks included. */
const datedInSchedule = (tasks: GanttTask[] = []): Set<number> => {
    const dated = new Set<number>();
    const visit = (task: GanttTask) => {
        if (task.start_date && task.end_date) dated.add(task.id);
        task.children?.forEach(visit);
    };
    tasks.forEach(visit);
    return dated;
};

/**
 * Whether every task that is not deferred has its own start and end dates, whatever its status: finished and active
 * tasks alike, and a parent task as well as each of its subtasks. A parent task without its own dates fails the check
 * even when all its subtasks are dated. While a calculated schedule is shown, a task it dates counts as dated.
 */
const everyTaskHasDates = (scheduled: ListedTask[], calculated: Set<number>): boolean => (
    scheduled.length > 0 && scheduled.every(task => Boolean(task.start_date && task.end_date) || calculated.has(task.id))
);

export const PlanScheduleSection = ({ iteration, members, gantt, tasks: iterationTasks, done }: {
    /** The iteration's tasks from the task list, flattened, deferred tasks included; this section leaves those out. */
    iteration: Iteration; members: TeamMember[]; gantt?: GanttResponse; tasks: Task[]; done: boolean;
}) => {
    const { t, i18n } = useTranslation();
    const client = useQueryClient();
    const scopeLink = useScopeLink();
    const readOnly = useReadOnly();
    const workloads = usePlanScheduleWorkloads(iteration.id, members);
    // The page's own read of the chart, as the cache holds it. The cache marks it invalidated when something it shows
    // has changed, as an apply does, and when a read of it fails; only a later read that succeeds clears the mark.
    const chartKey = ['gantt', iteration.id];
    const chart = useSyncExternalStore(
        notify => client.getQueryCache().subscribe(notify),
        () => client.getQueryState<GanttResponse>(chartKey),
    );
    const [calculation, setCalculation] = useState<ScheduleCalculation | null>(null);
    const preview = calculation?.preview ?? null;
    const applySentenceId = useId();
    const [pending, setPending] = useState<'calculate' | 'apply' | null>(null);
    const [error, setError] = useState<string | null>(null);
    const [refusedIssues, setRefusedIssues] = useState<CapacityIssue[]>([]);
    const [applied, setApplied] = useState(false);
    const [closedIteration, setClosedIteration] = useState<string | null>(null);
    // Kept across Calculate again, so a reason given after a refusal is still there for the next apply.
    const [rebaselineReason, setRebaselineReason] = useState('');
    const refresh = () => Promise.all(['gantt', 'tasks', 'team', 'iterations', 'planning-navigation-summary', 'workload',
        'plan-schedule-workloads', 'projectSummary', 'projects'].map(key => client.invalidateQueries({ queryKey: [key] })));
    // Offered while the plan, calculated without a reason, or a refused apply says it adds to saved commitments.
    const reasonOffered = Boolean(calculation?.offered) || listsOverflow(refusedIssues);
    /**
     * Calculates without a reason. Where that answer adds to saved commitments and the typed reason qualifies, it
     * asks again with the reason and the same revisions, and shows that answer.
     */
    const calculate = async () => {
        setPending('calculate'); setError(null); setRefusedIssues([]); setCalculation(null); setApplied(false); setClosedIteration(null);
        try {
            // A plan marked changed is read first; the revision then comes from that read, not from this render.
            if (client.getQueryState(chartKey)?.isInvalidated) await client.refetchQueries({ queryKey: chartKey, exact: true });
            const revision = client.getQueryData<GanttResponse>(chartKey)?.iteration.revision ?? iteration.revision;
            const base = await ganttService.previewSchedule(iteration.id, [], revision);
            const offered = listsOverflow(base.schedule_result?.capacity_issues);
            const reason = reasonToSend(rebaselineReason, offered);
            if (reason === null) {
                setCalculation({ preview: base, reason, offered });
                return;
            }
            try {
                const checked = await ganttService.previewSchedule(iteration.id, [], base.input_revision,
                    { reason, expectedPlanningRevision: base.input_planning_revision });
                setCalculation({ preview: checked, reason, offered });
            } catch (cause) {
                // The answer without the reason stays, so the field stays and can be edited.
                const status = getApiErrorStatus(cause);
                const forbidden = status === 403 && normalizeApiError(cause, '').code === 'permission_denied';
                setCalculation({ preview: base, reason: null, offered, forbidden });
                const failed = t('planSchedule.reasonCheckFailed');
                setError(forbidden ? t('planSchedule.reasonCheckForbidden')
                    : status === 403 ? getApiErrorMessage(cause, failed) : failed);
                if (status === 409) await refresh();
            }
        } catch (cause) {
            setError(planMoved(cause) ? t('planSchedule.planMoved') : getApiErrorMessage(cause, t('planSchedule.calculateFailed')));
            if (getApiErrorStatus(cause) === 409) await refresh();
        }
        finally { setPending(null); }
    };
    const apply = async () => {
        if (!calculation) return;
        const { preview: answer, reason } = calculation;
        setPending('apply'); setError(null); setRefusedIssues([]);
        try {
            // Exactly what the shown answer was asked with.
            const result = await ganttService.schedule(iteration.id, answer.input_revision, answer.input_planning_revision,
                ...(reason ? [reason] : []));
            if (!result.success) throw new Error(t('planSchedule.applyFailed'));
            setApplied(true); setCalculation(null); setRebaselineReason('');
            await refresh();
        } catch (cause) {
            // A refusal that names capacity issues is worded from them below; the server's sentence is English.
            const issues = getApiCapacityIssues(cause);
            setError(issues.length ? t('planSchedule.applyRefusedCapacity')
                : planMoved(cause) ? t('planSchedule.planMoved') : getApiErrorMessage(cause, t('planSchedule.applyFailed')));
            setRefusedIssues(issues);
            setCalculation(null);
            await refresh();
        } finally { setPending(null); }
    };
    // A calculation describes the plan revision it was made from; after a later one its figures are history.
    const outdated = preview !== null && (gantt?.iteration.revision ?? iteration.revision) !== preview.input_revision;
    const projected = preview !== null && !outdated;
    // A saved figure read before an apply, or before a read that failed, is not the saved plan's: it is left out.
    const rowDays = projected ? preview.schedule_result?.row_days
        : chart?.isInvalidated ? undefined : chart?.data?.row_days;
    const rowDaysUnread = !projected && chart?.status === 'error';
    const rowDaysText = (row: RowDays): string => [
        t(projected ? 'planDays.projected' : 'planDays.saved'),
        t('planDays.tasks', { number: row.task_count }),
        row.occupied_days === null ? t('planDays.daysUnknown') : t('planDays.days', { number: row.occupied_days }),
        ...(row.tasks_without_days ? [t('planDays.withoutDays', { number: row.tasks_without_days })] : []),
    ].join(' · ');
    const tasks = preview?.tasks ?? gantt?.tasks ?? [];
    const ends = scheduleLeaves(tasks).flatMap(task => task.end_date ? [task.end_date] : []);
    const finish = ends.sort().at(-1);
    const result = preview?.schedule_result ?? gantt?.schedule_result;
    // The iteration's task list is the authority: the Gantt response and the schedule preview leave out or misreport
    // deferred tasks. An unsaved preview changes no saved dates, so it only adds the dates it calculated.
    const { deferred, scheduled } = sortByDeferral(iterationTasks);
    const everyTaskDated = everyTaskHasDates(scheduled, datedInSchedule(preview?.tasks));
    const unscheduled = (result?.unscheduled ?? []).filter(task => task.reason !== 'deferred' && !deferred.has(task.task_id));
    // Tasks the run could not place keep the dates they had; the screen says so instead of implying a calculation.
    const keptDates = (result?.kept_dates ?? []).filter(task => !deferred.has(task.task_id));
    // Days an assignee waits with nothing to do, each with the task that follows them.
    const idleDays = result?.idle_days ?? [];
    // The server's English message stands in when a reason arrives without the detail its sentence names.
    const idleReasonText = (gap: IdleGap): string => {
        if (gap.reason === 'waits_for_prerequisite') {
            return gap.waiting_on ? t('planSchedule.idleReasons.waits_for_prerequisite', { task: gap.waiting_on.task_title }) : gap.message;
        }
        if (gap.reason === 'earliest_start') {
            return gap.earliest_start ? t('planSchedule.idleReasons.earliest_start', { date: formatDate(gap.earliest_start, i18n.language) }) : gap.message;
        }
        return t(`planSchedule.idleReasons.${gap.reason}`, { defaultValue: gap.message });
    };
    const showResult = preview !== null || done || Boolean(result);
    const applyState = calculation && scheduleApplyState({
        calculation, typed: rebaselineReason,
        revision: gantt?.iteration.revision ?? iteration.revision,
        planMarkedChanged: Boolean(chart?.isInvalidated), planReading: chart?.fetchStatus === 'fetching',
        readOnly: readOnly.readOnly, pending: pending !== null,
    });
    const applySentence = applyState === 'readOnly' ? readOnly.reason
        : applyState && APPLY_SENTENCES[applyState] ? t(APPLY_SENTENCES[applyState]) : null;
    const reasonAsked = calculation?.reason != null && calculation.reason === reasonToSend(rebaselineReason, calculation.offered);
    const shownIssues = refusedIssues.length ? refusedIssues : (preview?.schedule_result?.capacity_issues ?? []);
    const advisoryIssues = shownIssues.filter(issue => ADVISORY_CAPACITY_ISSUE_CODES.has(issue.code));
    // Once the reason has been asked about, its field leaves the finding, which then no longer advises to give one.
    const fieldBelowFindings = calculation !== null && (calculation.reason !== null || Boolean(calculation.forbidden));
    // Closing a finished iteration changes shared capacity: the shown result is out of date until calculated again.
    const iterationClosed = (name: string) => { setClosedIteration(name); setRefusedIssues([]); setCalculation(null); setError(null); };
    const reasonField = <Textarea label={t('planSchedule.rebaselineReason')} help={t('planSchedule.rebaselineReasonHelp')}
        value={rebaselineReason} onChange={event => setRebaselineReason(event.target.value)}
        disabled={pending !== null || Boolean(readOnly.reason)} />;
    return <div className="space-y-4">
        <p className="text-sm text-content-secondary">{t('planSchedule.datesAreCalculated')}</p>
        <div>
            <div className="flex flex-wrap items-center gap-2">
                {/* Calculating sends the iteration to the scheduler, a request a read-only session may not make; Apply follows it. */}
                <DisabledControl reason={readOnly.reason} disabled={pending !== null}>
                    {props => (
                        <Button {...props} variant={!preview && !done ? 'primary' : 'secondary'} isLoading={pending === 'calculate'} onClick={() => void calculate()}>
                            {t('planSchedule.calculate')}
                        </Button>
                    )}
                </DisabledControl>
                {preview && <Button variant="primary" isLoading={pending === 'apply'} disabled={applyState !== 'available'}
                    title={applySentence ?? undefined} aria-describedby={applySentence ? applySentenceId : undefined}
                    onClick={() => void apply()}>{t('planSchedule.apply')}</Button>}
                <ButtonLink  to={scopeLink(withPlanReturn('/gantt', 'schedule'))} variant="secondary">{t('planSchedule.openGantt')}</ButtonLink>
            </div>
            {/* Both regions stay on the page, so that a screen reader says what appears in them. */}
            <div role="status" id={applySentenceId}><DisabledReason reason={applySentence} className="mt-1" /></div>
            <div role="status" className="text-sm text-content-secondary">
                {pending === 'calculate' && <p className="mt-1">{t('planSchedule.calculating')}</p>}
                {reasonAsked && <p className="mt-1">{t('planSchedule.reasonChecked')}</p>}
            </div>
        </div>
        {error && <p role="alert" className="text-sm text-feedback-danger-foreground">{error}</p>}
        <CapacityIssueList issues={blockingCapacityIssues(shownIssues)} onIterationClosed={iterationClosed}
            readOnlyReason={readOnly.reason} rebaselineField={reasonOffered && !fieldBelowFindings ? reasonField : undefined} />
        <CapacityIssueList issues={advisoryIssues} title={t('planSchedule.capacityNotes')} onIterationClosed={iterationClosed}
            readOnlyReason={readOnly.reason} />
        {reasonOffered && fieldBelowFindings && reasonField}
        {closedIteration && <p role="status" className="text-sm text-content-secondary">{t('planSchedule.closedFinished', { name: closedIteration })}</p>}
        {applied && <p role="status" className="text-sm text-content-secondary">{t('planSchedule.applied')}</p>}
        {showResult && <>
            <section className="plan-checkpoint-evidence" aria-label={t('planSchedule.result')}>
                <h3>{t(preview ? 'planSchedule.preview' : 'planSchedule.saved')}</h3>
                <dl>
                    <div className={finish && finish > iteration.end_date ? 'exception' : undefined}><dt>{t('planSchedule.calculatedEnd')}</dt><dd>{finish ? formatDate(finish, i18n.language) : t('plan.master.notAvailable')}</dd></div>
                    <div><dt>{t('planSchedule.iterationEnd')}</dt><dd>{formatDate(iteration.end_date, i18n.language)}</dd></div>
                </dl>
            </section>
            {workloads.isLoading ? <QueryLoadingState message={t('planSchedule.loadingCapacity')} />
                : workloads.isError ? <QueryErrorState error={workloads.error} fallback={t('planSchedule.capacityFailed')} onRetry={() => void workloads.refetch()} />
                    : <div className="space-y-2">
                        <div className="overflow-x-auto"><table className="plan-schedule-loads">
                            <caption>{t('planSchedule.hoursAgainstCapacity')}</caption>
                            <thead><tr><th scope="col">{t('planWork.row')}</th><th scope="col">{t('planSchedule.hours')}</th><th scope="col">{t('planWork.capacity')}</th></tr></thead>
                            <tbody>{(workloads.data ?? []).map(row => {
                                const held = rowDays?.find(item => item.member_id === row.team_member_id);
                                return <Fragment key={row.team_member_id}>
                                    <tr className={held ? 'plan-schedule-loads-figures' : undefined}>
                                        <th scope="row">{row.name}</th>
                                        <td className={row.allocated_hours !== undefined && row.capacity_hours !== undefined && row.allocated_hours > row.capacity_hours ? 'text-feedback-warning-foreground' : undefined}>{row.allocated_hours === undefined ? t('plan.master.unknown') : t('capacity.hourValue', { hours: formatDecimal(row.allocated_hours, i18n.language) })}</td>
                                        <td>{row.capacity_hours === undefined ? t('plan.master.unknown') : t('capacity.hourValue', { hours: formatDecimal(row.capacity_hours, i18n.language) })}</td>
                                    </tr>
                                    {held && <tr className="plan-schedule-loads-days"><td colSpan={3}>{rowDaysText(held)}</td></tr>}
                                </Fragment>;
                            })}</tbody>
                        </table>{members.length === 0 && <p className="text-sm text-content-secondary">{t('plan.status.noPeople')}</p>}</div>
                        {rowDaysUnread && <QueryErrorState message={t('planDays.readFailed')} isRetrying={chart.fetchStatus === 'fetching'}
                            onRetry={() => void client.refetchQueries({ queryKey: chartKey, exact: true })} />}
                        {outdated && <p role="status" className="text-sm text-content-secondary">{t('planDays.outdated')}</p>}
                        {projected && rowDays && <p className="text-sm text-content-secondary">{t('planDays.hoursSaved')}</p>}
                        {rowDays && <details className="text-sm">
                            <summary className="cursor-pointer py-2 text-action">{t('planDays.why')}</summary>
                            <div className="space-y-2 text-content-secondary">
                                <p>{t('planDays.whyDays')}</p>
                                <p>{t('planDays.whatCounts')}</p>
                                <ul className="list-disc space-y-1 pl-5"><li>{t('planDays.counted')}</li><li>{t('planDays.notCounted')}</li></ul>
                            </div>
                        </details>}
                    </div>}
            <section aria-label={t('planSchedule.withoutDates')} className="space-y-2">
                <h3 className="text-sm font-semibold">{t('planSchedule.withoutDates')}</h3>
                {everyTaskDated ? <p className="text-sm text-content-secondary">{t('planSchedule.allDated')}</p>
                    : unscheduled.length ? <ul className="plan-schedule-reasons">{unscheduled.map(task => <li key={task.task_id}>
                    <Link className="underline" to={scopeLink(withPlanReturn('/tasks', 'schedule', { task: String(task.task_id) }))}>{task.task_title}</Link>
                    <p>{task.message}</p>
                </li>)}</ul> : <p className="text-sm text-content-secondary">{t('planSchedule.calculateForReasons')}</p>}
            </section>
            {keptDates.length > 0 && <section aria-label={t('planSchedule.keptDates')} className="space-y-2">
                <h3 className="text-sm font-semibold">{t('planSchedule.keptDates')}</h3>
                <p className="text-sm text-content-secondary">{t('planSchedule.keptDatesHelp')}</p>
                <ul className="plan-schedule-reasons">{keptDates.map(task => <li key={task.task_id}>
                    <Link className="underline" to={scopeLink(withPlanReturn('/tasks', 'schedule', { task: String(task.task_id) }))}>{task.task_title}</Link>
                    {' · '}{t('planSchedule.keptDatesRange', { start: formatDate(task.start_date, i18n.language), end: formatDate(task.end_date, i18n.language) })}
                    <p>{unscheduledReasonText(t, task)}</p>
                    {task.date_rule && <p className="text-feedback-warning-foreground">{t(`planSchedule.dateRules.${task.date_rule}`, { defaultValue: task.message })}</p>}
                </li>)}</ul>
            </section>}
            {idleDays.length > 0 && <section aria-label={t('planSchedule.idleDays')} className="space-y-2">
                <h3 className="text-sm font-semibold">{t('planSchedule.idleDays')}</h3>
                <p className="text-sm text-content-secondary">{t('planSchedule.idleDaysHelp')}</p>
                <ul className="plan-schedule-reasons">{idleDays.map(row => <li key={row.member_id}>
                    <strong>{row.member_name}</strong>{' · '}{t('planSchedule.idleDaysCount', { count: row.idle_working_days })}
                    <ul>{row.gaps.map(gap => <li key={gap.start_date}>
                        {t('planSchedule.idleGap', { start: formatDate(gap.start_date, i18n.language), end: formatDate(gap.end_date, i18n.language), count: gap.working_days })}{' '}
                        <Link className="underline" to={scopeLink(withPlanReturn('/tasks', 'schedule', { task: String(gap.task_id) }))}>{gap.task_title}</Link>
                        {'. '}{idleReasonText(gap)}
                    </li>)}</ul>
                </li>)}</ul>
            </section>}
        </>}
    </div>;
};

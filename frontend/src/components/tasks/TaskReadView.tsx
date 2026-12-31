import { TaskAssigneeDisplay } from './TaskAssigneeDisplay';
import { useTaskAssigneeDisplay } from './useTaskAssigneeDisplay';
import { useEffect, useMemo, useRef, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useSearchParams } from 'react-router-dom';
import { useChangeSearchParams } from '../../navigation/useCurrentAddress';
import { useTranslation } from 'react-i18next';
import clsx from 'clsx';
import { Link2, Pencil } from 'lucide-react';
import type { Task, TaskBrief } from '../../types/task';
import { AcceptedCriteria } from './AcceptedCriteria';
import { isClosedAccepted } from './closedAcceptance';
import { taskService } from '../../services/taskService';
import { Button } from '../common/Button';
import { DisabledControl } from '../common/DisabledControl';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { ButtonLink } from '../common/ButtonLink';
import { Input } from '../common/Input';
import { useScopeLink } from '../../features/scope/useScopeLink';
import { useToast } from '../feedback/toast';
import { getApiErrorMessage, normalizeApiError } from '../../utils/apiError';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';
import { formatDate, formatDateTime } from '../../utils/formatDate';
import { pillToneClassName, STATE_TONE } from '../ui/tone';
import { isEndedState, stateOf } from '../../utils/taskState';
import { TaskStateChipBadge } from './taskRowParts';
import { DeliveryToken } from '../delivery/DeliveryToken';
import { TaskDeliverySection } from '../delivery/TaskDeliverySection';
import { emptyTaskBrief } from './taskEditorContract';
import { TaskBriefEditor } from './TaskBriefEditor';
import { TaskWorkPanel } from './TaskWorkPanel';
import { TaskRoutingSummary } from './TaskRoutingSummary';
import { WaitingWorkNotice } from './WaitingWorkNotice';
import { OwnerApprovalNotice } from './OwnerApprovalNotice';
import { approvalsHeadingId, useOwnerApproval } from './ownerApproval';
import { TeamRecordLink } from '../team/TeamRecordLink';
import { TaskReassign } from './TaskReassign';
import { DeliveryDependencies } from './DeliveryDependencies';
import { GitHubReconciliationPanel } from './GitHubReconciliationPanel';
import { useTaskViewSession, type TaskViewSession, type TaskViewSessionUpdate } from './taskViewSession';
import { TaskDiscussion } from './TaskDiscussion';
import { TimeEntriesPanel } from './TimeEntriesPanel';
import { TaskTimelinePanel } from './TaskTimelinePanel';
import { formatDecimal, formatEffortDays } from '../../utils/workNumbers';

export type TaskViewPart = 'brief' | 'work' | 'activity';
export const TASK_PART_PARAM = 'part';
const PARTS: TaskViewPart[] = ['brief', 'work', 'activity'];

const parsePart = (value: string | null): TaskViewPart => (PARTS.includes(value as TaskViewPart) ? value as TaskViewPart : 'brief');

/**
 * The one next transition people usually take from each status. Start and submit run at once with a
 * standard reason; review needs a result per criterion, so it opens Work & review.
 */
const NEXT_TRANSITION: Partial<Record<Task['status'], { action: string; labelKey: string; reasonKey?: string }>> = {
    planned: { action: 'start_manual', labelKey: 'domain.action_start_manual', reasonKey: 'taskView.startReason' },
    active: { action: 'resolve_manual', labelKey: 'domain.action_resolve_manual', reasonKey: 'taskView.submitReason' },
    resolved: { action: 'review', labelKey: 'taskView.reviewWork' },
};

/** True when the server rejected the command because it wants a reason from the person. */
const reasonRequired = (error: unknown) => {
    const normalized = normalizeApiError(error, '');
    if (normalized.status !== 422 && normalized.code !== 'reason_required') return false;
    return normalized.code === 'reason_required'
        || normalized.fieldErrors.some(item => item.field === 'reason' || /\breason\b/i.test(item.message))
        || /\breason\b/i.test(normalized.message);
};

/** Sections that can hold an unsaved draft. Each reports its own flag, so one section cannot clear another's. */
type DraftSection = 'work' | 'dependencies' | 'time' | 'discussion';
/** Dirty flags for the task they were reported for; flags from another task never count. */
type SectionDirty = { taskId: number; sections: Partial<Record<DraftSection, boolean>> };

const withSectionDirty = (current: SectionDirty, taskId: number, section: DraftSection, dirty: boolean): SectionDirty => {
    if (current.taskId !== taskId) return dirty ? { taskId, sections: { [section]: true } } : current;
    if (Boolean(current.sections[section]) === dirty) return current;
    return { taskId, sections: { ...current.sections, [section]: dirty } };
};

const BriefField = ({ label, value }: { label: string; value: string }) => (
    value.trim() ? (
        <div className="flex flex-col gap-1.5">
            <h3 className="text-xs font-semibold uppercase tracking-wide text-content-secondary">{label}</h3>
            <p className="whitespace-pre-wrap text-sm leading-relaxed text-content-primary">{value}</p>
        </div>
    ) : null
);

/**
 * Read-first task view: Brief, Work & review, Activity. Nothing is an input
 * until a section is edited; the part is kept in the URL beside ?task=<id>.
 */
export const TaskReadView = ({ task, draftKey, session: heldSession, onSession: onHeldSession, onTaskUpdated, onOpenTask, onEditAll, onDirty, onPending, onReload }: {
    /** Panel state held by the drawer across version remounts; the view keeps its own when none is given. */
    session?: TaskViewSession;
    onSession?: TaskViewSessionUpdate;
    task: Task;
    draftKey: string | null;
    onTaskUpdated: (task: Task) => void;
    /** Opens another task from a link in this view, such as a superseded task's successor; the drawer closes and navigates. */
    onOpenTask?: (taskId: number, part?: 'work') => void;
    onEditAll: () => void;
    onDirty: (dirty: boolean) => void;
    onPending: (pending: boolean) => void;
    onReload: () => void;
}) => {
    const { t, i18n } = useTranslation();
    const assigneeDisplay = useTaskAssigneeDisplay(task, task.iteration_id, true);
    const scopeLink = useScopeLink();
    const toast = useToast();
    const queryClient = useQueryClient();
    const [params] = useSearchParams();
    const changeSearchParams = useChangeSearchParams();
    const part = parsePart(params.get(TASK_PART_PARAM));
    const [briefDraft, setBriefDraft] = useState<TaskBrief | null>(null);
    const [reasonDraft, setReasonDraft] = useState<string | null>(null);
    const [sectionDirty, setSectionDirty] = useState<SectionDirty>({ taskId: task.id, sections: {} });
    // A saved reassignment replaces the control (it is keyed by version), so the new one takes focus back.
    const [refocusVersion, setRefocusVersion] = useState<number | null>(null);
    const [ownSession, ownUpdate] = useTaskViewSession(draftKey);
    const session = heldSession ?? ownSession;
    const updateSession = onHeldSession ?? ownUpdate;
    const editingBrief = briefDraft !== null;
    const anySectionDirty = sectionDirty.taskId === task.id && Object.values(sectionDirty.sections).some(Boolean);
    const locked = editingBrief || anySectionDirty;
    // A read-only session reads every part, but each action that would change the task is off with the reason.
    const readOnly = useReadOnly();
    // Stable per task, so a section's effects re-run only when the task changes, and its cleanup clears only its own flag.
    const reportDirty = useMemo(() => {
        const report = (section: DraftSection) => (dirty: boolean) => setSectionDirty(current => withSectionDirty(current, task.id, section, dirty));
        return { work: report('work'), dependencies: report('dependencies'), time: report('time'), discussion: report('discussion') };
    }, [task.id]);
    // The drawer's close guard follows the aggregate of every section and the brief edit.
    const dirtyForDrawer = editingBrief || anySectionDirty;
    useEffect(() => { onDirty(dirtyForDrawer); }, [dirtyForDrawer, onDirty]);
    useEffect(() => () => onDirty(false), [onDirty]);

    const setPart = (next: TaskViewPart) => changeSearchParams(nextParams => {
        if (next === 'brief') nextParams.delete(TASK_PART_PARAM); else nextParams.set(TASK_PART_PARAM, next);
    }, { replace: true });
    const ownerApproval = useOwnerApproval(task);
    // Set when the section to move to is on a part that is not shown yet.
    const wantsApprovals = useRef(false);
    /** Moves to the Owner approvals section; false while it is not on the page. */
    const focusApprovals = () => {
        const heading = document.getElementById(approvalsHeadingId(task.id));
        if (!heading) return false;
        // The view's header stays on top and grows as it wraps, so the section stops below its present height.
        const header = heading.closest('.task-read-view')?.querySelector('header');
        heading.style.scrollMarginTop = `${(header?.getBoundingClientRect().height ?? 0) + 8}px`;
        heading.scrollIntoView?.({ block: 'start' });
        heading.focus({ preventScroll: true });
        return true;
    };
    useEffect(() => {
        if (wantsApprovals.current && focusApprovals()) wantsApprovals.current = false;
    });
    const goToApprovals = () => {
        if (part === 'work' && focusApprovals()) return;
        wantsApprovals.current = true;
        setPart('work');
    };
    const startBriefEdit = () => {
        setPart('brief');
        setBriefDraft(task.brief ? structuredClone(task.brief) : { ...emptyTaskBrief(), context: task.description ?? '' });
    };

    // feedback-policy: mutation pending,inline
    const saveBrief = useMutation({
        mutationFn: (brief: TaskBrief) => taskService.writeBrief(task.id, task.version, brief),
        onMutate: () => onPending(true),
        onSuccess: latest => {
            setBriefDraft(null);
            onTaskUpdated(latest);
            void queryClient.invalidateQueries({ queryKey: ['tasks'] });
            toast.success(t('taskView.briefSaved', { title: latest.title }));
        },
        onSettled: () => onPending(false),
    });

    // Canceled and superseded work keeps the status it had, but it is not work to start, submit or review.
    const next = isEndedState(stateOf(task)) ? undefined : NEXT_TRANSITION[task.status];
    // Shared with Work & review, so the header and the panel read one availability snapshot.
    // feedback-policy: query loading,error,retry,empty
    const actions = useQuery({ queryKey: ['taskActions', task.id, task.version], queryFn: () => taskService.actions(task.id), enabled: Boolean(next?.reasonKey) });
    // feedback-policy: mutation pending,inline
    const transition = useMutation({
        meta: { success: (_data, variables) => t('feedback.commandDone', { action: t(`domain.action_${(variables as { action: string }).action}`), name: task.title }) } satisfies MutationFeedbackMeta,
        mutationFn: ({ action, reason }: { action: string; reason: string }) => taskService.command(task.id, {
            action, expected_version: task.version, reason,
            expected_claim_generation: actions.data?.claim_generation, expected_running_run_ids: actions.data?.running_run_ids,
            expected_live_assignment_ids: actions.data?.live_assignment_ids,
        }),
        onMutate: () => onPending(true),
        onSuccess: latest => {
            setReasonDraft(null);
            onTaskUpdated(latest);
            void queryClient.invalidateQueries({ queryKey: ['tasks'] });
        },
        onError: error => { if (reasonRequired(error)) setReasonDraft(current => current ?? ''); },
        onSettled: () => onPending(false),
    });
    const criteriaCount = task.brief?.acceptance_criteria.length ?? 0;
    const runNext = () => {
        if (!next) return;
        const available = actions.data?.actions.find(item => item.action === next.action)?.allowed;
        // Review, a blocked action and a submit without criteria are explained in Work & review.
        if (!next.reasonKey || !available || (next.action === 'resolve_manual' && criteriaCount === 0)) { setPart('work'); return; }
        transition.mutate({ action: next.action, reason: t(next.reasonKey) });
    };

    const progressFor = (criterionId: string) => task.progress?.criteria.find(item => item.criterion_id === criterionId);
    const criteria = task.brief?.acceptance_criteria ?? [];
    const doneCount = criteria.filter(criterion => progressFor(criterion.id)?.state === 'completed').length;
    const closedAccepted = isClosedAccepted(task);
    // The same state the row and the card name, from the same read as the status line beside it.
    const { delivery } = assigneeDisplay;
    // A connected agent that has not been sent the task gets it through dispatch, not a manual start,
    // in the header and in Work & review alike. The link opens the pipeline's dispatch panel; in the
    // pipeline that panel is already above.
    const offerDispatch = task.status === 'planned' && !isEndedState(stateOf(task)) && assigneeDisplay.dispatch === 'notSentYet';
    const dispatchShown = params.get('layout') === 'pipeline';
    // Owner is shown only when it is known to differ from the assignee's profile: with no assignee,
    // or once that profile has been read. While it loads, fails or has no team row, Owner stays hidden.
    const ownerDiffers = Boolean(task.owner) && (!task.assignee
        || (assigneeDisplay.profileId !== undefined && task.owner?.id !== assigneeDisplay.profileId));
    const copyLink = async () => {
        const url = new URL(window.location.href);
        url.searchParams.set('task', String(task.id));
        try {
            await navigator.clipboard.writeText(url.toString());
            toast.success(t('taskView.linkCopied'));
        } catch {
            toast.error(t('taskView.linkCopyFailed'));
        }
    };
    const partLabel = (value: TaskViewPart) => {
        if (value === 'brief') return t('taskView.partBrief');
        if (value === 'activity') return t('taskView.partActivity');
        if (closedAccepted) return t('taskView.partWorkAccepted');
        return criteria.length > 0 ? t('taskView.partWorkCount', { done: doneCount, total: criteria.length }) : t('taskView.partWork');
    };

    return (
        <div className="task-read-view flex flex-col gap-5">
            <header className="sticky top-0 z-10 -mx-4 flex flex-col gap-3 border-b border-border bg-surface-card px-4 pb-0 pt-1 sm:-mx-6 sm:px-6">
                <div className="flex flex-wrap items-center gap-x-3 gap-y-2 text-sm">
                    <span data-task-state={stateOf(task)} className={clsx('rounded-full px-2.5 py-0.5 text-xs font-semibold', pillToneClassName[STATE_TONE[stateOf(task)]])}>
                        {t(`statuses.${stateOf(task)}`)}
                    </span>
                    {delivery && <TaskStateChipBadge chip={{ kind: delivery }} />}
                    <DeliveryToken task={task} wraps />
                    {stateOf(task) === 'superseded' && task.successor_task_id && (
                        <Button type="button" variant="ghost" size="sm" onClick={() => {
                            if (onOpenTask) { onOpenTask(task.successor_task_id as number); return; }
                            changeSearchParams(next => { next.set('task', String(task.successor_task_id)); next.delete(TASK_PART_PARAM); });
                        }}>
                            {t('stoppedWork.supersededBy', { id: task.successor_task_id })}
                        </Button>
                    )}
                    <TaskAssigneeDisplay linkProfile task={task} iterationId={task.iteration_id} />
                    {task.owner && ownerDiffers && <span className="text-content-secondary">{t('taskView.owner')} <b className="font-semibold text-content-primary">{task.owner.name}</b></span>}
                    {task.end_date && <span className="text-content-secondary">{t('taskView.due')} <b className="font-semibold text-content-primary">{formatDate(task.end_date, i18n.language)}</b></span>}
                    <span className="flex-1" />
                    <Button type="button" variant="ghost" size="sm" aria-label={t('taskView.copyLink')} title={t('taskView.copyLink')} onClick={() => { void copyLink(); }}>
                        <Link2 className="h-4 w-4" aria-hidden="true" />
                    </Button>
                    {offerDispatch && !dispatchShown && (locked
                        ? <Button type="button" size="sm" disabled>{t('taskView.sendToAgent')}</Button>
                        : <ButtonLink size="sm" to={scopeLink(`/tasks?layout=pipeline&task=${task.id}`)}>{t('taskView.sendToAgent')}</ButtonLink>)}
                    {next && !offerDispatch && (
                        <DisabledControl reason={readOnly.reason} disabled={locked || reasonDraft !== null || (Boolean(next.reasonKey) && actions.isLoading)}>
                            {props => <Button {...props} type="button" size="sm"
                                isLoading={transition.isPending && reasonDraft === null} onClick={runNext}>
                                {t(next.labelKey)}
                            </Button>}
                        </DisabledControl>
                    )}
                </div>
                {locked && <p role="status" className="rounded-md bg-surface-muted px-3 py-2 text-sm text-content-secondary">{t('taskView.saveToChangeStatus')}</p>}
                {next && reasonDraft !== null && (
                    <form className="flex flex-col gap-2 rounded-md border border-border px-3 py-3"
                        onSubmit={event => { event.preventDefault(); if (reasonDraft.trim()) transition.mutate({ action: next.action, reason: reasonDraft.trim() }); }}>
                        <p className="text-sm text-content-secondary">{t('taskView.reasonNeeded')}</p>
                        <Input label={t('domain.reason')} required value={reasonDraft} maxLength={2000} disabled={transition.isPending}
                            onChange={event => setReasonDraft(event.target.value)} />
                        <div className="flex justify-end gap-2">
                            <Button type="button" variant="ghost" size="sm" disabled={transition.isPending} onClick={() => { setReasonDraft(null); transition.reset(); }}>{t('taskView.cancelReason')}</Button>
                            <Button type="submit" size="sm" disabled={!reasonDraft.trim()} isLoading={transition.isPending}>{t(next.labelKey)}</Button>
                        </div>
                    </form>
                )}
                {transition.isError && !reasonRequired(transition.error) && (
                    <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(transition.error, t('taskView.statusChangeFailed'))}</p>
                )}
                <nav aria-label={t('taskView.parts')} className="flex gap-1">
                    {PARTS.map(value => (
                        <Button key={value} type="button" aria-current={part === value ? 'page' : undefined}
                            onClick={() => setPart(value)}
                            className={clsx('border-b-2 px-3 py-2.5 text-sm', part === value
                                ? 'border-action font-semibold text-content-primary'
                                : 'border-transparent font-medium text-content-secondary hover:text-content-primary')} variant="secondary">
                            {partLabel(value)}
                        </Button>
                    ))}
                </nav>
            </header>
            <OwnerApprovalNotice task={task} approval={ownerApproval} onRecord={goToApprovals} recordDisabled={editingBrief} onOpenTask={onOpenTask} />
            <WaitingWorkNotice task={task} agentAssignee={assigneeDisplay.kind === 'agent'} assigneeProfileId={assigneeDisplay.profileId}
                awaitsApproval={ownerApproval.waiting !== null} />
            {task.status === 'active' && task.retained_work && !task.claimed_by && !task.agent_working && (
                <aside className="space-y-1 rounded-md border border-border bg-surface-subtle p-3 text-sm">
                    <strong>{t('agentDispatch.retained')}</strong>
                    <p>{t(`agentDispatch.output.${task.retained_work.kind}`, { run: task.retained_work.run_id })}
                        {task.retained_work.evidence_revision && <code className="ml-1">{task.retained_work.evidence_revision.slice(0, 12)}</code>}
                    </p>
                    {task.retained_work.estimate_state === 'review_required' ? (
                        <>
                            <p className="font-medium text-feedback-warning-foreground">
                                {t('agentDispatch.estimateStale')}
                            </p>
                            {task.retained_work.previous_hours != null && (
                                <p>{t('agentDispatch.previous', { hours: formatDecimal(task.retained_work.previous_hours, i18n.language, 2) })}</p>
                            )}
                            <p>{t(task.retained_work.review_reason === 'basis_changed'
                                ? 'agentDispatch.basisChanged' : 'agentDispatch.missingEvidence')}</p>
                        </>
                    ) : task.retained_work.estimate_state === 'never_reviewed' || task.retained_work.remaining_hours == null ? (
                        <p>{t('agentDispatch.needsEstimate')}</p>
                    ) : (
                        <p>{t('agentDispatch.remaining', { hours: formatDecimal(task.retained_work.remaining_hours, i18n.language, 2) })}</p>
                    )}
                    {task.retained_work.reviewed_by != null && task.retained_work.reviewed_at && (
                        <p className="text-xs text-content-secondary">
                            {t('agentDispatch.reviewed', {
                                actor: task.retained_work.reviewed_by,
                                date: formatDateTime(task.retained_work.reviewed_at),
                            })}
                        </p>
                    )}
                </aside>
            )}

            {part === 'brief' && !editingBrief && (
                <section aria-label={t('taskView.partBrief')} className="flex flex-col gap-5">
                    <div className="flex items-start justify-between gap-3">
                        {task.brief ? <BriefField label={t('taskView.goal')} value={task.brief.goal} />
                            : <p className="whitespace-pre-wrap text-sm leading-relaxed text-content-primary">{task.description || t('taskView.noBrief')}</p>}
                        <DisabledControl reason={readOnly.reason} className="shrink-0">
                            {props => <Button {...props} type="button" variant="secondary" size="sm" onClick={startBriefEdit}>
                                <Pencil className="mr-1 h-3.5 w-3.5" aria-hidden="true" />{t('taskView.editBrief')}
                            </Button>}
                        </DisabledControl>
                    </div>
                    {task.brief && (
                        <>
                            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
                                <BriefField label={t('taskView.inScope')} value={task.brief.scope} />
                                <BriefField label={t('taskView.outOfScope')} value={task.brief.exclusions} />
                            </div>
                            <BriefField label={t('taskView.context')} value={task.brief.context} />
                            <div className="flex flex-col gap-2">
                                <div className="flex items-baseline justify-between">
                                    <h3 className="text-xs font-semibold uppercase tracking-wide text-content-secondary">{t('taskView.acceptanceCriteria')}</h3>
                                    {criteria.length > 0 && <Button type="button" className="text-sm font-medium text-action hover:underline" onClick={() => setPart('work')} variant="secondary">{t('taskView.seeEvidence')}</Button>}
                                </div>
                                {closedAccepted ? <AcceptedCriteria task={task} criteria={criteria} /> : <ol className="flex flex-col gap-2">
                                    {criteria.map(criterion => {
                                        const state = progressFor(criterion.id)?.state ?? 'pending';
                                        return (
                                            <li key={criterion.id} className="flex items-start gap-3 rounded-lg border border-border px-3 py-2.5">
                                                <span className={clsx('mt-0.5 shrink-0 rounded-full px-2 py-0.5 text-xs font-semibold',
                                                    state === 'completed' ? 'bg-feedback-success-muted text-feedback-success-foreground' : 'bg-surface-subtle text-content-secondary')}>
                                                    {t(`domain.${state}`)}
                                                </span>
                                                <span className="text-sm leading-relaxed">{criterion.text}</span>
                                            </li>
                                        );
                                    })}
                                </ol>}
                            </div>
                            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2">
                                <BriefField label={t('taskView.verification')} value={task.brief.verification} />
                                <BriefField label={t('taskView.artifacts')} value={task.brief.artifact_expectations} />
                            </div>
                        </>
                    )}
                    <section aria-label={t('taskReassign.title')} className="flex flex-col gap-3 border-t border-border-subtle pt-4">
                        <h3 className="text-xs font-semibold uppercase tracking-wide text-content-secondary">{t('taskReassign.title')}</h3>
                        <TaskRoutingSummary routing={task.brief?.routing} />
                        {task.status === 'planned' && !task.is_composite && !task.claimed_by && !task.agent_working && !task.brief?.routing?.first_rung && (
                            <TeamRecordLink target={{ tab: 'models', modelTask: task.id }} taskId={task.id}>
                                {t('modelChoice.openModels')}
                            </TeamRecordLink>
                        )}
                        {task.iteration_id !== null && (
                            <TaskReassign key={`${task.id}:${task.version}`} task={task} disabled={locked} readOnlyReason={readOnly.reason} focusOnMount={refocusVersion === task.version}
                                onSaved={updated => setRefocusVersion(updated.version)} onTaskUpdated={onTaskUpdated} onPending={onPending} />
                        )}
                    </section>
                    <div className="flex flex-col gap-3 border-t border-border-subtle pt-4">
                        <div className="flex items-baseline justify-between">
                            <h3 className="text-xs font-semibold uppercase tracking-wide text-content-secondary">{t('taskView.planning')}</h3>
                            <DisabledControl reason={readOnly.reason}>
                                {props => <Button {...props} type="button" variant="secondary" size="sm" onClick={onEditAll}>{t('taskView.editPlanning')}</Button>}
                            </DisabledControl>
                        </div>
                        <dl className="grid grid-cols-2 gap-3 text-sm sm:grid-cols-4">
                            <div><dt className="text-xs text-content-secondary">{t('taskView.effort')}</dt><dd className="font-semibold">{formatEffortDays(task.effort_days, i18n.language) ?? t('domain.unknownEstimate')}</dd></div>
                            <div><dt className="text-xs text-content-secondary">{t('taskView.priority')}</dt><dd className="font-semibold">{t('taskView.priorityValue', { priority: task.priority })}</dd></div>
                            <div><dt className="text-xs text-content-secondary">{t('taskView.waitsFor')}</dt><dd className="font-semibold">{task.dependencies.length > 0 ? t('taskView.waitsForCount', { count: task.dependencies.length }) : t('common.none')}</dd></div>
                            <div><dt className="text-xs text-content-secondary">{t('taskView.scheduled')}</dt><dd className="font-semibold">{task.start_date && task.end_date ? `${formatDate(task.start_date, i18n.language)} – ${formatDate(task.end_date, i18n.language)}` : t('taskView.notScheduled')}</dd></div>
                        </dl>
                    </div>
                </section>
            )}

            {part === 'brief' && briefDraft && (
                <form className="flex flex-col gap-4" onSubmit={event => { event.preventDefault(); saveBrief.mutate(briefDraft); }}>
                    <TaskBriefEditor part="essential" value={briefDraft} onChange={setBriefDraft} disabled={saveBrief.isPending} />
                    <details>
                        <summary className="cursor-pointer text-sm text-content-secondary">{t('quickCapture.moreFields')}</summary>
                        <div className="mt-4"><TaskBriefEditor part="details" value={briefDraft} onChange={setBriefDraft} disabled={saveBrief.isPending} /></div>
                    </details>
                    <p className="text-xs text-content-secondary">{t('taskView.criterionRevisionHelp')}</p>
                    {saveBrief.isError && <p role="alert" className="text-sm text-feedback-danger-foreground">{getApiErrorMessage(saveBrief.error, t('taskView.briefSaveFailed'))}</p>}
                    <footer className="sticky bottom-0 -mx-4 flex items-center justify-between gap-3 border-t border-border bg-surface-card px-4 py-3 sm:-mx-6 sm:px-6">
                        <span className="text-sm text-content-secondary">{t('taskView.unsavedBrief')}</span>
                        <div className="flex gap-2">
                            <Button type="button" variant="secondary" disabled={saveBrief.isPending} onClick={() => { setBriefDraft(null); saveBrief.reset(); }}>{t('taskView.discard')}</Button>
                            <Button type="submit" isLoading={saveBrief.isPending}>{t('taskView.saveBrief')}</Button>
                        </div>
                    </footer>
                </form>
            )}

            {part === 'work' && (
                <section aria-label={t('taskView.partWork')} className="flex flex-col gap-5">
                    <TaskDeliverySection task={task} />
                    <TaskWorkPanel key={`${task.id}:${task.version}`} task={task} draftKey={draftKey} disabled={editingBrief}
                        onEditBrief={startBriefEdit} onDirty={reportDirty.work} onPending={onPending} onReload={onReload}
                        offerDispatch={offerDispatch} onNavigate={onOpenTask}
                        onUpdated={onTaskUpdated} />
                    <GitHubReconciliationPanel task={task} session={session} onSession={updateSession} onTaskUpdated={onTaskUpdated} />
                    <DeliveryDependencies key={task.id} task={task} disabled={editingBrief} draftKey={draftKey} session={session} onSession={updateSession} onDirty={reportDirty.dependencies} onPending={onPending} onUpdated={onTaskUpdated} />
                    {task.project_id && <TimeEntriesPanel key={task.id} projectId={task.project_id} taskId={task.id} draftKey={draftKey} disabled={editingBrief}
                        onDirty={reportDirty.time} onPending={onPending} />}
                </section>
            )}

            {part === 'activity' && (
                <section aria-label={t('taskView.partActivity')} className="flex flex-col gap-5">
                    <TaskDiscussion key={task.id} taskId={task.id} draftKey={draftKey} disabled={editingBrief} onDirty={reportDirty.discussion} onPending={onPending} />
                    <TaskTimelinePanel task={task} />
                </section>
            )}

            <div className="border-t border-border-subtle pt-3">
                <DisabledControl reason={readOnly.reason} showReason>
                    {props => <Button {...props} type="button" variant="ghost" size="sm" onClick={onEditAll}>{t('taskView.editAllFields')}</Button>}
                </DisabledControl>
            </div>
        </div>
    );
};

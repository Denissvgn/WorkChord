import { useAdminAccess } from '../hooks/useAdminAccess';
import { AdminLockedSurface } from '../components/admin/AdminLockedSurface';
import { planningInputService } from '../services/planningInputService';
import type { Iteration } from '../types/iteration';
import { useState, useMemo, useCallback, useRef, useId } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { NextStepEmptyState } from '../features/firstRun/NextStepEmptyState';
import { firstRunPlanHref } from '../features/firstRun/firstRunSteps';
import { useScopeLink } from '../features/scope/useScopeLink';
import { GanttChart } from '../components/gantt/GanttChart';
import { ScheduleExplanationDetails } from '../components/gantt/ScheduleExplanationDetails';
import { TaskEditDrawer } from '../components/gantt/TaskEditDrawer';
import { iterationService } from '../services/iterationService';
import { ganttService } from '../services/ganttService';
import { taskService } from '../services/taskService';
import { Button } from '../components/common/Button';
import { ConfirmDialog } from '../components/common/ConfirmDialog';
import { Modal } from '../components/common/Modal';
import { FullscreenWorkspace } from '../components/common/FullscreenWorkspace';
import { AlertTriangle, Sparkles, Maximize2, Minimize2, FlaskConical, Undo2, Check, History, RefreshCw } from 'lucide-react';
import { useWorkScope } from '../features/scope/useWorkScope';
import type { ExplainScheduleResponse, GanttTask } from '../types/gantt';
import type { TaskBatchUpdateItem, TaskUpdate } from '../types/task';
import { getApiErrorMessage } from '../utils/apiError';
import clsx from 'clsx';
import { useToast } from '../components/feedback/toast';
import { snapshotService } from '../services/snapshotService';
import type { IterationSnapshot } from '../services/snapshotService';
import { getAdminAccessErrorMessage } from '../utils/adminAccess';
import { formatDateTime } from '../utils/formatDate';
import { OverflowMenu } from '../components/ui';
import type { OverflowMenuItem } from '../components/ui/OverflowMenu';
import { PlanningWorkbenchFrame } from '../components/planning/PlanningWorkbenchFrame';
import { DisabledControl } from '../components/common/DisabledControl';
import { useReadOnly } from '../features/identity/useReadOnly';

const DECISION_COUNT_LABELS = [
    { key: 'scheduled', labelKey: 'gantt.decisionCounts.scheduled' },
    { key: 'delayed', labelKey: 'gantt.decisionCounts.delayed' },
    { key: 'reordered', labelKey: 'gantt.decisionCounts.reordered' },
    { key: 'overdue', labelKey: 'gantt.decisionCounts.overdue' },
] as const;

const applySandboxChanges = (tasks: GanttTask[], changes: Record<number, Partial<GanttTask>>): GanttTask[] => {
    return tasks.map(task => {
        let updated = { ...task };
        if (changes[task.id]) {
            updated = {
                ...updated,
                ...changes[task.id],
                isSandboxModified: true,
            };
        }
        if (task.children && task.children.length > 0) {
            updated.children = applySandboxChanges(task.children, changes);
        }
        return updated;
    });
};

// Server preview tasks already carry the applied edits; re-mark edited ids so
// the chart keeps highlighting them.
const markSandboxModified = (tasks: GanttTask[], changes: Record<number, Partial<GanttTask>>): GanttTask[] => {
    return tasks.map(task => ({
        ...task,
        ...(changes[task.id] ? { isSandboxModified: true } : {}),
        children: task.children && task.children.length > 0
            ? markSandboxModified(task.children, changes)
            : task.children,
    }));
};

const GanttPage = () => {
    const scopeLink = useScopeLink();
    const queryClient = useQueryClient();
    const { hasAdminAccess } = useAdminAccess();
    const { t } = useTranslation();
    // A read-only session sees the schedule but cannot try or explain changes: both are writes on the server.
    const readOnly = useReadOnly();
    const tryChangesDescriptionId = useId();
    const toast = useToast();
    const { iteration } = useWorkScope();
    const selectedIterationId = typeof iteration === 'number' ? iteration : 0;
    const [explanation, setExplanation] = useState<{ iterationId: number; data: ExplainScheduleResponse } | null>(null);
    const [explanationError, setExplanationError] = useState<{ iterationId: number; message: string } | null>(null);
    const [isFullScreen, setIsFullScreen] = useState(false);
    const [editingExplanationTask, setEditingExplanationTask] = useState<GanttTask | null>(null);
    const [snapshotsOpen, setSnapshotsOpen] = useState(false);
    const [restoreTarget, setRestoreTarget] = useState<(IterationSnapshot & { iteration_id: number; expected_revision: number }) | null>(null);
    const [restoreError, setRestoreError] = useState<string | null>(null);
    const latestExplainIterationRef = useRef<number | null>(null);

    // Sandbox state
    const chartActionsRef = useRef<OverflowMenuItem[]>([]);
    const [chartActions, setChartActions] = useState<OverflowMenuItem[]>([]);
    const updateChartActions = useCallback((items: OverflowMenuItem[]) => {
        chartActionsRef.current = items;
        setChartActions(previous => {
            const signature = (list: OverflowMenuItem[]) => JSON.stringify(list.map(item => [item.label, item.disabled]));
            if (signature(previous) === signature(items)) return previous;
            return items.map((item, index) => ({ ...item, onSelect: () => chartActionsRef.current[index]?.onSelect() }));
        });
    }, []);
    const [sandboxMode, setSandboxMode] = useState(false);
    const [applySaveUnconfirmed, setApplySaveUnconfirmed] = useState(false);
    const [validatedDraft, setValidatedDraft] = useState<string | null>(null);
    const [sandboxChanges, setSandboxChanges] = useState<Record<number, Partial<GanttTask>>>({});

    const { data: iterations, isLoading: iterationsLoading, isError: iterationsError, refetch: refetchIterations } = useQuery({
        queryKey: ['iterations'],
        queryFn: iterationService.getAll,
    });

    const { data: ganttTasks, isLoading: isGanttLoading, isError: ganttError, error: ganttQueryError, refetch: refetchGantt } = useQuery({
        queryKey: ['gantt', selectedIterationId],
        queryFn: () => ganttService.getChart(selectedIterationId),
        enabled: selectedIterationId > 0,
    });

    const snapshotsQuery = useQuery({
        queryKey: ['snapshots', selectedIterationId],
        queryFn: () => snapshotService.list(selectedIterationId),
        enabled: snapshotsOpen && selectedIterationId > 0,
    });

    const observeRestore = async (snapshot: IterationSnapshot) => {
        try {
            const observed = await planningInputService.readInitial<Iteration>('iteration', selectedIterationId);
            setRestoreError(null); setRestoreTarget({ ...snapshot, iteration_id: selectedIterationId, expected_revision: observed.expected_revisions[selectedIterationId] });
        } catch (cause) { setRestoreError(getApiErrorMessage(cause, t('snapshots.restoreFailed'))); }
    };

    const restoreMutation = useMutation({
        mutationFn: (snapshot: IterationSnapshot & { iteration_id: number; expected_revision: number }) => snapshotService.restore(snapshot.iteration_id, snapshot.filename, snapshot.expected_revision),
        onSuccess: async response => {
            await Promise.all([
                queryClient.invalidateQueries({ queryKey: ['snapshots', selectedIterationId] }),
                queryClient.invalidateQueries({ queryKey: ['tasks', selectedIterationId] }),
                queryClient.invalidateQueries({ queryKey: ['team', selectedIterationId] }),
                queryClient.invalidateQueries({ queryKey: ['gantt', selectedIterationId] }),
                queryClient.invalidateQueries({ queryKey: ['workload'] }),
                queryClient.invalidateQueries({ queryKey: ['projectTasks'] }),
                queryClient.invalidateQueries({ queryKey: ['projectSummary'] }),
                queryClient.invalidateQueries({ queryKey: ['projects'] }),
            ]);
            setRestoreTarget(null);
            setRestoreError(null);
            toast.success(t('snapshots.restoreSuccess', { snapshot: response.pre_restore_snapshot }));
        },
        onError: error => {
            setRestoreError(getAdminAccessErrorMessage(error, {
                missingOrInvalid: t('settings.adminAccessMissingOrInvalid'),
                backendNotConfigured: t('settings.adminAccessBackendNotConfigured'),
                fallback: t('snapshots.restoreFailed'),
            }));
        },
    });

    const currentIteration = iterations?.find(i => i.id === selectedIterationId);

    const originalTaskLookup = useMemo(() => {
        const lookup = new Map<number, GanttTask>();
        const visit = (task: GanttTask) => {
            lookup.set(task.id, task);
            task.children?.forEach(visit);
        };
        ganttTasks?.tasks?.forEach(visit);
        return lookup;
    }, [ganttTasks]);

    const sandboxChangeCount = Object.keys(sandboxChanges).length;

    // The exact payload a later "Apply changes" batch-update would send;
    // shared with the preview so the dry-run exercises the same contract.
    const buildBatchTasks = useCallback((): TaskBatchUpdateItem[] => {
        return Object.entries(sandboxChanges).map(([taskIdStr, changes]) => {
            const taskId = Number(taskIdStr);
            const originalTask = originalTaskLookup.get(taskId);
            const updatePayload: TaskUpdate = changes.sandbox_update ?? {
                title: changes.title !== undefined ? changes.title : originalTask?.title,
                description: changes.description !== undefined ? changes.description : originalTask?.description,
                project_id: changes.project_id !== undefined ? changes.project_id : originalTask?.project_id,
                priority: changes.priority !== undefined ? Number(changes.priority) : originalTask?.priority,
                effort_days: changes.effort_days !== undefined ? changes.effort_days === null ? null : Number(changes.effort_days) : originalTask?.effort_days,
                effort_hours: changes.effort_hours !== undefined ? changes.effort_hours === null ? null : Number(changes.effort_hours) : originalTask?.effort_hours,
                assignee_id: changes.assignee !== undefined ? (changes.assignee ? Number(changes.assignee.id) : null) : originalTask?.assignee?.id,
                milestone_id: changes.milestone_id !== undefined ? (changes.milestone_id ? Number(changes.milestone_id) : null) : originalTask?.milestone_id,
                is_optional: changes.is_optional !== undefined ? changes.is_optional : originalTask?.is_optional,
                is_deferred: changes.is_deferred !== undefined ? changes.is_deferred : originalTask?.is_deferred,
                tags: changes.tags !== undefined ? changes.tags : originalTask?.tags,
                depends_on: changes.dependencies !== undefined ? changes.dependencies : originalTask?.dependencies,
                min_start_date: changes.min_start_date !== undefined ? (changes.min_start_date || null) : originalTask?.min_start_date,
                max_end_date: changes.max_end_date !== undefined ? (changes.max_end_date || null) : originalTask?.max_end_date,
            };
            if (changes.status) {
                updatePayload.status = changes.status;
            }
            return {
                task_id: taskId,
                expected_version: updatePayload.expected_version ?? changes.version ?? originalTask?.version,
                update: updatePayload,
                status_reason: changes.status ? t('gantt.sandboxStatusReason') : undefined,
            };
        });
    }, [sandboxChanges, originalTaskLookup, t]);

    // Dry-run the sandbox edits through the real backend scheduler so the
    // preview always matches what applying them would produce.
    const schedulePreviewQuery = useQuery({
        queryKey: ['gantt-schedule-preview', selectedIterationId, sandboxChanges, ganttTasks?.iteration.revision],
        queryFn: () => ganttService.previewSchedule(selectedIterationId, buildBatchTasks(), ganttTasks?.iteration.revision),
        enabled: false,
        staleTime: Infinity,
        retry: false,
    });
    const draftKey = JSON.stringify([selectedIterationId, ganttTasks?.iteration.revision, sandboxChanges]);
    const canApplySandboxChanges = validatedDraft === draftKey && !applySaveUnconfirmed && sandboxChangeCount > 0
        && schedulePreviewQuery.isSuccess
        && !schedulePreviewQuery.isFetching;

    const { sandboxedTasks, currentSimulationError } = useMemo(() => {
        if (!ganttTasks?.tasks) return { sandboxedTasks: [] as GanttTask[], currentSimulationError: null as string | null };
        if (!sandboxMode || sandboxChangeCount === 0) {
            return { sandboxedTasks: ganttTasks.tasks, currentSimulationError: null };
        }
        if (validatedDraft === draftKey && schedulePreviewQuery.data) {
            return {
                sandboxedTasks: markSandboxModified(schedulePreviewQuery.data.tasks, sandboxChanges),
                currentSimulationError: null,
            };
        }
        // Preview pending or failed: show local edits without projected dates.
        const tasksWithChanges = applySandboxChanges(ganttTasks.tasks, sandboxChanges);
        const errMsg = schedulePreviewQuery.isError
            ? getApiErrorMessage(schedulePreviewQuery.error, t('gantt.simulationWarning'))
            : null;
        return { sandboxedTasks: tasksWithChanges, currentSimulationError: errMsg };
    }, [
        ganttTasks,
        sandboxMode,
        sandboxChanges,
        sandboxChangeCount,
        schedulePreviewQuery.data,
        validatedDraft,
        draftKey,
        schedulePreviewQuery.isError,
        schedulePreviewQuery.error,
        t,
    ]);

    const taskLookup = useMemo(() => {
        const lookup = new Map<number, GanttTask>();
        const visit = (task: GanttTask) => {
            lookup.set(task.id, task);
            task.children?.forEach(visit);
        };
        sandboxedTasks.forEach(visit);
        return lookup;
    }, [sandboxedTasks]);

    const canExplainSchedule = selectedIterationId > 0 && Boolean(currentIteration);
    const visibleExplanation = explanation?.iterationId === selectedIterationId ? explanation.data : null;
    const visibleExplanationError = explanationError?.iterationId === selectedIterationId ? explanationError.message : null;
    const visibleEditingTask = editingExplanationTask ? taskLookup.get(editingExplanationTask.id) || null : null;

    const handleSaveSandbox = (taskId: number, changes: Partial<GanttTask>) => {
        setValidatedDraft(null);
        setSandboxChanges(prev => ({
            ...prev,
            [taskId]: {
                ...prev[taskId],
                ...changes,
            }
        }));
    };

    const applySandboxMutation = useMutation({
        mutationFn: async () => {
            await taskService.batchUpdate(selectedIterationId, { tasks: buildBatchTasks(), expected_revision: schedulePreviewQuery.data?.input_revision, expected_planning_revision: schedulePreviewQuery.data?.input_planning_revision });
        },
        onSuccess: () => {
            queryClient.invalidateQueries({ queryKey: ['gantt', selectedIterationId] });
            queryClient.invalidateQueries({ queryKey: ['tasks', selectedIterationId] });
            queryClient.invalidateQueries({ queryKey: ['projectTasks'] });
            queryClient.invalidateQueries({ queryKey: ['projectSummary'] });
            queryClient.invalidateQueries({ queryKey: ['projects'] });
            setSandboxChanges({});
            setSandboxMode(false);
            toast.success(t('feedback.ganttApplySuccess'));
        },
        onError: (err: unknown) => {
            setApplySaveUnconfirmed(true);
            toast.error(getApiErrorMessage(err, t('feedback.ganttApplyFailed')));
        }
    });

    const explainMutation = useMutation({
        mutationFn: (iterationId: number) => ganttService.explainSchedule(iterationId),
        onMutate: (iterationId) => {
            latestExplainIterationRef.current = iterationId;
            setExplanation(null);
            setExplanationError(null);
        },
        onSuccess: (data, iterationId) => {
            if (latestExplainIterationRef.current !== iterationId) return;
            setExplanation({ iterationId, data });
            setExplanationError(null);
        },
        onError: (error: unknown, iterationId) => {
            if (latestExplainIterationRef.current !== iterationId) return;
            setExplanation(null);
            setExplanationError({
                iterationId,
                message: getApiErrorMessage(error, t('gantt.explanationFailed')),
            });
        },
    });

    const decisionCounts = DECISION_COUNT_LABELS.map(({ key, labelKey }) => ({
        key,
        label: t(labelKey),
        count: visibleExplanation?.decisions.filter(decision => decision.decision_type === key).length ?? 0,
    }));
    const hasExplanationDetails = Boolean(
        visibleExplanation && (
            visibleExplanation.decisions.length > 0 ||
            visibleExplanation.workload_analysis.issues.length > 0
        )
    );

    // Choosing another iteration in the scope bar leaves the explanation and the sandbox of the last one.
    const [shownIterationId, setShownIterationId] = useState(selectedIterationId);
    if (shownIterationId !== selectedIterationId) {
        setShownIterationId(selectedIterationId);
        setExplanation(null);
        setExplanationError(null);
        setEditingExplanationTask(null);
        setSandboxChanges({});
        setSandboxMode(false);
    }

    if (iterationsLoading) {
        return (
            <PlanningWorkbenchFrame
                title={t('gantt.title')}
                description={t('gantt.description')}
            >
                <div className="banner muted" role="status">{t('queryFeedback.loading')}</div>
            </PlanningWorkbenchFrame>
        );
    }
    if (iterationsError) {
        return (
            <PlanningWorkbenchFrame
                title={t('gantt.title')}
                description={t('gantt.description')}
            >
                <div role="alert" className="banner warn">
                    <p>{t('queryFeedback.fallback')}</p>
                    <Button variant="secondary" onClick={() => void refetchIterations()}>
                        {t('queryFeedback.retry')}
                    </Button>
                </div>
            </PlanningWorkbenchFrame>
        );
    }
    if (!iterations || iterations.length === 0) {
        return (
            <PlanningWorkbenchFrame
                title={t('gantt.title')}
                description={t('gantt.description')}
            >
                <NextStepEmptyState
                    title={t('emptyStates.gantt.title')}
                    description={t('emptyStates.gantt.body')}
                    fallback={{ label: t('firstRun.steps.iteration.title'), to: scopeLink(firstRunPlanHref('iteration')) }}
                />
            </PlanningWorkbenchFrame>
        );
    }

    return (
        <FullscreenWorkspace
            open={isFullScreen}
            onClose={() => setIsFullScreen(false)}
            ariaLabel={t('gantt.fullScreenLabel')}
            className="contents"
            fullscreenClassName="bg-surface-muted"
        >
        <PlanningWorkbenchFrame
            variant="workbench"
            className="gantt-planning-workbench"
            canvasClassName="gantt-planning-canvas"
            title={(
                <span className="planning-workbench-title-row">
                    <span>{t('gantt.title')}</span>
                    {sandboxMode && (
                        <span className="pill warn">
                            <span className="pdot" />
                            {t('gantt.sandboxActive')}
                        </span>
                    )}
                </span>
            )}
            description={t('gantt.description')}
            primaryAction={(
                <DisabledControl reason={sandboxMode ? null : readOnly.reason} disabled={applySaveUnconfirmed} showReason className="items-end">
                    {({ 'aria-describedby': reasonId, ...props }) => (
                        <Button
                            {...props}
                            variant={sandboxMode ? 'secondary' : 'primary'}
                            onClick={() => {
                                if (sandboxMode) { setSandboxChanges({}); setValidatedDraft(null); setApplySaveUnconfirmed(false); void refetchGantt(); }
                                setSandboxMode(!sandboxMode);
                            }}
                            aria-label={sandboxMode ? t('gantt.exitSandbox') : t('gantt.sandboxMode')}
                            aria-describedby={clsx(tryChangesDescriptionId, reasonId)}
                        >
                            <FlaskConical aria-hidden="true" className="h-4 w-4" />
                            {sandboxMode ? t('gantt.exitSandbox') : t('gantt.sandboxMode')}
                            <span id={tryChangesDescriptionId} className="sr-only">{t('gantt.sandboxTooltip')}</span>
                        </Button>
                    )}
                </DisabledControl>
            )}
            overflowAction={<OverflowMenu alwaysMenu items={[
                { label: t('gantt.explainSchedule'), icon: <Sparkles className="h-4 w-4" />, onSelect: () => explainMutation.mutate(selectedIterationId), disabled: !canExplainSchedule || sandboxMode || explainMutation.isPending, disabledReason: readOnly.reason },
                { label: t('snapshots.open'), icon: <History className="h-4 w-4" />, onSelect: () => setSnapshotsOpen(true), disabled: selectedIterationId <= 0 },
                { label: t(isFullScreen ? 'actions.exitFullScreen' : 'actions.enterFullScreen'), icon: isFullScreen ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />, onSelect: () => setIsFullScreen(value => !value) },
                ...chartActions,
            ]} />}
            state={(sandboxMode || currentSimulationError || visibleExplanationError || visibleExplanation) ? (
                <>
            {sandboxMode && (
                <div className="bg-feedback-warning-muted border border-feedback-warning-border rounded-lg p-4 animate-in fade-in slide-in-from-top-2 shrink-0 shadow-xs flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                    <div className="flex items-start gap-3">
                        <div className="p-2 bg-feedback-warning-muted-hover text-feedback-warning-foreground rounded-lg shrink-0">
                            <FlaskConical className="w-5 h-5 animate-pulse text-feedback-warning-foreground" />
                        </div>
                        <div>
                            <h3 className="font-semibold text-feedback-warning-foreground font-sans">{t('gantt.sandboxActive')}</h3>
                            <p className="mt-0.5 text-sm text-feedback-warning-foreground font-sans">
                                {t('gantt.sandboxBody')}
                                {Object.keys(sandboxChanges).length > 0 ? (
                                    <span className="font-bold ml-1 text-feedback-warning-foreground">
                                        {t('gantt.pendingModifications', { count: Object.keys(sandboxChanges).length })}
                                    </span>
                                ) : ` ${t('gantt.noEditsYet')}`}
                            </p>
                            {sandboxChangeCount > 0 && schedulePreviewQuery.isFetching && (
                                <p className="mt-1 text-xs text-feedback-warning-foreground" role="status">
                                    {t('gantt.simulationPending')}
                                </p>
                            )}
                        </div>
                    </div>
                    <div className="planning-workbench-state-actions self-end sm:self-center">
                        <Button variant="secondary" onClick={() => { void schedulePreviewQuery.refetch().then(result => { if (result.isSuccess) setValidatedDraft(draftKey); }); }} disabled={sandboxChangeCount === 0 || schedulePreviewQuery.isFetching || applySaveUnconfirmed} isLoading={schedulePreviewQuery.isFetching}>
                            {t('gantt.previewResult')}
                        </Button>
                        <Button
                            variant="secondary"
                            onClick={() => {
                                setSandboxChanges({});
                                setValidatedDraft(null);
                                if (applySaveUnconfirmed) { setApplySaveUnconfirmed(false); void refetchGantt(); }
                            }}
                            disabled={Object.keys(sandboxChanges).length === 0 || applySaveUnconfirmed}
                        >
                            <Undo2 className="w-4 h-4 mr-2" /> {t('gantt.discardEdits')}
                        </Button>
                        <Button
                            variant="secondary"
                            onClick={() => {
                                if (canApplySandboxChanges) applySandboxMutation.mutate();
                            }}
                            isLoading={applySandboxMutation.isPending}
                            disabled={!canApplySandboxChanges}
                            title={sandboxChangeCount > 0 && !canApplySandboxChanges ? t('gantt.applyPreviewRequired') : undefined}
                        >
                            <Check className="w-4 h-4 mr-2" /> {sandboxChangeCount > 0 ? t('gantt.applyChangesCount', { count: sandboxChangeCount }) : t('gantt.applyChanges')}
                        </Button>
                    </div>
                </div>
            )}

            {sandboxMode && applySaveUnconfirmed && (
                <div role="alert" className="rounded-lg border border-feedback-danger-border bg-feedback-danger-muted p-4">
                    <h3>{t('gantt.scheduleSaveUnconfirmedTitle')}</h3>
                    <p>{t('gantt.scheduleSaveUnconfirmedBody')}</p>
                    <Button variant="secondary" onClick={() => { void refetchGantt().then(result => { if (result.isSuccess) { setSandboxChanges({}); setValidatedDraft(null); setApplySaveUnconfirmed(false); } }); }}>
                        {t('gantt.refreshSavedSchedule')}
                    </Button>
                </div>
            )}

            {sandboxMode && currentSimulationError && (
                <div className="bg-feedback-danger-muted border border-feedback-danger-border rounded-lg p-4 animate-in fade-in slide-in-from-top-2 shrink-0" role="alert">
                    <div className="flex items-start gap-3">
                        <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-feedback-danger-foreground" aria-hidden="true" />
                        <div className="min-w-0">
                            <h3 className="font-semibold text-feedback-danger-foreground font-sans">{t('gantt.simulationWarning')}</h3>
                            <p className="mt-0.5 text-sm text-feedback-danger-foreground font-sans">{currentSimulationError}</p>
                            <p className="mt-2 text-sm text-feedback-danger-foreground font-sans">{t('gantt.simulationFailedDescription')}</p>
                            <div className="mt-3 flex flex-wrap gap-2">
                                <Button
                                    type="button"
                                    size="sm"
                                    variant="secondary"
                                    onClick={() => { void schedulePreviewQuery.refetch().then(result => { if (result.isSuccess) setValidatedDraft(draftKey); }); }}
                                    isLoading={schedulePreviewQuery.isFetching}
                                >
                                    <RefreshCw className="mr-2 h-4 w-4" aria-hidden="true" />
                                    {t('gantt.retrySimulation')}
                                </Button>
                                <Button
                                    type="button"
                                    size="sm"
                                    variant="ghost"
                                    onClick={() => setSandboxChanges({})}
                                >
                                    <Undo2 className="mr-2 h-4 w-4" aria-hidden="true" />
                                    {t('gantt.discardEdits')}
                                </Button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {visibleExplanationError && (
                <div className="bg-feedback-danger-muted border border-feedback-danger-border rounded-lg p-4 animate-in fade-in slide-in-from-top-2 shrink-0" role="alert">
                    <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
                        <div className="min-w-0">
                            <h3 className="font-semibold text-feedback-danger-foreground">{t('gantt.explanationFailed')}</h3>
                            <p className="mt-1 text-sm text-feedback-danger-foreground">{visibleExplanationError}</p>
                            <p className="mt-2 text-sm text-feedback-danger-foreground">{t('gantt.explanationUnavailableDescription')}</p>
                        </div>
                        <div className="flex shrink-0 flex-wrap gap-2">
                            <Button
                                type="button"
                                size="sm"
                                variant="secondary"
                                onClick={() => explainMutation.mutate(selectedIterationId)}
                                isLoading={explainMutation.isPending}
                            >
                                <RefreshCw className="mr-2 h-4 w-4" aria-hidden="true" />
                                {t('gantt.retryExplanation')}
                            </Button>
                            <Button
                                type="button"
                                size="sm"
                                variant="ghost"
                                onClick={() => setExplanationError(null)}
                            >
                                {t('gantt.continueWithoutExplanation')}
                            </Button>
                        </div>
                    </div>
                </div>
            )}

            {visibleExplanation && sandboxMode && (
                <div className="bg-feedback-purple-muted border border-feedback-purple-border rounded-lg p-4 animate-in fade-in shrink-0 text-sm text-feedback-purple-foreground">
                    {t('gantt.aiDisabledInSandbox')}
                </div>
            )}

            {visibleExplanation && !sandboxMode && (
                <div className="bg-feedback-purple-muted border border-feedback-purple-border rounded-lg p-4 animate-in fade-in slide-in-from-top-2 shrink-0">
                    <div className="flex justify-between items-start mb-2">
                        <h3 className="font-semibold text-feedback-purple-foreground flex items-center gap-2">
                            <Sparkles className="w-4 h-4" /> {t('gantt.aiExplanation')}
                        </h3>
                        <Button onClick={() => setExplanation(null)} className="text-feedback-purple-foreground hover:underline" variant="plain">{t('actions.close')}</Button>
                    </div>
                    <div className="space-y-3 text-sm text-feedback-purple-foreground">
                        <p className="leading-relaxed text-feedback-purple-foreground">{visibleExplanation.summary}</p>

                        <div className="flex flex-wrap items-center gap-2">
                            {(visibleExplanation.provider || visibleExplanation.model) && (
                                <span className="rounded-full bg-surface-card/80 px-2.5 py-1 text-xs text-feedback-purple-foreground ring-1 ring-feedback-purple-border">
                                    {visibleExplanation.provider || t('gantt.providerFallback')} / {visibleExplanation.model || t('gantt.modelFallback')}
                                </span>
                            )}
                            {visibleExplanation.language && (
                                <span className="rounded-full bg-surface-card/80 px-2.5 py-1 text-xs text-feedback-purple-foreground ring-1 ring-feedback-purple-border">
                                    {t('gantt.language')}: {visibleExplanation.language.toUpperCase()}
                                </span>
                            )}
                            {visibleExplanation.is_fallback && (
                                <span className="rounded-full bg-feedback-warning-muted-hover px-2.5 py-1 text-xs font-medium text-feedback-warning-foreground">
                                    {t('gantt.fallback')}
                                </span>
                            )}
                            {visibleExplanation.is_truncated && (
                                <span className="rounded-full bg-feedback-danger-muted-hover px-2.5 py-1 text-xs font-medium text-feedback-danger-foreground">
                                    {t('gantt.truncated')}
                                </span>
                            )}
                            <span className={clsx(
                                'rounded-full px-2.5 py-1 text-xs font-medium',
                                visibleExplanation.workload_analysis.balanced
                                    ? 'bg-feedback-success-muted-hover text-feedback-success-foreground'
                                    : 'bg-feedback-warning-muted-hover text-feedback-warning-foreground'
                            )}>
                                {visibleExplanation.workload_analysis.balanced ? t('gantt.workloadBalanced') : t('gantt.workloadNeedsReview')}
                            </span>
                            {decisionCounts.map(item => (
                                <span key={item.key} className="rounded-full bg-surface-card/80 px-2.5 py-1 text-xs text-feedback-purple-foreground ring-1 ring-feedback-purple-border">
                                    {item.label}: {item.count}
                                </span>
                            ))}
                        </div>

                        {(visibleExplanation.warnings?.length ?? 0) > 0 && (
                            <div className="rounded-md border border-feedback-warning-border bg-feedback-warning-muted px-3 py-2 text-xs text-feedback-warning-foreground">
                                {visibleExplanation.warnings?.map(warning => (
                                    <div key={warning}>{warning}</div>
                                ))}
                            </div>
                        )}

                        {visibleExplanation.workload_analysis.issues.length > 0 && (
                            <div>
                                <h4 className="mb-1 font-medium text-feedback-purple-foreground">{t('gantt.workloadWarnings')}</h4>
                                <ul className="list-disc space-y-1 pl-5 text-feedback-purple-foreground">
                                    {visibleExplanation.workload_analysis.issues.map((issue, index) => (
                                        <li key={`${issue}-${index}`}>{issue}</li>
                                    ))}
                                </ul>
                            </div>
                        )}

                        {!hasExplanationDetails && (
                            <p className="text-feedback-purple-foreground">{t('gantt.noExplanationDetails')}</p>
                        )}

                        <ScheduleExplanationDetails
                            decisions={visibleExplanation.decisions}
                            taskLookup={taskLookup}
                            memberVacations={ganttTasks?.member_vacations || {}}
                            workloadBalanced={visibleExplanation.workload_analysis.balanced}
                            workloadIssues={visibleExplanation.workload_analysis.issues}
                            onOpenTask={setEditingExplanationTask}
                        />
                    </div>
                </div>
            )}
                </>
            ) : undefined}
        >

            {ganttError ? (
                <div role="alert" className="rounded-md border border-feedback-danger-border bg-feedback-danger-muted p-4 text-feedback-danger-foreground">
                    <p>{getApiErrorMessage(ganttQueryError, t('queryFeedback.fallback'))}</p>
                    <Button className="mt-3" variant="secondary" onClick={() => void refetchGantt()}>{t('queryFeedback.retry')}</Button>
                </div>
            ) : isGanttLoading ? (
                <div className="flex-1 bg-surface-card rounded-lg shadow-sm overflow-hidden animate-pulse">
                    {/* Toolbar skeleton */}
                    <div className="flex justify-between items-center p-4 border-b border-border">
                        <div className="h-6 w-40 bg-surface-hover rounded" />
                        <div className="flex gap-2">
                            <div className="h-9 w-32 bg-surface-hover rounded" />
                            <div className="h-9 w-24 bg-surface-hover rounded" />
                            <div className="h-9 w-36 bg-surface-hover rounded" />
                        </div>
                    </div>
                    {/* Chart skeleton */}
                    <div className="p-4 space-y-1">
                        {/* Header row */}
                        <div className="flex gap-px mb-2">
                            <div className="w-72 h-10 bg-surface-subtle rounded" />
                            <div className="flex-1 h-10 bg-surface-muted rounded" />
                        </div>
                        {/* Task rows */}
                        {[...Array(10)].map((_, i) => (
                            <div key={i} className="flex gap-px">
                                <div className="w-72 h-12 bg-surface-subtle rounded" />
                                <div className="flex-1 h-12 bg-surface-muted rounded relative overflow-hidden">
                                    <div
                                        className="absolute h-6 top-3 bg-surface-hover rounded"
                                        style={{
                                            left: `${10 + i * 5}%`,
                                            width: `${20 + (i % 3) * 10}%`
                                        }}
                                    />
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            ) : selectedIterationId > 0 && currentIteration && ganttTasks ? (
                <div className="flex-1 min-h-0 overflow-hidden rounded-lg shadow-sm ring-1 ring-overlay/5">
                    <GanttChart
                        hoursPerDay={currentIteration.nominal_day_hours ?? 8}
                        iterationRevision={ganttTasks?.iteration.revision}
                        iterationId={selectedIterationId}
                        startDate={currentIteration.start_date}
                        endDate={currentIteration.end_date}
                        tasks={sandboxedTasks}
                        weekends={ganttTasks.weekends || []}
                        holidays={ganttTasks.holidays || []}
                        memberVacations={ganttTasks.member_vacations || {}}
                        sandboxMode={sandboxMode}
                        onChartActionsChange={updateChartActions}
                        onSaveSandbox={handleSaveSandbox}
                    />
                </div>
            ) : (
                <div className="text-center py-12 text-content-tertiary bg-surface-muted rounded-lg">
                    {t('surfaces.ganttPage.selectAnIterationToViewTheGanttChart')}
                </div>
            )}

            <Modal open={snapshotsOpen} title={t('snapshots.title')} closeLabel={t('actions.close')} onClose={() => { if (!restoreMutation.isPending) setSnapshotsOpen(false); }} closeDisabled={restoreMutation.isPending}>
                {snapshotsQuery.isLoading && <p className="text-content-secondary">{t('snapshots.loading')}</p>}
                {snapshotsQuery.isError && (
                    <div role="alert" className="rounded-md border border-feedback-danger-border bg-feedback-danger-muted p-4 text-feedback-danger-foreground">
                        <p>{getApiErrorMessage(snapshotsQuery.error, t('snapshots.listFailed'))}</p>
                        <Button className="mt-3" variant="secondary" onClick={() => void snapshotsQuery.refetch()}>{t('queryFeedback.retry')}</Button>
                    </div>
                )}
                {snapshotsQuery.isSuccess && snapshotsQuery.data.length === 0 && <p className="text-content-secondary">{t('snapshots.empty')}</p>}
                {snapshotsQuery.data && snapshotsQuery.data.length > 0 && (
                    <ul className="space-y-3">
                        {snapshotsQuery.data.map(snapshot => (
                            <li key={snapshot.filename} className="flex items-center justify-between gap-4 rounded-md border border-border p-3">
                                <div className="min-w-0">
                                    <p className="truncate font-medium text-content-primary">{snapshot.filename}</p>
                                    <p className="text-sm text-content-secondary">{snapshot.created_at ? t('snapshots.created', { date: formatDateTime(snapshot.created_at) }) : t('common.unknown')}</p>
                                    <p className="text-sm text-content-secondary">{t('snapshots.reason', { reason: snapshot.reason })}</p>
                                </div>
                                <DisabledControl reason={readOnly.reason} disabled={!hasAdminAccess} className="shrink-0">
                                    {props => <Button {...props} variant="danger" onClick={() => void observeRestore(snapshot)}>{t('snapshots.restore')}</Button>}
                                </DisabledControl>
                            </li>
                        ))}
                    </ul>
                )}
                {!hasAdminAccess && <AdminLockedSurface surface="snapshots" compact className="mt-4" />}
            </Modal>

            <ConfirmDialog
                open={restoreTarget !== null}
                title={t('snapshots.restoreTitle')}
                description={<>{t('snapshots.restoreBody')}{restoreError && <span role="alert" className="mt-2 block text-feedback-danger-foreground">{restoreError}<Button type="button" variant="secondary" disabled={restoreMutation.isPending} onClick={() => { if (restoreTarget) void observeRestore(restoreTarget); }}>{t('planningInput.reviewAgain')}</Button></span>}</>}
                confirmLabel={t('snapshots.restore')}
                cancelLabel={t('actions.cancel')}
                closeLabel={t('actions.close')}
                pending={restoreMutation.isPending}
                onCancel={() => { setRestoreTarget(null); setRestoreError(null); }}
                onConfirm={() => { if (restoreTarget && restoreTarget.iteration_id === selectedIterationId && hasAdminAccess) restoreMutation.mutate(restoreTarget); }}
            />

            <TaskEditDrawer
                task={visibleEditingTask}
                iterationId={selectedIterationId}
                isOpen={!!visibleEditingTask}
                onClose={() => setEditingExplanationTask(null)}
                sandboxMode={sandboxMode}
                onSaveSandbox={handleSaveSandbox}
            />
        </PlanningWorkbenchFrame>
        </FullscreenWorkspace>
    );
};

export default GanttPage;

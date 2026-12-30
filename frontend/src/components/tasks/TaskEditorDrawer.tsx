import { useId, useMemo, useState } from 'react';
import type { ReactNode, RefObject } from 'react';
import { Loader2 } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { parseScope } from '../../navigation/scopeParams';
import { usePageAddress } from '../../navigation/useCurrentAddress';
import { useTranslation } from 'react-i18next';
import { readTaskEditorSnapshot, keepNewestTaskSnapshot } from './taskEditorSnapshot';
import type { Task, TaskUpdate } from '../../types/task';
import { Button } from '../common/Button';
import { DraftDismissalDialog } from './DraftDismissalDialog';
import { useDraftDismissal } from './useDraftDismissal';
import { SlideOverDrawer } from '../ui/SlideOverDrawer';
import { TaskContextSummary } from './TaskContextSummary';
import { TaskForm } from './TaskForm';
import { TASK_PART_PARAM, TaskReadView } from './TaskReadView';
import { useTaskViewSession } from './taskViewSession';
import { useIdentity } from '../../features/identity/identityContext';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { useScopeLink } from '../../features/scope/useScopeLink';
import { TASK_FIELD_PARAM } from './taskStateChip';

type DrawerCopy = ReactNode | ((task: Task | null) => ReactNode);

const resolveDrawerCopy = (copy: DrawerCopy | undefined, task: Task | null) => (
    typeof copy === 'function' ? copy(task) : copy
);

export const TaskEditorDrawer = ({
    taskId,
    iterationId,
    open,
    onClose,
    mode = 'direct',
    prepareTask,
    onSaveSandbox,
    title,
    subtitle,
    icon,
    beforeForm,
    className,
    restoreFocusRef,
}: {
    taskId: number | null;
    iterationId?: number;
    open: boolean;
    onClose: () => void;
    mode?: 'direct' | 'sandbox';
    prepareTask?: (task: Task) => Task;
    onSaveSandbox?: (update: TaskUpdate) => void;
    title?: DrawerCopy;
    subtitle?: DrawerCopy;
    icon?: ReactNode;
    beforeForm?: DrawerCopy;
    className?: string;
    restoreFocusRef?: RefObject<HTMLElement | null>;
}) => {
    if (!open || taskId === null) return null;

    return (
        <TaskEditorDrawerContent
            key={`${taskId}:${mode}`}
            taskId={taskId}
            iterationId={iterationId}
            onClose={onClose}
            mode={mode}
            prepareTask={prepareTask}
            onSaveSandbox={onSaveSandbox}
            title={title}
            subtitle={subtitle}
            icon={icon}
            beforeForm={beforeForm}
            className={className}
            restoreFocusRef={restoreFocusRef}
        />
    );
};

const TaskEditorDrawerContent = ({
    taskId,
    iterationId,
    onClose,
    mode,
    prepareTask,
    onSaveSandbox,
    title,
    subtitle,
    icon,
    beforeForm,
    className,
    restoreFocusRef,
}: {
    taskId: number;
    iterationId?: number;
    onClose: () => void;
    mode: 'direct' | 'sandbox';
    prepareTask?: (task: Task) => Task;
    onSaveSandbox?: (update: TaskUpdate) => void;
    title?: DrawerCopy;
    subtitle?: DrawerCopy;
    icon?: ReactNode;
    beforeForm?: DrawerCopy;
    className?: string;
    restoreFocusRef?: RefObject<HTMLElement | null>;
}) => {
    const { t } = useTranslation();
    const scopeLink = useScopeLink();
    const guard = useDraftDismissal(onClose);
    const navigate = useNavigate();
    const [params] = useSearchParams();
    const page = usePageAddress();
    const openingId = useId();
    const [openingSnapshot, setOpeningSnapshot] = useState<Task | null>(null);
    // The drawer renders a spinner, inline retry, and withholds the editor until a task exists.
    const {
        isLoading,
        isError,
        refetch,
        // feedback-policy: query loading,error,retry,empty
    } = useQuery({
        // A reopened form must initialize from its own current read, even before old cache GC runs.
        queryKey: ['taskEditor', taskId, openingId],
        gcTime: 0,
        staleTime: 0,
        queryFn: async ({ signal }) => {
            const snapshot = await readTaskEditorSnapshot(taskId, signal);
            if (!signal.aborted) setOpeningSnapshot(previous => previous ?? snapshot);
            return snapshot;
        },
        structuralSharing: keepNewestTaskSnapshot,
    });
    const editorTask = useMemo(
        () => openingSnapshot && !isError ? prepareTask?.(openingSnapshot) ?? openingSnapshot : null,
        [openingSnapshot, prepareTask, isError],
    );
    const resolvedIterationId = iterationId ?? editorTask?.iteration_id ?? null;
    // Direct mode opens read-first; "Edit all fields" switches to the full form.
    // A link that names a field (such as a readiness reason) opens the full form at that field. A read-only
    // session never gets a writable form: it stays on the read view, whose edit actions are off with the reason.
    const readOnly = useReadOnly().readOnly;
    const requestedField = params.get(TASK_FIELD_PARAM);
    const focusField = (['labels', 'brief', 'effort'] as const).find(field => field === requestedField);
    const [editAll, setEditAll] = useState(mode === 'sandbox' || (focusField !== undefined && !readOnly));
    const identity = useIdentity();
    const draftScope = identity?.identity?.principal?.id ?? (identity?.identity?.mode === 'trusted_local' ? 'local' : null);
    const draftKey = draftScope === null || !editorTask ? null
        : `workchord-draft:${draftScope}:direct:${resolvedIterationId}:${editorTask.project_id ?? 'none'}:${editorTask.id}`;

    const [viewSession, updateViewSession] = useTaskViewSession(draftKey);

    return (
        <SlideOverDrawer
            open
            title={resolveDrawerCopy(title, editorTask) ?? t('taskEditor.editTask')}
            subtitle={resolveDrawerCopy(subtitle, editorTask)
                ?? t('taskEditor.taskCode', { id: taskId })}
            icon={icon}
            closeLabel={t('taskEditor.close')}
            onClose={guard.requestClose}
            closeDisabled={guard.pending}
            className={className ?? 'max-w-2xl'}
            restoreFocusRef={restoreFocusRef}
        >
            <div className="flex min-h-full flex-col p-4 sm:p-6">
                {isLoading && (
                    <div className="flex flex-1 items-center justify-center gap-2 text-content-secondary">
                        <Loader2 aria-hidden="true" className="h-5 w-5 animate-spin" />
                        {t('common.loading')}
                    </div>
                )}
                {isError && (
                    <div
                        role="alert"
                        className="space-y-3 rounded-md border border-feedback-danger-border bg-feedback-danger-muted p-4 text-feedback-danger-foreground"
                    >
                        <p>{t('taskEditor.loadFailed')}</p>
                        <Button
                            type="button"
                            size="sm"
                            variant="secondary"
                            onClick={() => { void refetch(); }}
                        >
                            {t('taskEditor.retry')}
                        </Button>
                    </div>
                )}
                {resolveDrawerCopy(beforeForm, editorTask)}
                {editorTask?.detail_context && <TaskContextSummary key={`context:${editorTask.version}`} detail={editorTask.detail_context} onReload={() => guard.request(() => {
                    guard.setPending(true);
                    void refetch().then(result => { if (result.data && !result.isError) setOpeningSnapshot(result.data); })
                        .finally(() => guard.setPending(false));
                })} onNavigate={id => guard.request(() => {
                    const next = new URLSearchParams(page.read().search); next.set('task', String(id)); next.delete(TASK_FIELD_PARAM);
                    // The scope the address has now wins over the one on the screen, which can be older.
                    onClose(); navigate(scopeLink(`/tasks?${next}`, parseScope(next.toString())));
                })} />}
                {editorTask && !editAll && (
                    <TaskReadView
                        key={editorTask.version}
                        task={editorTask}
                        draftKey={draftKey}
                        session={viewSession}
                        onSession={updateViewSession}
                        onTaskUpdated={latest => setOpeningSnapshot(latest)}
                        onOpenTask={(id, part) => guard.request(() => {
                            const next = new URLSearchParams(page.read().search); next.set('task', String(id)); next.delete(TASK_FIELD_PARAM);
                            if (part) next.set(TASK_PART_PARAM, part);
                            onClose(); navigate(scopeLink(`/tasks?${next}`, parseScope(next.toString())));
                        })}
                        onEditAll={() => setEditAll(true)}
                        onDirty={guard.setDirty}
                        onPending={guard.setPending}
                        onReload={() => { void refetch().then(result => { if (result.data && !result.isError) setOpeningSnapshot(result.data); }); }}
                    />
                )}
                {editorTask && editAll && mode === 'direct' && (
                    <Button type="button" variant="ghost" size="sm" className="mb-3 self-start" onClick={() => guard.request(() => { guard.setDirty(false); setEditAll(false); })}>
                        {t('taskView.backToTask')}
                    </Button>
                )}
                {editorTask && editAll && (
                    <TaskForm
                        key={editorTask.version}
                        iterationId={resolvedIterationId}
                        initialData={editorTask}
                        focusField={focusField}
                        mode={mode}
                        onSaveSandbox={onSaveSandbox}
                        onDirtyChange={guard.setDirty}
                        onPendingChange={guard.setPending}
                        onDiscardReady={guard.onDiscardReady}
                        confirmUnsavedOnCancel={false}
                        onSuccess={guard.complete}
                        onCancel={guard.requestClose}
                    />
                )}
            </div>
            <DraftDismissalDialog guard={guard} />
        </SlideOverDrawer>
    );
};

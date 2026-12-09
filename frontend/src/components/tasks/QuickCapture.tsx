import { useId, useRef, useState, type FormEvent } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { CornerDownLeft, Plus } from 'lucide-react';
import clsx from 'clsx';
import { Button } from '../common/Button';
import { taskService } from '../../services/taskService';
import { iterationService } from '../../services/iterationService';
import { getApiErrorMessage } from '../../utils/apiError';
import { feedbackMessage, type MutationFeedbackMeta } from '../../features/mutationFeedback';
import type { Task } from '../../types/task';
import type { TriageItem } from '../../types/triage';

export type QuickCaptureTarget = { kind: 'task'; iterationId: number } | { kind: 'triage' };

/**
 * One line that captures work from a title and Enter. Tasks are created from the
 * title alone; requests open the full form, since the server needs their project,
 * labels and priority. "More fields" carries the title into the full form.
 * `listRow` draws it as the first row of a list instead of a field of its own.
 * `disabledReason` (such as a read-only session's) turns the row off and says why in place of the hint.
 */
export const QuickCapture = ({ target, onExpand, listRow = false, disabledReason }: {
    target: QuickCaptureTarget;
    onExpand: (title: string) => void;
    listRow?: boolean;
    disabledReason?: string | null;
}) => {
    const { t } = useTranslation();
    const id = useId();
    const inputRef = useRef<HTMLInputElement>(null);
    const [title, setTitle] = useState('');
    // feedback-policy: mutation pending,inline - the row is read-only while saving and keeps the title on failure.
    const capture = useMutation({
        meta: {
            success: data => target.kind === 'task'
                ? feedbackMessage(t, 'created', 'task', (data as Task).title)
                : feedbackMessage(t, 'created', 'triageItem', (data as TriageItem).title),
            undo: data => target.kind === 'task'
                ? { run: () => taskService.delete((data as Task).id, (data as Task).version, (data as Task).iteration_revision ?? undefined) }
                : undefined,
        } satisfies MutationFeedbackMeta,
        mutationFn: async (value: string): Promise<Task | TriageItem> => {
            // Requests never reach this mutation: submit hands them to the full form (see submit).
            if (target.kind !== 'task') throw new Error('Requests are filed from the full form.');
            // Read the plan right before writing so the capture is checked against its current revision.
            const iteration = await iterationService.getById(target.iterationId);
            return taskService.create(target.iterationId, { title: value, effort_days: null, depends_on: [], expected_revision: iteration.revision });
        },
        // The shared mutation listener (installWorkFreshness) refetches every active work view.
        onSuccess: () => {
            setTitle('');
            inputRef.current?.focus();
        },
    });
    const submit = (event: FormEvent) => {
        event.preventDefault();
        const value = title.trim();
        if (!value || capture.isPending || disabledReason) return;
        // A request needs its project, labels and priority, so Enter opens the full form with the title.
        if (target.kind === 'triage') {
            setTitle('');
            onExpand(value);
            return;
        }
        capture.mutate(value);
    };
    const label = t(target.kind === 'task' ? 'quickCapture.taskLabel' : 'quickCapture.triageLabel');
    return <form onSubmit={submit} className={clsx(listRow ? 'border-b border-border-subtle' : 'space-y-1')} aria-label={label}>
        {/* With a reason shown, narrow rows wrap: the field keeps the first line and the reason and button go below it. */}
        <div className={clsx('flex items-center gap-2 focus-within:ring-2 focus-within:ring-focus',
            disabledReason && 'flex-wrap gap-y-1 py-1 sm:flex-nowrap sm:py-0',
            listRow ? 'px-3 focus-within:ring-inset' : 'rounded-md border border-border bg-surface-card px-2 py-1')}>
            <Plus className="h-4 w-4 shrink-0 text-content-tertiary" aria-hidden="true" />
            <label htmlFor={`${id}-title`} className="sr-only">{label}</label>
            <input ref={inputRef} id={`${id}-title`} value={title} maxLength={500} readOnly={capture.isPending} disabled={Boolean(disabledReason)}
                onChange={event => { setTitle(event.target.value); if (capture.isError) capture.reset(); }}
                placeholder={t(target.kind === 'task' ? 'quickCapture.taskPlaceholder' : 'quickCapture.triagePlaceholder')}
                aria-describedby={`${id}-hint`}
                className={clsx('bg-transparent text-sm text-content-primary outline-hidden placeholder:text-content-tertiary disabled:cursor-not-allowed', listRow ? 'min-h-8' : 'min-h-9',
                    disabledReason ? 'min-w-32 shrink grow basis-[calc(100%-1.5rem)] sm:min-w-0 sm:basis-0' : 'min-w-0 flex-1')} />
            {disabledReason
                ? <span id={`${id}-hint`} className="min-w-0 flex-1 ps-6 text-xs text-content-secondary sm:flex-none sm:ps-0">{disabledReason}</span>
                : <span id={`${id}-hint`} className="hidden items-center gap-1 text-xs text-content-tertiary sm:inline-flex">
                    <CornerDownLeft className="h-3 w-3" aria-hidden="true" />{t('quickCapture.enterHint')}
                </span>}
            <Button type="button" variant="ghost" size="sm" disabled={capture.isPending || Boolean(disabledReason)}
                title={disabledReason ?? undefined} aria-describedby={disabledReason ? `${id}-hint` : undefined}
                onClick={() => { const value = title; setTitle(''); capture.reset(); onExpand(value.trim()); }}>
                {t('quickCapture.moreFields')}
            </Button>
        </div>
        {capture.isPending && <p role="status" className={clsx('text-xs text-content-secondary', listRow && 'px-3 pb-1')}>{t('quickCapture.saving')}</p>}
        {capture.isError && <p role="alert" className={clsx('text-sm text-feedback-danger-foreground', listRow && 'px-3 pb-1')}>
            {getApiErrorMessage(capture.error, t('quickCapture.failed'))}
        </p>}
    </form>;
};

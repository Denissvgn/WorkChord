import { useId, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { taskService } from '../../services/taskService';
import type { Task, TaskApprovalRecord, TaskApprovals } from '../../types/task';
import { getApiErrorMessage, normalizeApiError } from '../../utils/apiError';
import { formatDate } from '../../utils/formatDate';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Textarea } from '../common/Textarea';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';
import { approvalsHeadingId, approvalsKey, awaitsItsStart, isCurrentApproval } from './ownerApproval';
import { useActiveMount } from './useDraftDismissal';

/** What closes the task in its present state: the owner acceptance, an ordinary Accept, finishing the work first, or nothing this person can use now. */
export type ClosingAction = 'accept_as_owner' | 'accept' | 'finish' | 'unavailable';

const today = () => new Date().toISOString().slice(0, 10);

/** Without an answer, or with a server failure, the approval may have been saved before the answer was lost. */
const outcomeUnknown = (error: unknown) => {
    const { status } = normalizeApiError(error, '');
    return !status || status >= 500;
};

const ApprovalItem = ({ item, current }: { item: TaskApprovalRecord; current: boolean }) => {
    const { t, i18n } = useTranslation();
    return <li className="space-y-1 rounded-md border border-border px-3 py-2">
        <p className="font-medium text-content-primary">{t('domain.approvalApprovedBy', { name: item.approver_name, date: formatDate(item.approved_on, i18n.language) })}</p>
        <p className="text-content-secondary">{t(`domain.approvalRecordedBy_${item.recorded_by_kind}`, { name: item.recorded_by_name ?? '' })}</p>
        {item.note && <p className="whitespace-pre-wrap">{t('domain.approvalNote', { note: item.note })}</p>}
        <p className="whitespace-pre-wrap text-content-secondary">{t('domain.approvalReason', { reason: item.reason })}</p>
        {!current && <p className="text-feedback-warning-foreground">{t('domain.approvalEarlierRevision')}</p>}
    </li>;
};

/**
 * The owner's approvals recorded on this task by an operator or the project's PM agent and, for someone who may
 * record one, the form to record the owner's approval on the owner's instruction. What the records mean for a gate
 * or for work that waits to start is said by the notice at the top of the task; approvals that started or ended work
 * never got are listed here.
 */
export const TaskApprovalsPanel = ({ task, canRecord, disabled, onPending, closingAction = null, onGoToClosing }: {
    task: Task; canRecord: boolean; disabled: boolean; onPending: (pending: boolean) => void;
    closingAction?: ClosingAction | null; onGoToClosing?: () => void;
}) => {
    const { t } = useTranslation();
    const id = useId();
    const isActive = useActiveMount();
    const queryClient = useQueryClient();
    const [open, setOpen] = useState(false);
    const [approver, setApprover] = useState('');
    const [approvedOn, setApprovedOn] = useState(today);
    const [note, setNote] = useState('');
    const [reason, setReason] = useState('');
    // How many reads had failed when the saved record was put into the list; a later failure is a failed refresh.
    const [failuresAtSave, setFailuresAtSave] = useState(0);
    // feedback-policy: query loading,error,retry,empty
    const approvals = useQuery({ queryKey: approvalsKey(task.id), queryFn: () => taskService.approvals(task.id) });
    // feedback-policy: mutation pending,inline
    const record = useMutation({
        meta: { success: t('feedback.approvalRecorded', { name: task.title }) } satisfies MutationFeedbackMeta,
        mutationFn: () => taskService.recordApproval(task.id, {
            approver_name: approver.trim(), approved_on: approvedOn || undefined, brief_revision: task.brief_revision ?? 0,
            artifact_revision: task.artifact_revision ?? 0, note: note.trim() || undefined, reason: reason.trim(),
        }),
        onSuccess: async saved => {
            setOpen(false); setApprover(''); setNote(''); setReason(''); setApprovedOn(today());
            const key = approvalsKey(saved.task_id);
            // A read under way may answer from before the save.
            await queryClient.cancelQueries({ queryKey: key, exact: true });
            const state = queryClient.getQueryState(key);
            setFailuresAtSave(state?.errorUpdateCount ?? 0);
            // The answer of the save is proof of the record. The list keeps the time of the read it came from.
            queryClient.setQueryData<TaskApprovals>(key, read => read && { ...read, approvals: [saved, ...read.approvals.filter(item => item.id !== saved.id)] },
                { updatedAt: state?.dataUpdatedAt });
            void queryClient.invalidateQueries({ queryKey: ['taskActions'] });
        },
        onError: async error => {
            if (!outcomeUnknown(error)) return;
            await queryClient.cancelQueries({ queryKey: approvalsKey(task.id), exact: true });
            void queryClient.invalidateQueries({ queryKey: ['taskActions'] });
        },
        onSettled: () => { if (isActive()) onPending(false); },
        // feedback-policy: mutation pending,inline
    });
    const data = approvals.data;
    const empty = data !== undefined && !data.approval_gate && data.approvals.length === 0 && data.waiting_on.length === 0;
    if (empty && !canRecord) return null;
    const missing = [!approver.trim() && t('domain.approvalNeedsApprover'), !reason.trim() && t('domain.approvalNeedsReason')].filter(Boolean);
    const savedNotRefreshed = record.isSuccess && approvals.errorUpdateCount > failuresAtSave && (approvals.isError || !data);
    const retry = () => void approvals.refetch();
    // The notice at the top of the task covers work whose start is ahead.
    const unrecorded = data && !awaitsItsStart(task) ? data.waiting_on : [];
    return <section className="space-y-3 border-t border-border pt-3 text-sm" aria-labelledby={approvalsHeadingId(task.id)}>
        <h4 id={approvalsHeadingId(task.id)} tabIndex={-1} className="font-medium text-content-primary">{t('domain.approvalsHeading')}</h4>
        {approvals.isPending && <QueryLoadingState className="min-h-12" />}
        {savedNotRefreshed && <p role="status" className="text-feedback-warning-foreground">{t('ownerApproval.savedNotRefreshed')}</p>}
        {approvals.isError && !data && <QueryErrorState error={approvals.error} fallback={t('domain.approvalsFailed')} onRetry={retry} />}
        {/* A failed read behind a list already shown is said quietly, and the list stays. */}
        {approvals.isError && data && <div className="flex flex-wrap items-center gap-2">
            {!savedNotRefreshed && <p role="status" className="text-feedback-warning-foreground">{t('ownerApproval.outOfDate')}</p>}
            <Button type="button" size="sm" variant="secondary" aria-busy={approvals.isFetching || undefined} aria-disabled={approvals.isFetching || undefined}
                onClick={approvals.isFetching ? undefined : retry}>{t('queryFeedback.retry')}</Button>
        </div>}
        {data && <>
            {unrecorded.length > 0 && <div role="status" className="text-feedback-warning-foreground">
                <p>{t('ownerApproval.notRecordedFor')}</p>
                <ul className="list-disc pl-5">{unrecorded.map(item => <li key={item.task_id}>{item.title
                    ? `#${item.task_id} · ${item.title}` : t('ownerApproval.hiddenGate', { id: item.task_id })}</li>)}</ul>
            </div>}
            {data.approvals.length > 0
                ? <ul className="space-y-2">{data.approvals.map(item => <ApprovalItem key={item.id} item={item} current={isCurrentApproval(item, task)} />)}</ul>
                : <p className="text-content-secondary">{t('domain.approvalsNone')}</p>}
            <p className="text-xs text-content-secondary">{t('domain.approvalsAdvisory')}</p>
        </>}
        {canRecord && !open && <Button type="button" size="sm" variant="secondary" disabled={disabled} onClick={() => setOpen(true)}>{t('domain.approvalRecordOpen')}</Button>}
        {canRecord && open && <div className="space-y-2">
            <p className="font-medium text-content-primary">{t('domain.approvalRecordHeading')}</p>
            {closingAction && <p className="text-content-primary">{t('domain.ownWork.approvalDoesNotClose')}{' '}
                {closingAction === 'unavailable' ? t('domain.ownWork.goTo_unavailable')
                    : <a href={`#${approvalsHeadingId(task.id)}`} className="text-action underline" onClick={event => { event.preventDefault(); onGoToClosing?.(); }}>{t(`domain.ownWork.goTo_${closingAction}`)}</a>}</p>}
            <Input label={t('domain.approvalApprover')} required value={approver} maxLength={255} disabled={disabled || record.isPending} onChange={event => setApprover(event.target.value)} />
            <Input label={t('domain.approvalApprovedOn')} type="date" value={approvedOn} disabled={disabled || record.isPending} onChange={event => setApprovedOn(event.target.value)} />
            <Textarea label={t('domain.approvalNoteLabel')} value={note} maxLength={4000} disabled={disabled || record.isPending} onChange={event => setNote(event.target.value)} />
            <Textarea label={t('domain.approvalReasonLabel')} required value={reason} maxLength={2000} disabled={disabled || record.isPending} onChange={event => setReason(event.target.value)} />
            {record.isError && <p role="alert" className="text-feedback-danger-foreground">{outcomeUnknown(record.error)
                ? t('ownerApproval.saveUnknown') : getApiErrorMessage(record.error, t('domain.approvalRecordFailed'))}</p>}
            <div className="flex flex-wrap items-center gap-2">
                <Button type="button" size="sm" isLoading={record.isPending} disabled={disabled || missing.length > 0}
                    aria-describedby={missing.length ? `${id}-missing` : undefined}
                    onClick={() => { onPending(true); record.mutate(); }}>{t('domain.approvalRecord')}</Button>
                <Button type="button" size="sm" variant="ghost" disabled={record.isPending} onClick={() => setOpen(false)}>{t('domain.approvalRecordCancel')}</Button>
                {missing.length > 0 && <p id={`${id}-missing`} className="text-content-secondary">{missing.join(' ')}</p>}
            </div>
        </div>}
    </section>;
};

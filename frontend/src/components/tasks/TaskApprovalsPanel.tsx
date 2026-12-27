import { useId, useState } from 'react';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { taskService } from '../../services/taskService';
import type { Task, TaskApprovalRecord } from '../../types/task';
import { getApiErrorMessage } from '../../utils/apiError';
import { formatDate } from '../../utils/formatDate';
import { Button } from '../common/Button';
import { Input } from '../common/Input';
import { Textarea } from '../common/Textarea';
import { QueryErrorState, QueryLoadingState } from '../feedback/QueryState';
import type { MutationFeedbackMeta } from '../../features/mutationFeedback';
import { useActiveMount } from './useDraftDismissal';

/** Under the live actions root, so recording an approval refreshes this task's and its dependants' availability. */
const approvalsKey = (taskId: number) => ['taskActions', taskId, 'approvals'];

/** What closes the task in its present state: the owner acceptance, an ordinary Accept, finishing the work first, or nothing this person can use now. */
export type ClosingAction = 'accept_as_owner' | 'accept' | 'finish' | 'unavailable';

const today = () => new Date().toISOString().slice(0, 10);

const ApprovalItem = ({ item }: { item: TaskApprovalRecord }) => {
    const { t, i18n } = useTranslation();
    return <li className="space-y-1 rounded-md border border-border px-3 py-2">
        <p className="font-medium text-content-primary">{t('domain.approvalApprovedBy', { name: item.approver_name, date: formatDate(item.approved_on, i18n.language) })}</p>
        <p className="text-content-secondary">{t(`domain.approvalRecordedBy_${item.recorded_by_kind}`, { name: item.recorded_by_name ?? '' })}</p>
        {item.note && <p className="whitespace-pre-wrap">{t('domain.approvalNote', { note: item.note })}</p>}
        <p className="whitespace-pre-wrap text-content-secondary">{t('domain.approvalReason', { reason: item.reason })}</p>
        {!item.current && <p className="text-feedback-warning-foreground">{t('domain.approvalEarlierRevision')}</p>}
    </li>;
};

/**
 * The owner's approvals recorded on this task by an operator or the project's PM agent, whether its brief makes
 * one a start gate for the work that depends on it, which approvals this task itself waits on, and, for someone
 * who may record one, the form to record the owner's approval on the owner's instruction.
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
    // feedback-policy: query loading,error,retry,empty
    const approvals = useQuery({ queryKey: approvalsKey(task.id), queryFn: () => taskService.approvals(task.id) });
    // feedback-policy: mutation pending,inline
    const record = useMutation({
        meta: { success: t('feedback.approvalRecorded', { name: task.title }) } satisfies MutationFeedbackMeta,
        mutationFn: () => taskService.recordApproval(task.id, {
            approver_name: approver.trim(), approved_on: approvedOn || undefined, brief_revision: task.brief_revision ?? 0,
            artifact_revision: task.artifact_revision ?? 0, note: note.trim() || undefined, reason: reason.trim(),
        }),
        onSuccess: () => {
            setOpen(false); setApprover(''); setNote(''); setReason(''); setApprovedOn(today());
            void queryClient.invalidateQueries({ queryKey: ['taskActions'] });
        },
        onSettled: () => { if (isActive()) onPending(false); },
        // feedback-policy: mutation pending,inline
    });
    const data = approvals.data;
    const empty = data !== undefined && !data.approval_gate && data.approvals.length === 0 && data.waiting_on.length === 0;
    if (empty && !canRecord) return null;
    const missing = [!approver.trim() && t('domain.approvalNeedsApprover'), !reason.trim() && t('domain.approvalNeedsReason')].filter(Boolean);
    return <section className="space-y-3 border-t border-border pt-3 text-sm" aria-labelledby={`${id}-heading`}>
        <h4 id={`${id}-heading`} className="font-medium text-content-primary">{t('domain.approvalsHeading')}</h4>
        {approvals.isLoading && <QueryLoadingState className="min-h-12" />}
        {approvals.isError && <QueryErrorState error={approvals.error} fallback={t('domain.approvalsFailed')} onRetry={() => void approvals.refetch()} />}
        {data && <>
            {data.approval_gate && (data.approvals.length > 0 ? <p role="status" className="text-content-primary">{t('domain.approvalsGate')}</p>
                : <p role="status" className="text-feedback-warning-foreground">{t(task.status === 'closed' ? 'domain.ownWork.gateWaitsClosed' : 'domain.ownWork.gateWaits')}</p>)}
            {data.waiting_on.length > 0 && <div role="status" className="text-feedback-warning-foreground">
                <p>{t('domain.approvalsWaitingOn')}</p>
                <ul className="list-disc pl-5">{data.waiting_on.map(item => <li key={item.task_id}>#{item.task_id}{item.title ? ` · ${item.title}` : ''}</li>)}</ul>
            </div>}
            {data.approvals.length > 0
                ? <ul className="space-y-2">{data.approvals.map(item => <ApprovalItem key={item.id} item={item} />)}</ul>
                : !data.approval_gate && <p className="text-content-secondary">{t('domain.approvalsNone')}</p>}
            <p className="text-xs text-content-secondary">{t('domain.approvalsAdvisory')}</p>
        </>}
        {canRecord && !open && <Button type="button" size="sm" variant="secondary" disabled={disabled} onClick={() => setOpen(true)}>{t('domain.approvalRecordOpen')}</Button>}
        {canRecord && open && <div className="space-y-2">
            <p className="font-medium text-content-primary">{t('domain.approvalRecordHeading')}</p>
            {closingAction && <p className="text-content-primary">{t('domain.ownWork.approvalDoesNotClose')}{' '}
                {closingAction === 'unavailable' ? t('domain.ownWork.goTo_unavailable')
                    : <a href={`#${id}-heading`} className="text-action underline" onClick={event => { event.preventDefault(); onGoToClosing?.(); }}>{t(`domain.ownWork.goTo_${closingAction}`)}</a>}</p>}
            <Input label={t('domain.approvalApprover')} required value={approver} maxLength={255} disabled={disabled || record.isPending} onChange={event => setApprover(event.target.value)} />
            <Input label={t('domain.approvalApprovedOn')} type="date" value={approvedOn} disabled={disabled || record.isPending} onChange={event => setApprovedOn(event.target.value)} />
            <Textarea label={t('domain.approvalNoteLabel')} value={note} maxLength={4000} disabled={disabled || record.isPending} onChange={event => setNote(event.target.value)} />
            <Textarea label={t('domain.approvalReasonLabel')} required value={reason} maxLength={2000} disabled={disabled || record.isPending} onChange={event => setReason(event.target.value)} />
            {record.isError && <p role="alert" className="text-feedback-danger-foreground">{getApiErrorMessage(record.error, t('domain.approvalRecordFailed'))}</p>}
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

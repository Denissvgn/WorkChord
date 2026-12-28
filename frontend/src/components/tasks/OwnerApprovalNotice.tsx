import type { MouseEvent } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import { LoaderCircle } from 'lucide-react';
import { useIdentity } from '../../features/identity/identityContext';
import { useReadOnly } from '../../features/identity/useReadOnly';
import { useScopeLink } from '../../features/scope/useScopeLink';
import { taskService } from '../../services/taskService';
import type { Task } from '../../types/task';
import { Button } from '../common/Button';
import type { OwnerApproval, WaitingGate } from './ownerApproval';

const GATE_TEXT = {
    canceled: 'ownerApproval.gateCanceled', recorded: 'ownerApproval.gateRecorded', earlier: 'ownerApproval.gateEarlier',
    summary: 'ownerApproval.gateSummary', missing: 'ownerApproval.gateMissing',
} as const;

/**
 * Where the task view states an owner's approval, above its parts: whether this task's own gate has one, which
 * prerequisites hold its start for want of one, who records it, and, for who may, the way to the form.
 */
export const OwnerApprovalNotice = ({ task, approval, onRecord, recordDisabled = false, onOpenTask }: {
    task: Task; approval: OwnerApproval;
    /** Shows the Owner approvals section of this task. */
    onRecord: () => void;
    recordDisabled?: boolean;
    /** Opens a prerequisite's Work & review in place of following the link. */
    onOpenTask?: (taskId: number, part: 'work') => void;
}) => {
    const { t } = useTranslation();
    const scopeLink = useScopeLink();
    const identity = useIdentity()?.identity;
    const { readOnly } = useReadOnly();
    const { gate, waiting, checking, unread, outOfDate, retrying, retry } = approval;
    // Only a gate that a record could meet offers the form, so only such a gate asks who may record.
    // feedback-policy: query loading,error,retry,empty - without an answer neither the button nor the hint is shown.
    const actions = useQuery({ queryKey: ['taskActions', task.id, task.version], queryFn: () => taskService.actions(task.id), enabled: gate === 'missing' });
    if (!gate && !waiting && !checking && !unread) return null;

    const record = gate === 'missing' && actions.isSuccess ? actions.data.actions.find(item => item.action === 'record_approval') : undefined;
    const localBrowser = identity?.mode === 'trusted_local' && !identity.principal;
    // Nobody can record on a prerequisite with subtasks, so the sentence that names who records needs another one.
    const recordable = waiting && (waiting.total > waiting.gates.length || waiting.gates.some(item => !item.summary));
    const open = (id: number) => (event: MouseEvent) => {
        if (!onOpenTask) return;
        event.preventDefault();
        onOpenTask(id, 'work');
    };
    const gateItem = (item: WaitingGate) => <li key={item.task_id}>
        {item.title === null ? <span>{t('ownerApproval.hiddenGate', { id: item.task_id })}</span>
            : <Link className="wrap-break-word text-action underline" to={scopeLink(`/tasks?task=${item.task_id}&part=work`)}
                onClick={open(item.task_id)}>#{item.task_id} · {item.title}</Link>}
        {item.summary && <p className="text-content-secondary">{t('ownerApproval.planSummaryGate')}</p>}
    </li>;

    return <aside className="flex min-w-0 flex-col items-start gap-2 wrap-break-word rounded-md border border-border bg-surface-subtle p-3 text-sm">
        <div role="status" className="flex flex-col gap-2">
            {checking && <p className="text-content-secondary">{t('ownerApproval.checking')}</p>}
            {unread && <p className="text-feedback-warning-foreground">{t('ownerApproval.readFailed')}</p>}
            {gate && <p className={gate === 'recorded' ? 'text-content-primary' : 'font-medium text-feedback-warning-foreground'}>{t(GATE_TEXT[gate])}</p>}
            {waiting && <>
                <p className="font-medium text-feedback-warning-foreground">{t('ownerApproval.waiting', { count: waiting.total })}</p>
                <p>{t('ownerApproval.notGiven')}</p>
            </>}
            {outOfDate && <p className="text-feedback-warning-foreground">{t('ownerApproval.outOfDate')}</p>}
        </div>
        {waiting && <ul className="list-disc space-y-1 pl-5">
            {waiting.gates.map(gateItem)}
            {waiting.total > waiting.gates.length && <li>{t('ownerApproval.moreGates', { count: waiting.total - waiting.gates.length })}</li>}
        </ul>}
        {(gate === 'missing' || recordable) && <p className="text-content-secondary">{t('ownerApproval.who')}</p>}
        {record?.allowed && <Button type="button" size="sm" variant="secondary" disabled={recordDisabled} onClick={onRecord}>{t('ownerApproval.recordButton')}</Button>}
        {record && !record.allowed && localBrowser && !readOnly && <p className="text-content-secondary">{t('ownerApproval.localHint')}</p>}
        {/* Not natively disabled while it reads again, so it keeps the focus. */}
        {(unread || outOfDate) && <Button type="button" size="sm" variant="secondary" aria-busy={retrying || undefined} aria-disabled={retrying || undefined}
            onClick={retrying ? undefined : retry}>
            {retrying && <LoaderCircle aria-hidden="true" className="mr-2 h-4 w-4 animate-spin" />}{t('queryFeedback.retry')}
        </Button>}
    </aside>;
};

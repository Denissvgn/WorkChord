import { useQuery } from '@tanstack/react-query';
import { useTranslation } from 'react-i18next';
import { Link } from 'react-router-dom';
import { LoaderCircle } from 'lucide-react';
import { withPlanReturn } from '../../features/planningMasters/planningReturn';
import { planningNavigationSummaryKey } from '../../features/planningMasters/usePlanningNavigationSummary';
import { useScopeLink } from '../../features/scope/useScopeLink';
import { iterationService } from '../../services/iterationService';
import type { OwnerApprovalGate } from '../../types/task';
import { Button } from '../common/Button';

/** The planned tasks of the iteration whose start waits for an owner's approval, as the readiness read lists them. */
export const PlanOwnerApprovals = ({ iterationId }: { iterationId: number }) => {
    const { t } = useTranslation();
    const scopeLink = useScopeLink();
    // The read the checkpoints come from, so recording an approval refreshes both.
    // feedback-policy: query loading,error,retry,empty - the page reports a failed first read; an old list says so here.
    const readiness = useQuery({ queryKey: planningNavigationSummaryKey(iterationId),
        queryFn: () => iterationService.getPlanningReadiness(iterationId), staleTime: 60000 });
    const count = readiness.data?.tasks_waiting_on_owner_approval ?? 0;
    const waits = readiness.data?.owner_approval_waits ?? [];
    if (!count) return null;

    const taskHref = (id: number, part?: 'work') => scopeLink(withPlanReturn(`/tasks?task=${id}${part ? `&part=${part}` : ''}`, 'blockers'));
    // Accepted and Implemented are the words of the task list's state chips.
    const stateWord = (gate: OwnerApprovalGate) => (gate.accepted ? t('taskList.accepted')
        : gate.status === 'resolved' ? t('taskList.implemented') : t(`statuses.${gate.status}`));
    const gateItem = (gate: OwnerApprovalGate) => <li key={gate.task_id} className="wrap-break-word">
        {gate.title ? <Link className="text-action underline" to={taskHref(gate.task_id, 'work')}>
            {t('ownerApproval.planGate', { id: gate.task_id, title: gate.title, state: stateWord(gate) })}</Link>
            : <span>{t('ownerApproval.hiddenGate', { id: gate.task_id })}</span>}
        {gate.record_blocker === 'approval_requires_leaf_work' && <p className="text-content-secondary">{t('ownerApproval.planSummaryGate')}</p>}
        {gate.can_record && gate.title && <p><Link className="text-action underline" to={taskHref(gate.task_id, 'work')}>
            {t('ownerApproval.planRecord', { id: gate.task_id })}</Link></p>}
    </li>;

    return <section aria-labelledby="plan-needs-approval" className="space-y-3">
        <h3 id="plan-needs-approval" className="font-semibold">{t('ownerApproval.planCount', { count })}</h3>
        <p>{t('ownerApproval.planHelp')}</p>
        <p className="text-content-secondary">{t('ownerApproval.who')}</p>
        {readiness.isError && <div className="flex flex-wrap items-center gap-2">
            <p role="status" className="text-feedback-warning-foreground">{t('ownerApproval.outOfDate')}</p>
            {/* Not natively disabled while it reads again, so it keeps the focus. */}
            <Button type="button" size="sm" variant="secondary" aria-busy={readiness.isFetching || undefined} aria-disabled={readiness.isFetching || undefined}
                onClick={readiness.isFetching ? undefined : () => void readiness.refetch()}>
                {readiness.isFetching && <LoaderCircle aria-hidden="true" className="mr-2 h-4 w-4 animate-spin" />}{t('queryFeedback.retry')}
            </Button>
        </div>}
        <ul className="divide-y divide-border">{waits.map(item => <li key={item.task_id} className="space-y-1 py-3">
            <Link className="wrap-break-word font-medium text-action underline" to={taskHref(item.task_id)}>#{item.task_id} · {item.task_title}</Link>
            <ul className="list-disc space-y-1 pl-5 text-sm">
                {item.wait.gates.map(gateItem)}
                {item.wait.total > item.wait.gates.length && <li>{t('ownerApproval.moreGates', { count: item.wait.total - item.wait.gates.length })}</li>}
            </ul>
        </li>)}</ul>
        {count > waits.length && <p className="text-content-secondary">{t('ownerApproval.planMoreTasks', { count: count - waits.length })}</p>}
    </section>;
};

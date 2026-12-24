import { useTranslation } from 'react-i18next';
import type { Task } from '../../types/task';

/** The pending approval of Implemented work that waits for its delivery merge: accepted, awaiting merge. */
export const TaskHeldAcceptance = ({ task }: { task: Task }) => {
    const { t } = useTranslation();
    const receipt = task.merge_approval;
    if (task.status !== 'resolved' || !receipt || receipt.state === 'closed') return null;
    const pr = receipt.merge_hold?.external_key ?? receipt.pr_url ?? t('domain.heldThePullRequest');
    return <div role="status" className="space-y-1 text-sm">
        <p className="font-medium text-content-primary">{t('domain.heldAcceptance')}</p>
        <p className="text-content-secondary">{t(`domain.heldBy_${receipt.approver_kind}`, { reason: receipt.override_reason ?? '' })}</p>
        {receipt.state === 'stale'
            ? <p className="text-feedback-warning-foreground">{t(receipt.stale_reasons.includes('delivery_unidentified') ? 'domain.heldUnidentified' : 'domain.heldStale')}</p>
            : <p className="text-content-secondary">{t(receipt.approver_kind === 'agent' ? 'domain.heldAgentClosesOnMerge' : 'domain.heldClosesOnMerge', { pr })}</p>}
    </div>;
};

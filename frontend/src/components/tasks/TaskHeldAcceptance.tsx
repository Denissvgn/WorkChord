import { useTranslation } from 'react-i18next';
import type { Task } from '../../types/task';
import { deliveryStateOf, reviewUnknown } from '../../features/deliveryState';

/** The pending approval of Implemented work that waits for its delivery merge: accepted, awaiting merge. */
export const TaskHeldAcceptance = ({ task }: { task: Task }) => {
    const { t } = useTranslation();
    const receipt = task.merge_approval;
    if (task.status !== 'resolved' || !receipt || receipt.state === 'closed') return null;
    // Without review evidence neither a standing pass nor a lapsed one is known. A receipt the server
    // calls stale and a moved head say it themselves.
    const headMoved = task.delivery_evidence?.merge.state === 'head_changed';
    if (receipt.state !== 'stale' && !headMoved && reviewUnknown(task)) return null;
    const pr = receipt.merge_hold?.external_key ?? receipt.pr_url ?? t('domain.heldThePullRequest');
    // A pass for a changed task, submission or head, or for a review that no longer counts, waits
    // for no merge: it loses the heading and says why.
    const lapsed = receipt.state === 'stale'
        ? receipt.stale_reasons.includes('delivery_unidentified') ? 'domain.heldUnidentified' : 'domain.heldStale'
        : headMoved ? 'domain.heldHeadChanged'
        : deliveryStateOf(task) !== 'acceptedAwaitingMerge' ? 'domain.heldReviewLapsed' : null;
    return <div role="status" className="space-y-1 text-sm">
        {!lapsed && <p className="font-medium text-content-primary">{t('domain.heldAcceptance')}</p>}
        <p className="text-content-secondary">{t(`domain.heldBy_${receipt.approver_kind}`, { reason: receipt.override_reason ?? '' })}</p>
        {lapsed
            ? <p className="text-feedback-warning-foreground">{t(lapsed)}</p>
            : <p className="text-content-secondary">{t(receipt.approver_kind === 'agent' ? 'domain.heldAgentClosesOnMerge' : 'domain.heldClosesOnMerge', { pr })}</p>}
    </div>;
};

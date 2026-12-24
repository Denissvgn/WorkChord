import { useTranslation } from 'react-i18next';
import type { Task } from '../../types/task';

/** The pending approval of Implemented work that waits for its delivery merge: accepted, awaiting merge. */
export const TaskHeldAcceptance = ({ task }: { task: Task }) => {
    const { t } = useTranslation();
    const receipt = task.merge_approval;
    if (task.status !== 'resolved' || !receipt || receipt.state === 'closed') return null;
    const pr = receipt.merge_hold?.external_key ?? receipt.pr_url ?? t('domain.heldThePullRequest');
    // A pass for a changed task, submission or head no longer waits for a merge, so it loses the heading.
    const headChanged = task.delivery_evidence?.merge.state === 'head_changed';
    const current = receipt.state !== 'stale' && !headChanged;
    return <div role="status" className="space-y-1 text-sm">
        {current && <p className="font-medium text-content-primary">{t('domain.heldAcceptance')}</p>}
        <p className="text-content-secondary">{t(`domain.heldBy_${receipt.approver_kind}`, { reason: receipt.override_reason ?? '' })}</p>
        {!current
            ? <p className="text-feedback-warning-foreground">{t(headChanged ? 'domain.heldHeadChanged' : 'domain.heldStale')}</p>
            : <p className="text-content-secondary">{t(receipt.approver_kind === 'agent' ? 'domain.heldAgentClosesOnMerge' : 'domain.heldClosesOnMerge', { pr })}</p>}
    </div>;
};

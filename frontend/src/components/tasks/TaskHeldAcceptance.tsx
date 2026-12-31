import { useTranslation } from 'react-i18next';
import type { Task } from '../../types/task';
import { MergeHoldNote } from './MergeHoldNote';
import { heldAcceptanceOf } from './heldAcceptance';

/** The pending approval of Implemented work: accepted, awaiting the delivery merge or, once that is verified, its closure. */
export const TaskHeldAcceptance = ({ task }: { task: Task }) => {
    const { t } = useTranslation();
    const held = heldAcceptanceOf(task);
    if (!held) return null;
    const { receipt, lapsed, step } = held;
    const pr = receipt.merge_hold?.external_key ?? receipt.pr_url ?? t('domain.heldThePullRequest');
    // Once the merge is verified, the pass waits for the closing alone.
    const merged = task.delivery_evidence?.merge.state === 'merged';
    return <div role="status" className="space-y-1 text-sm">
        {!lapsed && <p className="font-medium text-content-primary">{t(merged ? 'domain.heldAwaitingClosure' : 'domain.heldAcceptance')}</p>}
        <p className="text-content-secondary">{t(`domain.heldBy_${receipt.approver_kind}`, { reason: receipt.override_reason ?? '' })}</p>
        {lapsed
            ? <p className="text-feedback-warning-foreground">{t(lapsed)}</p>
            : <p className="text-content-secondary">{t(merged ? 'domain.heldMergeVerified'
                : receipt.approver_kind === 'agent' ? 'domain.heldAgentClosesOnMerge' : 'domain.heldClosesOnMerge', { pr })}</p>}
        {step && <MergeHoldNote step={step} />}
    </div>;
};

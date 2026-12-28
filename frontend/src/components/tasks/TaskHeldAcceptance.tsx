import { useTranslation } from 'react-i18next';
import type { Task } from '../../types/task';
import { MergeHoldNote } from './MergeHoldNote';
import { heldAcceptanceOf } from './heldAcceptance';

/** The pending approval of Implemented work that waits for its delivery merge: accepted, awaiting merge. */
export const TaskHeldAcceptance = ({ task }: { task: Task }) => {
    const { t } = useTranslation();
    const held = heldAcceptanceOf(task);
    if (!held) return null;
    const { receipt, lapsed, step } = held;
    const pr = receipt.merge_hold?.external_key ?? receipt.pr_url ?? t('domain.heldThePullRequest');
    return <div role="status" className="space-y-1 text-sm">
        {!lapsed && <p className="font-medium text-content-primary">{t('domain.heldAcceptance')}</p>}
        <p className="text-content-secondary">{t(`domain.heldBy_${receipt.approver_kind}`, { reason: receipt.override_reason ?? '' })}</p>
        {lapsed
            ? <p className="text-feedback-warning-foreground">{t(lapsed)}</p>
            : <p className="text-content-secondary">{t(receipt.approver_kind === 'agent' ? 'domain.heldAgentClosesOnMerge' : 'domain.heldClosesOnMerge', { pr })}</p>}
        {step && <MergeHoldNote step={step} />}
    </div>;
};

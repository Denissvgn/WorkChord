import type { Task } from '../../types/task';
import { deliveryStateOf, isAcceptedAwaiting, reviewUnknown } from '../../features/deliveryState';

/**
 * What the pending approval of Implemented work shows: why it lapsed, or the next step of the merge it waits for.
 * Null when there is nothing to show.
 */
export const heldAcceptanceOf = (task: Task) => {
    const receipt = task.merge_approval;
    if (task.status !== 'resolved' || !receipt || receipt.state === 'closed') return null;
    // Without review evidence neither a standing pass nor a lapsed one is known. A receipt the server
    // calls stale and a moved head say it themselves.
    const headMoved = task.delivery_evidence?.merge.state === 'head_changed';
    if (receipt.state !== 'stale' && !headMoved && reviewUnknown(task)) return null;
    // A pass for a changed task, submission or head, or for a review that no longer counts, waits
    // for no merge: it loses the heading and says why.
    const lapsed = receipt.state === 'stale'
        ? receipt.stale_reasons.includes('delivery_unidentified') ? 'domain.heldUnidentified' : 'domain.heldStale'
        : headMoved ? 'domain.heldHeadChanged'
        : !isAcceptedAwaiting(deliveryStateOf(task)) ? 'domain.heldReviewLapsed' : null;
    return { receipt, lapsed, step: lapsed ? null : receipt.merge_hold?.next_step ?? null };
};

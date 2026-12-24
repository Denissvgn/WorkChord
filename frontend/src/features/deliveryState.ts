import type { Task, TaskDeliveryEvidence, TaskDisplayedState, TaskStatus } from '../types/task';
import { isStoppedState, stateOf } from '../utils/taskState';

/**
 * Where a task's work stands between a worker and verified closure. Every surface reads it from here,
 * so a list row, a board card, the task panel, My Work, a project tree and the Gantt cannot disagree.
 */
export type DeliveryState = 'savedPendingDelivery' | 'working' | 'implemented' | 'awaitingReview' | 'inReview'
    | 'acceptedAwaitingMerge' | 'accepted';

export const DELIVERY_STATE_LABEL_KEY = {
    savedPendingDelivery: 'taskList.savedPendingDelivery',
    working: 'taskList.working',
    implemented: 'taskList.implemented',
    awaitingReview: 'taskList.awaitingReview',
    inReview: 'taskList.inReview',
    acceptedAwaitingMerge: 'taskList.acceptedAwaitingMerge',
    accepted: 'taskList.accepted',
} as const satisfies Record<DeliveryState, string>;

/** The facts of a task read that decide the state. A read that lacks one proves nothing by its absence. */
export interface DeliveryFacts {
    status: TaskStatus;
    displayed_state?: TaskDisplayedState;
    claimed_by?: Task['claimed_by'];
    claim_expires_at?: string | null;
    retained_work?: Task['retained_work'];
    agent_working?: boolean | null;
    accepted_awaiting_merge?: boolean;
    delivery_evidence?: TaskDeliveryEvidence | null;
}

/** An agent holds the task's claim and the claim has not run out. */
export const hasLiveClaim = (task: Pick<DeliveryFacts, 'claimed_by' | 'claim_expires_at'>, now: number = Date.now()) =>
    Boolean(task.claimed_by) && !(task.claim_expires_at && Date.parse(task.claim_expires_at) <= now);

/**
 * The one state the current facts prove, or null when they prove none. Review is named only from a
 * submitted run: "In review" needs a verification assignment that still counts, and without that
 * evidence submitted work reads as Implemented. Accepted needs a recorded acceptance.
 */
export const deliveryStateOf = (task: DeliveryFacts, now: number = Date.now()): DeliveryState | null => {
    if (isStoppedState(stateOf(task))) return null;
    const evidence = task.delivery_evidence;
    if (task.status === 'closed') return evidence?.review.state === 'accepted' ? 'accepted' : null;
    if (task.status === 'resolved') {
        // The pull request moved past the submitted commit: neither a review of it nor its pass still stands.
        if (evidence?.merge.state === 'head_changed') return 'implemented';
        const review = evidence?.review.state;
        if (review === 'approved') return 'acceptedAwaitingMerge';
        if (evidence?.submission) {
            if (review === 'assigned') return 'inReview';
            // No assignment, or one that no longer covers the task, so a pass it gave counts for nothing
            // either: the review evidence outranks the row's own held flag.
            if (review === 'unassigned' || review === 'stale') return 'awaitingReview';
        }
        return task.accepted_awaiting_merge ? 'acceptedAwaitingMerge' : 'implemented';
    }
    if (task.status !== 'active') return null;
    if (hasLiveClaim(task, now)) return 'working';
    return task.retained_work && !task.claimed_by && !task.agent_working ? 'savedPendingDelivery' : null;
};

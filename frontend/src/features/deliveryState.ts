import type { Task, TaskDeliveryEvidence, TaskDisplayedState, TaskStatus } from '../types/task';
import { isStoppedState, stateOf } from '../utils/taskState';

/**
 * Where a task's work stands between a worker and verified closure. Every surface reads it from here,
 * so a list row, a board card, the task panel, My Work, a project tree and the Gantt cannot disagree.
 */
export type DeliveryState = 'savedPendingDelivery' | 'working' | 'implemented' | 'awaitingReview' | 'inReview'
    | 'acceptedAwaitingMerge' | 'acceptedAwaitingClosure' | 'accepted';

export const DELIVERY_STATE_LABEL_KEY = {
    savedPendingDelivery: 'taskList.savedPendingDelivery',
    working: 'taskList.working',
    implemented: 'taskList.implemented',
    awaitingReview: 'taskList.awaitingReview',
    inReview: 'taskList.inReview',
    acceptedAwaitingMerge: 'taskList.acceptedAwaitingMerge',
    acceptedAwaitingClosure: 'taskList.acceptedAwaitingClosure',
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
    /** The server's held flag. It proves no pass by itself. */
    accepted_awaiting_merge?: boolean;
    delivery_evidence?: TaskDeliveryEvidence | null;
}

/** An agent holds the task's claim and the claim has not run out. */
export const hasLiveClaim = (task: Pick<DeliveryFacts, 'claimed_by' | 'claim_expires_at'>, now: number = Date.now()) =>
    Boolean(task.claimed_by) && !(task.claim_expires_at && Date.parse(task.claim_expires_at) <= now);

/** Whether the read says nothing about the review, so neither a pass nor the loss of one is known. */
export const reviewUnknown = ({ delivery_evidence: evidence }: Pick<DeliveryFacts, 'delivery_evidence'>) =>
    !evidence || evidence.review.state === 'unknown';

/** A pass that waits for nothing of the work any more: for its merge, or once that is verified for its closure. */
export const isAcceptedAwaiting = (state: DeliveryState | null | undefined) =>
    state === 'acceptedAwaitingMerge' || state === 'acceptedAwaitingClosure';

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
        // A pull request submitted without one full commit can never be confirmed as merged, so it
        // cannot be approved: it has to be submitted again, whatever assignment is still open on it.
        if (evidence?.submission?.pull_request && !evidence.submission.commit_sha) return 'implemented';
        // The pull request moved past the submitted commit: neither a review of it nor its pass still stands.
        if (evidence?.merge.state === 'head_changed') return 'implemented';
        // Only review evidence proves a pass or a review, never the held flag of a row: the server
        // keeps that flag after a review is canceled or goes stale.
        const review = evidence?.review.state;
        if (reviewUnknown(task)) return 'implemented';
        // The server records a pass only against the current delivery, which may be one no run submitted.
        if (review === 'approved') return evidence?.merge.state === 'merged' ? 'acceptedAwaitingClosure' : 'acceptedAwaitingMerge';
        if (!evidence?.submission) return 'implemented';
        return review === 'assigned' ? 'inReview' : 'awaitingReview';
    }
    if (task.status !== 'active') return null;
    if (hasLiveClaim(task, now)) return 'working';
    return task.retained_work && !task.claimed_by && !task.agent_working ? 'savedPendingDelivery' : null;
};

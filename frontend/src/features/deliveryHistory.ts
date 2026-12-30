/**
 * The delivery time read covers every round of a task: earlier submissions, their reviews and their waits. These say
 * what of it may stand beside the words about the submission that is shown now.
 */
import type { DeliveryTimeEntry, TaskDeliveryTime } from '../types/deliveryTime';
import type { Task, TaskDeliveryEvidence } from '../types/task';

/** Reasons that only say again, from fewer records, what the deployment line answers where it names an environment. */
const DEPLOYMENT_REASONS = ['revision_not_confirmed', 'other_environment', 'no_pull_request_link'];

/**
 * The time of the review word: of the acceptance, or of the pass that holds it. No other word has a time, and a
 * person's held pass has no recorded one.
 */
export const reviewTimeOf = (task: Pick<Task, 'accepted_at'>, evidence: TaskDeliveryEvidence,
    entries: DeliveryTimeEntry[]): string | null => {
    const { state, assignment_id: assignment } = evidence.review;
    if (state === 'accepted') return task.accepted_at ?? null;
    if (state !== 'approved') return null;
    // A person's records name no attempt, so none of them can be taken for the pass of an assignment.
    return entries.filter(entry => entry.stage === 'review' && entry.assignment_id === assignment
        && entry.run_id === evidence.submission?.run_id && entry.outcome === 'passed').at(-1)?.finished_at ?? null;
};

/** The waits without a recorded end that still hold: a review is waited for only of a submission, a merge only by a held pass. */
export const openWaitsOf = (evidence: TaskDeliveryEvidence | null | undefined, waits: DeliveryTimeEntry[]) => waits.filter(wait => {
    if (wait.reason === 'awaiting_review_assignment') return Boolean(evidence?.submission);
    if (wait.reason === 'awaiting_merge') return evidence?.review.state === 'approved';
    return true;
});

/** What the times of the submission that is shown lack; none without one. */
export const missingOf = (evidence: TaskDeliveryEvidence | null | undefined, read: TaskDeliveryTime) => {
    if (!evidence?.submission) return [];
    const deployed = (evidence.deployment.environments ?? []).length > 0;
    const merged = evidence.merge.state === 'merged' && Boolean(evidence.merge.merged_at);
    const submitted = Date.parse(read.submitted_at ?? '');
    // Another revision's job, or a person's review from before the submission: their records name no revision.
    const earlier = (entry: DeliveryTimeEntry) => Boolean(entry.superseded)
        || entry.stage === 'review' && Date.parse(entry.finished_at ?? '') < submitted;
    const kept = read.missing.flatMap(item => {
        const { stage, code } = item;
        if (stage === 'deployment' && DEPLOYMENT_REASONS.includes(code)) return deployed ? [] : [item];
        if (stage === 'merge' && code === 'not_recorded') return merged ? [] : [item];
        if (code !== 'unfinished' && code !== 'unknown') return [item];
        if (stage === 'wait' && code === 'unfinished') return openWaitsOf(evidence, read.open_waits).length > 0 ? [item] : [];
        const found = read.entries.filter(entry => entry.stage === stage);
        // Where the list is cut, the entry that is named may be among those not listed.
        if (read.entries_truncated || found.length === 0 || found.some(entry => entry.state === code && !earlier(entry))) return [item];
        // Only an earlier round has that state. Where the stage has no entry of this one at all, it has no times.
        return found.every(earlier) ? [{ stage, code: 'not_recorded' }] : [];
    });
    return kept.filter((item, index) => kept.findIndex(other => other.stage === item.stage && other.code === item.code) === index);
};

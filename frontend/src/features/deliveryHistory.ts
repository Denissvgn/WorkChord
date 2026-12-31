/**
 * The delivery time read covers every round of a task: earlier submissions, their reviews and their waits. These say
 * what of it may stand beside the words about the task as it is now: nothing that the present state does not prove.
 */
import type { DeliveryTimeEntry, TaskDeliveryTime } from '../types/deliveryTime';
import type { Task, TaskDeliveryEvidence } from '../types/task';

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

/**
 * What the task waits for now. A wait of the read is history: it can begin with an earlier attempt and lack its end
 * for good. So its start is taken only where it is when the present state began.
 */
export const presentWaitsOf = (task: Task, read: TaskDeliveryTime | undefined) => {
    const evidence = task.delivery_evidence;
    const recorded = (reason: string) => read?.open_waits.find(wait => wait.reason === reason)?.started_at;
    const waits: { reason: string; since?: string | null }[] = [];
    // No read says when a canceled assignment left the task without a reviewer, so this wait has no start.
    if (evidence?.submission && evidence.review.state === 'unassigned') waits.push({ reason: 'awaiting_review_assignment' });
    if (evidence?.review.state === 'approved' && ['open', 'draft'].includes(evidence.merge.state)) {
        waits.push({ reason: 'awaiting_merge', since: read && reviewTimeOf(task, evidence, read.entries) });
    }
    if (task.status === 'active' && task.execution_mode !== 'manual' && !task.blocked_reason && recorded('awaiting_worker')) {
        waits.push({ reason: 'awaiting_worker', since: recorded('awaiting_worker') });
    }
    if (task.status !== 'closed' && task.blocked_reason) waits.push({ reason: 'blocked', since: recorded('blocked') });
    return waits;
};

/** Codes that say only that a stage has no usable time, which the stage's own line shows. */
const STAGE_WITHOUT_TIME = ['not_recorded', 'not_recorded_for_revision', 'no_pull_request_link', 'revision_not_confirmed',
    'other_environment', 'unfinished', 'unknown'];
/** Recorded times that cannot both be right. */
const CONTRADICTING = ['conflicting_times', 'finish_before_start', 'clock_order'];

type ReadingNote = 'truncated' | 'rate_limited' | 'contradicting' | 'listCut' | 'other';

/** What kept the times from being read whole or used. No stage is named: its line may show more than the times do. */
export const readingNotesOf = ({ missing, entries, entries_truncated: cut }: TaskDeliveryTime) => {
    const notes: ReadingNote[] = missing.filter(item => !STAGE_WITHOUT_TIME.includes(item.code)).map(({ code }) =>
        CONTRADICTING.includes(code) ? 'contradicting' : code === 'truncated' || code === 'rate_limited' ? code : 'other');
    if (entries.some(entry => CONTRADICTING.includes(entry.code ?? ''))) notes.push('contradicting');
    if (cut) notes.push('listCut');
    return [...new Set(notes)];
};

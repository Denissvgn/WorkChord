/**
 * Decides whether a calculated schedule can be applied. One answer of the server decides it: the one the last
 * Calculate brought, as long as it was asked with the reason that would be sent now and the iteration still has
 * the revision it was asked for.
 */
import type { CapacityIssue, SchedulePreviewResponse } from '../../types/gantt';
import { blockingCapacityIssues } from './scheduleCapacityIssues';

/** Saved commitments a schedule adds to: a rebaseline reason lets the committed tasks take their new dates. */
const COMMITTED_OVERFLOW = 'committed_capacity_exceeded';
/** The server's shortest rebaseline reason, counted in characters without surrounding spaces. */
const REBASELINE_REASON_MIN_LENGTH = 8;

/** What the last Calculate brought. */
export interface ScheduleCalculation {
    /** The answer the page shows. */
    preview: SchedulePreviewResponse;
    /** The rebaseline reason that answer was asked with; null when it was asked without one. */
    reason: string | null;
    /** Whether the plan, asked without a reason, adds to saved commitments. Only then is a reason sent. */
    offered: boolean;
    /** The check with a reason was refused because these commitments are not the caller's to save. */
    forbidden?: boolean;
}

/** `available`, or the first cause that keeps Apply off. */
export type ScheduleApplyState =
    | 'available' | 'readOnly' | 'pending' | 'planReading' | 'planUnread' | 'planChanged' | 'blocked'
    | 'reasonForbidden' | 'reasonRemoved' | 'reasonUnchecked' | 'needsReason' | 'stillBlocked' | 'failed';

export const listsOverflow = (issues: CapacityIssue[] = []): boolean => issues.some(issue => issue.code === COMMITTED_OVERFLOW);

/**
 * The reason that goes with a calculation and its apply: the typed text without surrounding spaces, when the plan
 * offers one and the text is long enough. Characters are counted as the server counts them, not UTF-16 units.
 */
export const reasonToSend = (typed: string, offered: boolean): string | null => {
    const reason = typed.trim();
    return offered && Array.from(reason).length >= REBASELINE_REASON_MIN_LENGTH ? reason : null;
};

export const scheduleApplyState = ({ calculation, typed, revision, planMarkedChanged, planReading, readOnly, pending }: {
    calculation: ScheduleCalculation;
    /** The reason field as it stands. */
    typed: string;
    /** The iteration revision the page holds now. */
    revision: number | undefined;
    /** The page's read of the plan is marked changed: a change or a failed read, with no successful read since. */
    planMarkedChanged: boolean;
    /** The plan is being read at this moment. */
    planReading: boolean;
    readOnly: boolean;
    pending: boolean;
}): ScheduleApplyState => {
    const { preview, reason, offered, forbidden } = calculation;
    if (readOnly) return 'readOnly';
    if (pending) return 'pending';
    if (planMarkedChanged) return planReading ? 'planReading' : 'planUnread';
    if (revision !== preview.input_revision) return 'planChanged';
    const blocking = blockingCapacityIssues(preview.schedule_result?.capacity_issues);
    // A reason removes no other finding, so this is said before anything about the reason.
    if (blocking.some(issue => issue.code !== COMMITTED_OVERFLOW)) return 'blocked';
    if (forbidden) return 'reasonForbidden';
    const wanted = reasonToSend(typed, offered);
    if (wanted !== reason) return wanted === null ? 'reasonRemoved' : 'reasonUnchecked';
    if (blocking.length > 0) return reason === null ? 'needsReason' : 'stillBlocked';
    return preview.schedule_result?.success === false ? 'failed' : 'available';
};

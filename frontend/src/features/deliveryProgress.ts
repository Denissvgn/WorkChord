import type { TaskDeliveryEnvironment, TaskDeliveryEvidence, TaskStatus } from '../types/task';

/**
 * The one line a task row says about its delivery: a position, and at most one note. It is inverted: a word that
 * claims success needs its own fact, and every value this page does not know reads as unknown.
 */
export type DeliveryPosition = 'deployed' | 'deploymentFailed' | 'deploymentNotVerified' | 'rolledBack' | 'replaced'
    | 'deploymentUnknown' | 'merged' | 'draft' | 'closedUnmerged' | 'headChanged' | 'wrongTarget' | 'notMerged' | 'mergeUnknown';

export type CheckWord = 'notPassed' | 'running' | 'unfinished' | 'passed' | 'none' | 'unknown';

export interface DeliveryNote { checks: 'pullRequest' | 'afterMerge'; word: CheckWord }

export interface DeliveryLine {
    position: DeliveryPosition;
    /** The environment that the position names, the worst of those listed. */
    environment?: string;
    /** How many more environments are listed. */
    more: number;
    note: DeliveryNote | null;
}

const MERGE_POSITION: Partial<Record<TaskDeliveryEvidence['merge']['state'], DeliveryPosition>> = {
    draft: 'draft', closed_unmerged: 'closedUnmerged', head_changed: 'headChanged', wrong_target: 'wrongTarget', open: 'notMerged',
};

const DEPLOYMENT_POSITION: Partial<Record<TaskDeliveryEnvironment['status'], DeliveryPosition>> = {
    deployed: 'deployed', failed: 'deploymentFailed', not_verified: 'deploymentNotVerified', rolled_back: 'rolledBack', replaced: 'replaced',
};

export const deploymentPosition = (status: TaskDeliveryEnvironment['status']): DeliveryPosition =>
    DEPLOYMENT_POSITION[status] ?? 'deploymentUnknown';

/** The word for one commit's checks; `not_read` and whatever is new read as unknown. */
export const checkWord = (checks: { state?: string; unfinished_long_ago?: boolean | null } | null | undefined): CheckWord => {
    if (checks?.state === 'failure') return 'notPassed';
    if (checks?.state === 'pending') return checks.unfinished_long_ago ? 'unfinished' : 'running';
    if (checks?.state === 'success') return 'passed';
    return checks?.state === 'none' ? 'none' : 'unknown';
};

/** After the merge only workflow runs are read, so a word that finds nothing wrong has to say that it speaks for them. */
export const speaksForRunsOnly = (word: CheckWord) => word === 'passed' || word === 'none';

const noteOf = (evidence: TaskDeliveryEvidence, status: TaskStatus, merged: boolean, position: DeliveryPosition): DeliveryNote | null => {
    const own = checkWord(evidence.checks);
    const after = checkWord(evidence.post_merge_checks);
    // A failure that is known is never hidden.
    if (merged && after === 'notPassed') return { checks: 'afterMerge', word: after };
    if (own === 'notPassed') return { checks: 'pullRequest', word: own };
    if (!merged) return { checks: 'pullRequest', word: own };
    if (after === 'running' || after === 'unfinished') return { checks: 'afterMerge', word: after };
    if (position === 'deployed') return null;
    // Nobody reads closed work again by itself, so "unknown" on every old row would say nothing.
    if (status === 'closed' && evidence.post_merge_checks?.state === 'not_read') return null;
    return { checks: 'afterMerge', word: after };
};

/** Null when the task has no delivery words: nothing submitted, or work without a pull request that is deployed nowhere. */
export const deliveryLineOf = (status: TaskStatus, evidence: TaskDeliveryEvidence | null | undefined): DeliveryLine | null => {
    if (!evidence?.submission) return null;
    const environments = evidence.deployment?.environments ?? [];
    const worst = environments[0];
    const deployment = worst && {
        position: deploymentPosition(worst.status), environment: worst.environment, more: environments.length - 1,
    };
    if (!evidence.submission.pull_request) return deployment ? { ...deployment, note: null } : null;
    const merged = evidence.merge.state === 'merged';
    const line = merged ? deployment ?? { position: 'merged' as const, more: 0 }
        : { position: MERGE_POSITION[evidence.merge.state] ?? 'mergeUnknown' as const, more: 0 };
    return { ...line, note: noteOf(evidence, status, merged, line.position) };
};

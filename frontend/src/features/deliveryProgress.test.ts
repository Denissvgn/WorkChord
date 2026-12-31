import { describe, expect, it } from 'vitest';
import { deliveryEvidence } from '../test/fixtures/deliveryEvidence';
import type { Task, TaskDeliveryEnvironment, TaskDeliveryEvidence, TaskStatus } from '../types/task';
import { defaultFilters } from '../utils/taskFilterDefaults';
import { taskMatchesFilters } from '../utils/taskFilters';
import { mayWaitForAgent } from './agentTeamSetup/waitingWork';
import { deliveryLineOf } from './deliveryProgress';
import { deliveryStateOf } from './deliveryState';

const PULL = 'https://github.com/example/project/pull/39';
type Checks = TaskDeliveryEvidence['checks']['state'] | 'unfinished';

const environment = (status: TaskDeliveryEnvironment['status'], name = 'production'): TaskDeliveryEnvironment => ({
    environment: name, status, acceptance_decision: 'accepted', source_revision: 'e'.repeat(40), deployed_at: '2026-12-01T11:30:00Z',
});

const evidence = ({ merge = 'merged', checks = 'success', after, environments, pull = PULL }: {
    merge?: TaskDeliveryEvidence['merge']['state']; checks?: Checks;
    after?: NonNullable<TaskDeliveryEvidence['post_merge_checks']>['state'] | 'unfinished';
    environments?: TaskDeliveryEnvironment[]; pull?: string | null;
} = {}) => deliveryEvidence('assigned', {
    submission: { actor_id: 1, run_id: 41, pull_request: pull },
    merge: { state: merge },
    checks: checks === 'unfinished' ? { state: 'pending', unfinished_long_ago: true } : { state: checks },
    post_merge_checks: after === undefined ? undefined
        : after === 'unfinished' ? { state: 'pending', unfinished_long_ago: true } : { state: after },
    deployment: { state: environments?.[0]?.status === 'deployed' ? 'deployed' : 'unknown', environments },
});

const line = (options: Parameters<typeof evidence>[0], status: TaskStatus = 'resolved') => {
    const found = deliveryLineOf(status, evidence(options));
    return found && [found.position, found.note ? `${found.note.checks === 'afterMerge' ? 'after' : 'own'}:${found.note.word}` : null,
        found.environment ?? null, found.more];
};

describe('the delivery line of a row', () => {
    it.each([
        ['never read', { merge: 'unknown', checks: 'unknown' }, ['mergeUnknown', 'own:unknown', null, 0]],
        ['open with running checks', { merge: 'open', checks: 'pending' }, ['notMerged', 'own:running', null, 0]],
        ['open with passed checks', { merge: 'open' }, ['notMerged', 'own:passed', null, 0]],
        ['running read long ago', { merge: 'open', checks: 'unfinished' }, ['notMerged', 'own:unfinished', null, 0]],
        ['no check reported', { merge: 'open', checks: 'none' }, ['notMerged', 'own:none', null, 0]],
        ['draft', { merge: 'draft', checks: 'failure' }, ['draft', 'own:notPassed', null, 0]],
        ['closed unmerged', { merge: 'closed_unmerged', checks: 'unknown' }, ['closedUnmerged', 'own:unknown', null, 0]],
        ['head changed', { merge: 'head_changed', checks: 'unknown' }, ['headChanged', 'own:unknown', null, 0]],
        ['wrong target', { merge: 'wrong_target' }, ['wrongTarget', 'own:passed', null, 0]],
        ['merged, after-merge not read', { after: 'not_read' }, ['merged', 'after:unknown', null, 0]],
        ['merged, after-merge running', { after: 'pending' }, ['merged', 'after:running', null, 0]],
        ['merged, after-merge passed', { after: 'success' }, ['merged', 'after:passed', null, 0]],
        ['merged, after-merge failed', { after: 'failure' }, ['merged', 'after:notPassed', null, 0]],
        ['merged, own checks failed', { checks: 'failure', after: 'success' }, ['merged', 'own:notPassed', null, 0]],
        ['deployed', { after: 'success', environments: [environment('deployed')] }, ['deployed', null, 'production', 0]],
        ['deployed, after-merge unknown', { after: 'unknown', environments: [environment('deployed')] }, ['deployed', null, 'production', 0]],
        ['deployed, after-merge failed', { after: 'failure', environments: [environment('deployed')] }, ['deployed', 'after:notPassed', 'production', 0]],
        ['deployment failed', { after: 'success', environments: [environment('failed')] }, ['deploymentFailed', 'after:passed', 'production', 0]],
        ['not verified', { after: 'success', environments: [environment('not_verified')] }, ['deploymentNotVerified', 'after:passed', 'production', 0]],
        ['rolled back', { after: 'success', environments: [environment('rolled_back')] }, ['rolledBack', 'after:passed', 'production', 0]],
        ['replaced', { after: 'success', environments: [environment('replaced')] }, ['replaced', 'after:passed', 'production', 0]],
        ['deployment unknown', { after: 'success', environments: [environment('unknown')] }, ['deploymentUnknown', 'after:passed', 'production', 0]],
        ['two environments', { after: 'success', environments: [environment('failed'), environment('deployed', 'staging')] },
            ['deploymentFailed', 'after:passed', 'production', 1]],
    ] as const)('%s', (_name, options, expected) => {
        expect(line(options as Parameters<typeof evidence>[0])).toEqual(expected);
    });

    it('stays quiet about after-merge checks of closed work that was never read, and only then', () => {
        expect(line({ after: 'not_read' }, 'closed')).toEqual(['merged', null, null, 0]);
        expect(line({ after: 'unknown' }, 'closed')).toEqual(['merged', 'after:unknown', null, 0]);
        expect(line({ after: 'not_read' }, 'resolved')).toEqual(['merged', 'after:unknown', null, 0]);
    });

    it('names only a deployment for work without a pull request, and nothing without a submission', () => {
        expect(line({ pull: null, merge: 'unknown', checks: 'unknown' })).toBeNull();
        expect(line({ pull: null, merge: 'unknown', checks: 'unknown', environments: [environment('deployed', 'staging')] }))
            .toEqual(['deployed', null, 'staging', 0]);
        expect(deliveryLineOf('resolved', deliveryEvidence('approved', { submission: null }))).toBeNull();
        expect(deliveryLineOf('active', undefined)).toBeNull();
    });

    it('claims success only where its own fact says so, over every combination of values', () => {
        const merges = ['unknown', 'draft', 'open', 'closed_unmerged', 'head_changed', 'wrong_target', 'merged', 'a_new_value'];
        const checks = ['unknown', 'none', 'pending', 'unfinished', 'success', 'failure', 'a_new_value'];
        const afters = [undefined, 'not_read', 'unknown', 'none', 'pending', 'unfinished', 'success', 'failure', 'a_new_value'];
        const statuses = [undefined, 'deployed', 'failed', 'not_verified', 'rolled_back', 'replaced', 'unknown', 'a_new_value'];
        let seen = 0;
        for (const merge of merges) for (const check of checks) for (const after of afters) for (const status of statuses) {
            for (const state of ['resolved', 'closed'] as const) {
                const found = deliveryLineOf(state, evidence({
                    merge: merge as TaskDeliveryEvidence['merge']['state'], checks: check as Checks, after: after as never,
                    environments: status === undefined ? [] : [environment(status as TaskDeliveryEnvironment['status'])],
                }))!;
                seen += 1;
                const context = `${merge} ${check} ${after} ${status} ${state}`;
                if (found.position === 'deployed') expect(merge === 'merged' && status === 'deployed', context).toBe(true);
                if (found.position === 'merged') expect(merge, context).toBe('merged');
                if (found.note?.word === 'passed') {
                    expect(found.note.checks === 'afterMerge' ? after : check, context).toBe('success');
                }
                // A failure that is known is never hidden.
                if (check === 'failure' || merge === 'merged' && after === 'failure') expect(found.note?.word, context).toBe('notPassed');
            }
        }
        expect(seen).toBe(merges.length * checks.length * afters.length * statuses.length * 2);
    });
});

describe('the chip of an accepted pass', () => {
    const task = (merge: TaskDeliveryEvidence['merge']['state']) => ({
        status: 'resolved' as const, delivery_evidence: deliveryEvidence('approved', { merge: { state: merge } }),
    });

    it('waits for the merge until it is verified, and then for the closure', () => {
        expect(deliveryStateOf(task('open'))).toBe('acceptedAwaitingMerge');
        expect(deliveryStateOf(task('unknown'))).toBe('acceptedAwaitingMerge');
        expect(deliveryStateOf(task('merged'))).toBe('acceptedAwaitingClosure');
    });
});

describe('closed work whose deployment failed', () => {
    const task = { id: 1, status: 'closed', tags: [], dependencies: [], children: [], is_overdue: false,
        delivery_evidence: evidence({ environments: [environment('failed')] }) } as unknown as Task;

    it('stays under Closed and does not come back as work that needs attention', () => {
        expect(taskMatchesFilters(task, { ...defaultFilters, status: 'closed' })).toBe(true);
        expect(taskMatchesFilters(task, { ...defaultFilters, needsAttention: true })).toBe(false);
    });
});

describe('a pass that waits for nothing of the work', () => {
    it('leaves no wait for an agent to report', () => {
        const task = { id: 1, status: 'resolved', delivery_evidence: deliveryEvidence('approved', { merge: { state: 'merged' } }) } as unknown as Task;
        expect(mayWaitForAgent(task, true)).toBe(false);
    });
});

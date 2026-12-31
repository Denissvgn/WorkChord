import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { cleanup } from '@testing-library/react';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { deliveryEvidence } from '../../test/fixtures/deliveryEvidence';
import { localTime } from './deliveryWords';
import type { DeliveryTimeEntry, TaskDeliveryTime } from '../../types/deliveryTime';
import type { Task, TaskDeliveryEvidence } from '../../types/task';
import { TaskDeliverySection } from './TaskDeliverySection';

const times = vi.hoisted(() => ({ getForTask: vi.fn(), getForIteration: vi.fn() }));
vi.mock('../../services/deliveryTimeService', () => ({ deliveryTimeService: times }));

/*
 * The task view puts two lines that come from the delivery time read, which covers every round of a task, under lines
 * that show the task as it is now. These tests generate states of both and check every rendered section for pairs of
 * statements that cannot both be true:
 *
 * 1. a line on the reading of the times names a stage whose own line shows something;
 * 2. a wait for the merge beside a merge line that says anything but not merged or draft;
 * 3. a wait for the merge beside a review line that does not say that a pass waits for it;
 * 4. a wait for the merge since another time than the one on the review line;
 * 5. a wait for a reviewer beside a review line that names one, or without a submitted revision;
 * 6. a wait for a worker beside submitted work or a blocker;
 * 7. a blocked wait without a blocker;
 * 8. a wait of the present submission since before that submission;
 * 9. a wait on accepted work;
 * 10. a wait that no present state of a task can show.
 */

const SHA = 'a'.repeat(40);
const MERGE = 'e'.repeat(40);
const PULL = 'https://github.com/example/project/pull/39';
const SUBMITTED = '2026-12-16T05:23:31Z';
const BEFORE = '2026-12-16T05:00:00Z';
const FIRST_PASS = '2026-12-16T06:00:00Z';
const PRESENT_PASS = '2026-12-16T12:00:00Z';
const MERGED_AT = '2026-12-16T13:00:00Z';
const ACCEPTED_AT = '2026-12-16T14:00:00Z';

const STAGES = ['first_commit', 'preparation', 'local_qualification', 'ci', 'review', 'merge', 'main_checks', 'deployment', 'wait'];
const CODES = ['not_recorded', 'not_recorded_for_revision', 'no_pull_request_link', 'revision_not_confirmed', 'other_environment',
    'unfinished', 'unknown', 'clock_order', 'truncated', 'rate_limited', 'invalid_answer', 'failed', 'timeout', 'unreachable',
    'server_error', 'rejected', 'moved', 'unauthorized', 'forbidden', 'not_found', 'a_new_code'];
const WAITS = ['queue', 'awaiting_worker', 'awaiting_review_assignment', 'awaiting_merge', 'blocked', 'postponed',
    'closed_before_reopen', 'authorization', 'reviewer_availability', 'quota', 'failed_dependency', 'publication_hold', 'a_new_wait'];
const STAGE_NAMES = ['First commit', 'Preparation', 'Local checks', 'Hosted checks', 'Review', 'Merge', 'Checks after merge', 'Deployment', 'Waits'];
const WAITS_WITHOUT_STATE = ['Waiting for a runner', 'Postponed', 'Closed before it was reopened', 'Waiting for authorization',
    'Reviewer not available', 'Waiting for quota', 'A dependency failed', 'Publication hold', 'Another wait'];

const entry = (stage: string, values: Partial<DeliveryTimeEntry>): DeliveryTimeEntry =>
    ({ task_id: 101, stage, state: 'timed', origin: 'workchord', source: 'workchord', ...values });
const wait = (reason: string, started_at: string) => entry('wait', { state: 'unfinished', reason, started_at, code: 'unfinished' });
const read = (values: Partial<TaskDeliveryTime>): TaskDeliveryTime => ({
    task_id: 101, history: 'incomplete', submitted_at: SUBMITTED, missing: [], largest_waits: [], open_waits: [], entries: [], ...values,
});

/** A canceled pass of the same submission, the pass that holds now, a pull request before, and a changed target branch. */
const history: DeliveryTimeEntry[] = [
    entry('review', { outcome: 'failed', finished_at: BEFORE, assignment_id: 70, run_id: 40, superseded: true }),
    entry('review', { outcome: 'passed', finished_at: FIRST_PASS, assignment_id: 71, run_id: 41 }),
    entry('review', { outcome: 'passed', finished_at: PRESENT_PASS, assignment_id: 72, run_id: 41 }),
    entry('ci', { revision: 'f'.repeat(40), superseded: true }),
    entry('main_checks', { revision: MERGE, superseded: true }),
    entry('local_qualification', { state: 'unknown', code: 'conflicting_times', revision: SHA, source: 'local-ci' }),
];
const READS: [string, TaskDeliveryTime][] = [
    ['everything', read({ entries: history, open_waits: WAITS.map(name => wait(name, name === 'awaiting_merge' ? FIRST_PASS : BEFORE)),
        missing: STAGES.flatMap(stage => CODES.map(code => ({ stage, code }))), entries_truncated: true })],
    ['a repeated pass', read({ entries: history, open_waits: [wait('awaiting_merge', FIRST_PASS), wait('awaiting_review_assignment', SUBMITTED),
        wait('blocked', BEFORE), wait('awaiting_worker', PRESENT_PASS)] })],
    ['nothing open', read({ entries: history })],
    ['no entries', read({ open_waits: WAITS.map(name => wait(name, BEFORE)), missing: [{ stage: 'main_checks', code: 'not_recorded_for_revision' }] })],
];

interface State { name: string; task: Partial<Task> }

const MERGES: TaskDeliveryEvidence['merge'][] = [
    { state: 'unknown' }, { state: 'draft' }, { state: 'open' }, { state: 'closed_unmerged' }, { state: 'head_changed' },
    { state: 'wrong_target', target_branch: 'develop', merge_commit_sha: MERGE, merged_at: MERGED_AT },
    { state: 'merged', target_branch: 'main', merge_commit_sha: MERGE, merged_at: MERGED_AT },
];
const CHECKS: TaskDeliveryEvidence['checks'][] = [
    { state: 'success', counts: { success: 2 }, total: 2 }, { state: 'failure', counts: { failure: 1 }, total: 1 },
    { state: 'pending', counts: { running: 1 }, total: 1 }, { state: 'none', counts: { skipped: 2 }, total: 2 }, { state: 'unknown' },
];
const AFTER: NonNullable<TaskDeliveryEvidence['post_merge_checks']>[] = [
    { state: 'success', counts: { success: 1 } }, { state: 'failure', counts: { failure: 1 } }, { state: 'none' },
    { state: 'pending' }, { state: 'not_read' }, { state: 'unknown' },
];
const REVIEWS: [string, Partial<TaskDeliveryEvidence['review']>][] = [
    ['unassigned', { state: 'unassigned' }], ['assigned', { state: 'assigned', assignment_id: 73, reviewer_name: 'Morgan' }],
    ['stale', { state: 'stale', assignment_id: 73 }], ['held pass', { state: 'approved', assignment_id: 72, approver_kind: 'agent' }],
    ['held pass without its entry', { state: 'approved', assignment_id: 74, approver_kind: 'agent' }],
    ['held pass of a person', { state: 'approved', approver_kind: 'person' }],
];

const SUBMISSIONS: [string, TaskDeliveryEvidence['submission']][] = [
    ['submitted', { actor_id: 1, run_id: 41, commit_sha: SHA, pull_request: PULL, submitted_at: SUBMITTED }],
    ['submitted without a pull request', { actor_id: 1, run_id: 41, commit_sha: SHA, submitted_at: SUBMITTED }],
    ['resolved without a submission', null],
];

/** Every state of a task that has a Delivery section and that the evidence can describe. */
const states = (): State[] => {
    const found: State[] = [];
    for (const [name, values] of [
        ['active', {}], ['active, blocked', { blocked_reason: 'A supplier is missing' }],
        ['active, done by hand', { execution_mode: 'manual' as const }],
    ] as const) found.push({ name, task: { status: 'active', delivery_evidence: undefined, ...values } });
    let turn = 0;
    for (const status of ['resolved', 'closed'] as const) {
        for (const [submitted, submission] of SUBMISSIONS) {
            const merges = submission?.pull_request ? MERGES : MERGES.slice(0, 1);
            const reviews = status === 'closed'
                ? [['accepted', { state: 'accepted' as const }], ['closed without acceptance', { state: 'unknown' as const }]] as const
                : submission ? REVIEWS : [REVIEWS[0]];
            for (const [reviewed, review] of reviews) for (const merge of merges) {
                const after = merge.state === 'merged' ? AFTER : [undefined];
                for (const post of after) for (const blocked of status === 'resolved' ? [undefined, 'A supplier is missing'] : [undefined]) {
                    turn += 1;
                    found.push({
                        name: `${status}, ${submitted}, ${reviewed}, ${merge.state}${post ? `, after ${post.state}` : ''}${blocked ? ', blocked' : ''}`,
                        task: {
                            status, blocked_reason: blocked, accepted_at: review.state === 'accepted' ? ACCEPTED_AT : null,
                            delivery_evidence: {
                                ...deliveryEvidence(review.state!, { review }), submission, merge, checks: CHECKS[turn % CHECKS.length],
                                post_merge_checks: post, deployment: turn % 2 ? { state: 'unknown' } : {
                                    state: 'unknown', environments: [{ environment: 'production', status: 'failed', acceptance_decision: 'blocked',
                                        source_revision: MERGE, deployed_at: MERGED_AT }] },
                            },
                        },
                    });
                }
            }
        }
    }
    return found;
};

const zone = process.env.TZ;
beforeAll(() => { process.env.TZ = 'Europe/Madrid'; });
afterAll(() => { if (zone === undefined) delete process.env.TZ; else process.env.TZ = zone; });

/** Render a state with a read that is there from the start, and give the text of each line and of its list items. */
const lines = (state: State, answer: TaskDeliveryTime) => {
    times.getForTask.mockReturnValue(new Promise(() => undefined));
    const task = { id: 101, title: 'Import holidays', version: 3, project_id: 1, iteration_id: 2, is_composite: false, ...state.task } as unknown as Task;
    const client = createTestQueryClient();
    client.setQueryData(['delivery-time', task.id, task.version], answer);
    const view = renderWithProviders(<TaskDeliverySection task={task} />, { queryClient: client });
    const found = new Map(Array.from(view.container.querySelectorAll('dl > div'), line => [line.querySelector('dt')!.textContent!, {
        text: line.querySelector('dd')!.textContent!,
        items: Array.from(line.querySelectorAll('dd li'), item => item.textContent!),
    }]));
    cleanup();
    client.clear();
    return found;
};

/** The pairs of statements in one section that cannot both be true. */
const contradictions = (section: ReturnType<typeof lines>) => {
    const found: string[] = [];
    const shown = (label: string) => section.get(label)?.text;
    const instant = new Map([SUBMITTED, BEFORE, FIRST_PASS, PRESENT_PASS, MERGED_AT, ACCEPTED_AT].map(value => [localTime(value, 'en')!, value]));
    const review = shown('Review');
    const merge = shown('Merge');
    const submitted = shown('Submitted');
    const submittedAt = [...instant].find(([text]) => submitted?.includes(text))?.[1];
    for (const [label, { items }] of section) for (const item of items) {
        const stage = STAGE_NAMES.find(name => item.startsWith(`${name}: `));
        if (stage && label !== 'Largest waits' && shown(stage) !== undefined) found.push(`1: "${item}" under "${stage}: ${shown(stage)}"`);
    }
    for (const item of section.get('Still waiting')?.items ?? []) {
        const [name, since] = item.split(' since ');
        const beside = `"${item}" beside`;
        if (name === 'Waiting for the merge') {
            if (!merge?.startsWith('Not merged') && !merge?.startsWith('Draft, not merged')) found.push(`2: ${beside} merge "${merge}"`);
            if (!review?.startsWith('Passed, waits for the merge')) found.push(`3: ${beside} review "${review}"`);
            else if (since && !review.endsWith(` · ${since}`)) found.push(`4: ${beside} review "${review}"`);
        }
        if (name === 'Waiting for a reviewer' && (!review?.startsWith('No reviewer assigned')
            || submitted === 'Not yet' || submitted === 'No submitted revision')) found.push(`5: ${beside} review "${review}", submitted "${submitted}"`);
        if (name === 'Waiting for a worker' && (review !== undefined || section.has('Blocked by'))) found.push(`6: ${beside} review "${review}"`);
        if (name === 'Blocked' && !section.has('Blocked by')) found.push(`7: ${beside} no blocker`);
        if ((name === 'Waiting for the merge' || name === 'Waiting for a reviewer') && since && submittedAt
            && instant.get(since)! < submittedAt) found.push(`8: ${beside} submitted "${submitted}"`);
        if (review?.startsWith('Accepted')) found.push(`9: ${beside} review "${review}"`);
        if (WAITS_WITHOUT_STATE.includes(name)) found.push(`10: ${beside} no state`);
    }
    return found;
};

describe('the delivery section beside the whole history of a task', () => {
    it('has no two lines that contradict each other, in any state with any read', () => {
        const all = states();
        const found = new Map<string, string>();
        const waits = new Set<string>();
        let rendered = 0;
        for (const state of all) for (const [name, answer] of READS) {
            rendered += 1;
            const section = lines(state, answer);
            for (const item of section.get('Still waiting')?.items ?? []) waits.add(item.split(' since ')[0]);
            for (const problem of contradictions(section)) {
                // One example of each pair of statements, whatever the times and names in them.
                const kind = problem.replace(/\d{1,2} \w{3}[^"·]*GMT\+1|production: [^"]*|under "[^":]+: .*$/g, '');
                if (!found.has(kind)) found.set(kind, `${problem} [${state.name}; read: ${name}]`);
            }
        }
        expect(rendered).toBeGreaterThan(700);
        expect([...found.values()]).toEqual([]);
        // The states reach every wait that can be shown, so that a section without any would not pass.
        expect([...waits].sort()).toEqual(['Blocked', 'Waiting for a reviewer', 'Waiting for a worker', 'Waiting for the merge']);
    }, 120_000);
});

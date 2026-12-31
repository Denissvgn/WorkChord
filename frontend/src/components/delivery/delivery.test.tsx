import { afterAll, afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, cleanup, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { deliveryEvidence } from '../../test/fixtures/deliveryEvidence';
import { changeAppLanguage } from '../../i18n/i18n';
import { localTime } from './deliveryWords';
import type { DeliveryTimeEntry, IterationDeliveryTime, TaskDeliveryTime } from '../../types/deliveryTime';
import type { Task, TaskDeliveryEvidence } from '../../types/task';
import { DeliveryTimesBlock } from './DeliveryTimesBlock';
import { DeliveryToken } from './DeliveryToken';
import { TaskDeliverySection } from './TaskDeliverySection';

const times = vi.hoisted(() => ({ getForTask: vi.fn(), getForIteration: vi.fn() }));
vi.mock('../../services/deliveryTimeService', () => ({ deliveryTimeService: times }));

const SHA = 'a'.repeat(40);
const MERGE = 'e'.repeat(40);
const PULL = 'https://github.com/example/project/pull/39';

const evidence = (overrides: Partial<TaskDeliveryEvidence> = {}): TaskDeliveryEvidence => ({
    ...deliveryEvidence('approved', { review: { assignment_id: 71 } }),
    submission: { actor_id: 1, run_id: 41, commit_sha: SHA, pull_request: PULL, submitted_at: '2026-12-16T05:23:31Z' },
    checks: { state: 'success', total: 2, observed_at: '2026-12-16T05:30:00Z', counts: { success: 2 } },
    merge: { state: 'merged', target_branch: 'main', merge_commit_sha: MERGE, merged_at: '2026-12-16T06:30:27Z' },
    post_merge_checks: { state: 'failure', counts: { failure: 1, cancelled: 2 }, observed_at: '2026-12-16T06:40:00Z' },
    deployment: {
        state: 'unknown', environments: [
            { environment: 'production', status: 'rolled_back', acceptance_decision: 'accepted', source_revision: 'b'.repeat(40), release_id: 5, deployed_at: '2026-12-16T07:57:00Z' },
            { environment: 'staging', status: 'unknown', reason: 'earlier_revision', acceptance_decision: 'accepted', source_revision: 'c'.repeat(40), release_id: 5, deployed_at: '2026-12-16T08:00:00Z' },
        ],
    },
    next_owner: 'reviewer', last_activity_at: '2026-12-16T07:57:00Z',
    ...overrides,
});

const task = (overrides: Partial<Task> = {}) => ({
    id: 101, title: 'Import holidays', version: 3, project_id: 1, iteration_id: 2, status: 'resolved', is_composite: false,
    delivery_evidence: evidence(), ...overrides,
} as unknown as Task);

const read = (overrides: Partial<TaskDeliveryTime> = {}): TaskDeliveryTime => ({
    task_id: 101, history: 'incomplete', missing: [{ stage: 'main_checks', code: 'truncated' }, { stage: 'deployment', code: 'revision_not_confirmed' }],
    largest_waits: [{ task_id: 101, stage: 'wait', state: 'timed', reason: 'awaiting_merge', seconds: 3900, origin: 'workchord', source: 'workchord', evidence_url: 'https://example.com/holds/3' }],
    open_waits: [{ task_id: 101, stage: 'wait', state: 'unfinished', reason: 'blocked', started_at: '2026-12-16T08:00:00Z', origin: 'workchord', source: 'workchord' }],
    entries: [
        { task_id: 101, stage: 'local_qualification', state: 'timed', outcome: 'passed', revision: 'f'.repeat(40), finished_at: '2026-12-16T05:00:00Z', origin: 'reported', source: 'local-ci', external_id: '1' },
        { task_id: 101, stage: 'local_qualification', state: 'unfinished', revision: SHA, origin: 'reported', source: 'local-ci', external_id: '2' },
        { task_id: 101, stage: 'review', state: 'timed', outcome: 'passed', finished_at: '2026-12-16T05:24:45Z', origin: 'workchord', source: 'workchord', external_id: '71', assignment_id: 71, run_id: 41 },
    ],
    ...overrides,
});

const token = () => document.querySelector<HTMLElement>('[data-delivery-line]');
const shown = () => token()?.querySelector('[aria-hidden="true"]')?.textContent ?? null;
const section = () => document.querySelector<HTMLElement>('[data-delivery-section]')!;
const row = (label: string) => within(section()).getByText(label, { selector: 'dt' }).parentElement!.querySelector('dd')!.textContent!;

// The pages show times in the zone of the browser; here one that is not UTC.
const zone = process.env.TZ;
beforeAll(() => { process.env.TZ = 'Europe/Madrid'; });
afterAll(() => { if (zone === undefined) delete process.env.TZ; else process.env.TZ = zone; });
afterEach(async () => { await act(async () => { await changeAppLanguage('en'); }); });
beforeEach(() => {
    times.getForTask.mockReset();
    times.getForIteration.mockReset();
    times.getForTask.mockResolvedValue(read());
});

describe('the delivery line of a row', () => {
    it('names the worst environment, how many more there are and a seen failure', () => {
        renderWithProviders(<DeliveryToken task={task()} />);
        expect(shown()).toBe('Rolled back: production +1 · after-merge checks not passed');
        const name = `Delivery: ${shown()}. Next: reviewer. Last activity ${localTime('2026-12-16T07:57:00Z', 'en')}.`;
        expect(token()).toHaveAttribute('title', name);
        expect(token()!.querySelector('.sr-only')).toHaveTextContent(name);
        expect(token()!.querySelector('a, button, [tabindex]')).toBeNull();
        expect(localTime('2026-12-16T07:57:00Z', 'en')).toMatch(/8:57.*GMT\+1/);
    });

    it.each([
        ['the note, which names failed checks', 'failure', 'rolled_back', ['truncate', 'whitespace-pre']],
        ['the position, which names a failed deployment', 'pending', 'failed', ['whitespace-nowrap', 'truncate']],
    ] as const)('keeps %s whole where one line is too narrow', (_name, after, status, classes) => {
        renderWithProviders(<DeliveryToken task={task({ delivery_evidence: evidence({ post_merge_checks: { state: after }, deployment: { state: 'unknown', environments: [
            { environment: 'production', status, acceptance_decision: 'blocked', source_revision: MERGE, deployed_at: '2026-12-16T07:57:00Z' }] } }) })} />);
        const [position, note] = Array.from(token()!.querySelector('[aria-hidden="true"]')!.children);
        expect(position).toHaveClass(classes[0]);
        expect(note).toHaveClass(classes[1]);
    });

    it('cuts a long environment name on screen only', () => {
        const long = 'production-europe-west-primary';
        renderWithProviders(<DeliveryToken task={task({ delivery_evidence: evidence({ deployment: { state: 'deployed', environments: [
            { environment: long, status: 'deployed', acceptance_decision: 'accepted', source_revision: MERGE, deployed_at: '2026-12-16T07:57:00Z' }] },
            post_merge_checks: { state: 'success' } }) })} />);
        expect(shown()).toBe('Deployed: production-euro…');
        expect(token()!.getAttribute('title')).toContain(long);
    });

    it('starts with the review state where the chip names something else', () => {
        renderWithProviders(<DeliveryToken reviewHidden task={task({ delivery_evidence: deliveryEvidence('assigned', {
            submission: { actor_id: 1, run_id: 41, commit_sha: SHA, pull_request: PULL }, merge: { state: 'open' }, checks: { state: 'pending' },
        }) })} />);
        expect(shown()).toBe('In review · Not merged · checks running');
    });

    it.each(['canceled', 'superseded', 'postponed'] as const)('says nothing of %s work', state => {
        renderWithProviders(<DeliveryToken task={task({ displayed_state: state })} />);
        expect(token()).toBeNull();
    });

    it.each([
        ['success', 'after-merge checks passed', true],
        ['none', 'no after-merge checks reported', true],
        ['failure', 'after-merge checks not passed', false],
        ['pending', 'after-merge checks running', false],
        ['unknown', 'after-merge checks unknown', false],
    ] as const)('adds to its name, not to the line, what was read for %s checks after the merge', (state, words, said) => {
        const deployment = { state: 'unknown' as const };
        renderWithProviders(<DeliveryToken task={task({ delivery_evidence: evidence({ post_merge_checks: { state }, deployment }) })} />);
        expect(shown()).toBe(`Merged · ${words}`);
        const sentence = 'Only workflow runs on the target branch are read.';
        expect(token()!.getAttribute('title')!.includes(sentence)).toBe(said);
        expect(token()!.querySelector('.sr-only')!.textContent!.includes(sentence)).toBe(said);
    });

    it('does not add it for the checks of the pull request', () => {
        renderWithProviders(<DeliveryToken task={task({ delivery_evidence: evidence({ merge: { state: 'open' }, post_merge_checks: undefined,
            deployment: { state: 'unknown' } }) })} />);
        expect(shown()).toBe('Not merged · checks passed');
        expect(token()!.getAttribute('title')).not.toContain('workflow runs');
    });

    it('reads in Russian', async () => {
        await act(async () => { await changeAppLanguage('ru'); });
        renderWithProviders(<DeliveryToken task={task()} />);
        await waitFor(() => expect(shown()).toBe('Откат: production +1 · после слияния: не пройдены'));
    });

    it('names in Russian what was not verified, and says of checks only that none were found', async () => {
        await act(async () => { await changeAppLanguage('ru'); });
        const deployment = { state: 'unknown' as const, environments: [
            { environment: 'production', status: 'not_verified' as const, acceptance_decision: 'not_run' as const, source_revision: MERGE, deployed_at: '2026-12-16T07:57:00Z' }] };
        renderWithProviders(<DeliveryToken task={task({ delivery_evidence: evidence({ deployment, post_merge_checks: { state: 'none' } }) })} />);
        await waitFor(() => expect(shown()).toBe('Развёртывание не проверено: production · после слияния: выполненных проверок не найдено'));
        cleanup();
        renderWithProviders(<DeliveryToken task={task({ delivery_evidence: evidence({ merge: { state: 'open' }, checks: { state: 'none' },
            post_merge_checks: undefined, deployment: { state: 'unknown' } }) })} />);
        expect(shown()).toBe('Не слито · выполненных проверок не найдено');
    });
});

describe('the delivery section of a task', () => {
    it('lists every stage with the words of the row, its local time and the links to the exact revisions', async () => {
        renderWithProviders(<TaskDeliverySection task={task({ blocked_reason: 'A supplier is missing' })} />);
        await waitFor(() => expect(row('Local checks')).toContain('passed'));
        const local = (value: string) => localTime(value, 'en')!;
        expect(row('Submitted')).toContain(local('2026-12-16T05:23:31Z'));
        expect(row('Hosted checks')).toContain('Passed');
        expect(row('Hosted checks')).toContain('passed: 2');
        expect(row('Review')).toBe(`Passed, waits for closing · ${local('2026-12-16T05:24:45Z')}`);
        expect(row('Merge')).toContain('Merged into main');
        expect(row('Checks after merge')).toContain('Not passed');
        expect(row('Checks after merge')).toContain('failed: 1, cancelled: 2');
        expect(row('Deployment')).toContain(`production: Rolled back · ${local('2026-12-16T07:57:00Z')}`);
        expect(row('Deployment')).toContain('An earlier revision was deployed there again. Read GitHub to compare.');
        expect(row('Next')).toBe('reviewer');
        expect(row('Blocked by')).toBe('A supplier is missing');
        expect(row('Last activity')).toBe(local('2026-12-16T07:57:00Z'));
        const links = Array.from(section().querySelectorAll('a'), link => link.getAttribute('href'));
        expect(links).toContain(PULL);
        expect(links).toContain(`${PULL}/commits/${SHA}`);
        expect(links).toContain(`https://github.com/example/project/commit/${MERGE}`);
        expect(links).toContain('/projects/1/releases/5');
        for (const link of section().querySelectorAll('a')) expect(link.textContent || link.getAttribute('aria-label')).toBeTruthy();
    });

    it('names each local report with its revision and gives no verdict over them', async () => {
        renderWithProviders(<TaskDeliverySection task={task()} />);
        await waitFor(() => expect(row('Local checks')).toContain('another revision'));
        const entries = Array.from(section().querySelectorAll('dd')[0].querySelectorAll('li'), item => item.textContent);
        expect(entries).toHaveLength(2);
        expect(entries[0]).toContain('fffffff (another revision)');
        expect(entries[1]).toBe('local-ci: not finished · aaaaaaa');
    });

    it('names a withdrawn report and one whose times cannot be used as that, not as a result', async () => {
        times.getForTask.mockResolvedValue(read({ entries: [
            { task_id: 101, stage: 'local_qualification', state: 'voided', outcome: 'passed', revision: SHA, origin: 'reported', source: 'local-ci', external_id: '3' },
            { task_id: 101, stage: 'local_qualification', state: 'unknown', outcome: 'failed', revision: SHA, origin: 'reported', source: 'local-ci', external_id: '4' },
        ] }));
        renderWithProviders(<TaskDeliverySection task={task()} />);
        await waitFor(() => expect(row('Local checks')).toContain('withdrawn'));
        expect(row('Local checks')).toContain('times cannot be used');
        expect(row('Local checks')).not.toMatch(/passed|failed/);
    });

    it.each([
        ['work a person resolved', null, 'No submitted revision'],
        ['a submission without a pull request', { actor_id: 1, run_id: 41, commit_sha: SHA }, 'No pull request in this submission'],
        ['a submission without a commit', { actor_id: 1, run_id: 41, pull_request: PULL }, 'submit again with its commit'],
    ] as const)('says what %s lacks, and claims no checks or merge for it', async (_name, submission, words) => {
        renderWithProviders(<TaskDeliverySection task={task({ delivery_evidence: evidence({ submission, merge: { state: 'unknown' },
            checks: { state: 'unknown' }, post_merge_checks: undefined, deployment: { state: 'unknown' } }) })} />);
        await waitFor(() => expect(row('Submitted')).toContain(words));
        expect(section()).not.toHaveTextContent(/Passed \w{7}|Merged into/);
    });

    it('takes the largest waits and what kept the times from being read from the delivery time read', async () => {
        renderWithProviders(<TaskDeliverySection task={task({ blocked_reason: 'A supplier is missing' })} />);
        await waitFor(() => expect(row('Largest waits, all rounds')).toContain('Waiting for the merge: 1 h 5 min'));
        expect(row('Still waiting')).toBe(`Blocked since ${localTime('2026-12-16T08:00:00Z', 'en')}`);
        expect(row('Times incomplete')).toBe('Not all read yet; read GitHub again');
    });

    it('says of a deployment only that none is known to contain the work, also where the release recorded one', async () => {
        // The pull request was never read, so a recorded deployment of a later revision cannot be matched with the work.
        const unread = task({ delivery_evidence: evidence({ merge: { state: 'unknown' }, post_merge_checks: undefined, deployment: { state: 'unknown' } }) });
        renderWithProviders(<TaskDeliverySection task={unread} />);
        await waitFor(() => expect(row('Deployment')).toBe('No deployment known to contain this work'));
        await act(async () => { await changeAppLanguage('ru'); });
        await waitFor(() => expect(row('Развёртывание')).toBe('Нет развёртывания, о котором известно, что оно содержит эту работу'));
    });

    it('keeps every stage when the times cannot be read, and offers the read again', async () => {
        times.getForTask.mockRejectedValue(new Error('refused'));
        renderWithProviders(<TaskDeliverySection task={task()} />);
        await waitFor(() => expect(section()).toHaveTextContent('Delivery times could not be read.'));
        expect(row('Merge')).toContain('Merged into main');
        expect(within(section()).getByRole('button', { name: /retry|try again/i })).toBeInTheDocument();
    });

    it('says of active work only what it has: nothing submitted, its reports and its waits', async () => {
        renderWithProviders(<TaskDeliverySection task={task({ status: 'active', delivery_evidence: undefined })} />);
        await waitFor(() => expect(row('Local checks')).toContain('local-ci'));
        expect(row('Submitted')).toBe('Not yet');
        expect(within(section()).queryByText('Merge', { selector: 'dt' })).toBeNull();
    });

    it.each([
        ['planned work', { status: 'planned', delivery_evidence: undefined }],
        ['a parent task', { is_composite: true }],
        ['canceled work', { displayed_state: 'canceled' }],
        ['resolved work whose evidence is not readable', { delivery_evidence: undefined }],
    ] as const)('is absent for %s', (_name, overrides) => {
        renderWithProviders(<TaskDeliverySection task={task(overrides as unknown as Partial<Task>)} />);
        expect(document.querySelector('[data-delivery-section]')).toBeNull();
        expect(times.getForTask).not.toHaveBeenCalled();
    });

    const RUNS_ONLY = 'Only workflow runs on the target branch are read.';

    it.each([
        ['success', 'Passed'],
        ['none', 'No checks reported'],
    ] as const)('says beside %s checks after the merge that only workflow runs are read', async (state, word) => {
        renderWithProviders(<TaskDeliverySection task={task({ delivery_evidence: evidence({ post_merge_checks: { state } }) })} />);
        await waitFor(() => expect(row('Checks after merge')).toBe(`${word}${RUNS_ONLY}`));
        // Said once, of the checks after the merge, not of those of the pull request.
        expect(row('Hosted checks')).not.toContain(RUNS_ONLY);
        await act(async () => { await changeAppLanguage('ru'); });
        await waitFor(() => expect(row('Проверки после слияния')).toContain('Читаются только запуски рабочих процессов в целевой ветке.'));
    });

    it.each([
        ['failed', { state: 'failure' }],
        ['running', { state: 'pending' }],
        ['unfinished', { state: 'pending', unfinished_long_ago: true }],
        ['unknown', { state: 'unknown' }],
        ['unread', { state: 'not_read' }],
    ] as const)('does not say it beside %s checks after the merge', async (_name, post_merge_checks) => {
        renderWithProviders(<TaskDeliverySection task={task({ delivery_evidence: evidence({ post_merge_checks }) })} />);
        await waitFor(() => expect(row('Local checks')).toContain('local-ci'));
        expect(section()).not.toHaveTextContent(RUNS_ONLY);
    });

    it('tells nothing read from read without a result', async () => {
        renderWithProviders(<TaskDeliverySection task={task({ delivery_evidence: evidence({ post_merge_checks: { state: 'not_read' }, deployment: { state: 'unknown' } }) })} />);
        await waitFor(() => expect(row('Checks after merge')).toBe('Not read'));
        expect(row('Deployment')).toBe('No deployment known to contain this merge');
    });
});

describe('the delivery section beside a task with an earlier round', () => {
    const entry = (stage: string, values: Partial<DeliveryTimeEntry>): DeliveryTimeEntry =>
        ({ task_id: 101, stage, state: 'timed', origin: 'workchord', source: 'workchord', ...values });
    const wait = (reason: string) => entry('wait', { state: 'unfinished', reason, started_at: '2026-12-16T05:00:00Z' });
    // An earlier submission was rejected at 04:00; the one shown was made at 05:23.
    const rejection = entry('review', { outcome: 'failed', finished_at: '2026-12-16T04:00:00Z', assignment_id: 70, run_id: 40, superseded: true });
    const open = { merge: { state: 'open' as const }, post_merge_checks: undefined, deployment: { state: 'unknown' as const } };
    const answer = (overrides: Partial<TaskDeliveryTime>) => times.getForTask.mockResolvedValue(read({
        entries: [], missing: [], open_waits: [], largest_waits: [], submitted_at: '2026-12-16T05:23:31Z', ...overrides,
    }));
    const show = async (values: Partial<Task>) => {
        renderWithProviders(<TaskDeliverySection task={task(values)} />);
        await waitFor(() => expect(row('Local checks')).not.toBe('…'));
    };
    const label = (name: string) => within(section()).queryByText(name, { selector: 'dt' });
    const local = (value: string) => localTime(value, 'en')!;

    it.each([
        ['no reviewer', { state: 'unassigned' }, 'No reviewer assigned'],
        ['an assigned reviewer', { state: 'assigned', assignment_id: 72, reviewer_name: 'Morgan' }, 'Assigned to Morgan'],
        ['a review that no longer counts', { state: 'stale', assignment_id: 72 }, 'The assigned review no longer counts'],
        ['a pass held by a person, which has no recorded time', { state: 'approved', approval_id: 3, approver_kind: 'person' }, 'Passed, waits for the merge'],
        ['a pass whose entry is of the earlier submission', { state: 'approved', assignment_id: 70 }, 'Passed, waits for the merge'],
        ['a pass that another assignment has no entry for yet', { state: 'approved', assignment_id: 74 }, 'Passed, waits for the merge'],
    ] as const)('puts no time of an earlier review beside %s', async (_name, review, words) => {
        answer({ entries: [{ ...rejection, outcome: 'passed' }, entry('review', { state: 'unknown', finished_at: '2026-12-16T04:30:00Z' }),
            entry('review', { outcome: 'passed', finished_at: '2026-12-16T05:35:00Z', assignment_id: 73, run_id: 41 })] });
        await show({ delivery_evidence: evidence({ ...open, review }) });
        expect(row('Review')).toBe(words);
    });

    it('puts the time of the held pass beside it, and the time of the acceptance beside an accepted task', async () => {
        answer({ entries: [rejection, entry('review', { outcome: 'passed', finished_at: '2026-12-16T05:40:00Z', assignment_id: 72, run_id: 41 }),
            entry('review', { state: 'unknown', finished_at: '2026-12-16T07:00:00Z' })] });
        await show({ delivery_evidence: evidence({ ...open, review: { state: 'approved', assignment_id: 72 } }) });
        expect(row('Review')).toBe(`Passed, waits for the merge · ${local('2026-12-16T05:40:00Z')}`);
        cleanup();
        await show({ status: 'closed', accepted_at: '2026-12-16T06:00:00Z', delivery_evidence: evidence({ review: { state: 'accepted' } }) });
        expect(row('Review')).toBe(`Accepted · ${local('2026-12-16T06:00:00Z')}`);
    });

    it('does not say that nothing was reported where the list of reports is cut', async () => {
        answer({ entries_truncated: true });
        await show({});
        expect(row('Local checks')).toBe('Not all records are listed, so reports may be missing');
        cleanup();
        answer({ entries_truncated: true, entries: [entry('local_qualification', { outcome: 'passed', revision: SHA, source: 'local-ci' })] });
        await show({});
        expect(row('Local checks')).toContain('local-ci: passed');
        expect(row('Local checks')).toContain('reports may be missing');
    });

    it('shows neither of two finish times that contradict each other', async () => {
        answer({ entries: [entry('local_qualification', { state: 'unknown', code: 'conflicting_times', finished_at: '2026-12-16T05:00:00Z', source: 'local-ci' })] });
        await show({});
        expect(row('Local checks')).toBe('local-ci: times cannot be used');
    });

    it('waits for no reviewer and no merge where nothing is submitted', async () => {
        answer({ open_waits: [wait('awaiting_review_assignment'), wait('awaiting_merge')], missing: [{ stage: 'preparation', code: 'not_recorded' }] });
        await show({ status: 'active', delivery_evidence: undefined });
        expect(label('Still waiting')).toBeNull();
        expect(label('Times incomplete')).toBeNull();
        cleanup();
        // Work that a person resolved: there is evidence, and no submission.
        await show({ delivery_evidence: evidence({ ...open, submission: null, review: { state: 'unassigned' } }) });
        expect(label('Still waiting')).toBeNull();
        expect(label('Times incomplete')).toBeNull();
    });

    it('waits for a merge only while a pass is held and the pull request is not merged', async () => {
        const held = { state: 'approved' as const, assignment_id: 72, approver_kind: 'agent' as const };
        answer({ open_waits: [wait('awaiting_merge')], missing: [{ stage: 'wait', code: 'unfinished' }],
            entries: [entry('review', { outcome: 'passed', finished_at: '2026-12-16T05:40:00Z', assignment_id: 72, run_id: 41 })] });
        for (const state of ['open', 'draft'] as const) {
            await show({ delivery_evidence: evidence({ ...open, merge: { state }, review: held }) });
            expect(row('Still waiting')).toBe(`Waiting for the merge since ${local('2026-12-16T05:40:00Z')}`);
            cleanup();
        }
        for (const state of ['unknown', 'closed_unmerged', 'head_changed', 'wrong_target', 'merged'] as const) {
            await show({ delivery_evidence: evidence({ ...open, merge: { state }, review: held }) });
            expect(label('Still waiting')).toBeNull();
            cleanup();
        }
        await show({ delivery_evidence: evidence({ ...open, review: { state: 'stale' } }) });
        expect(label('Still waiting')).toBeNull();
        expect(label('Times incomplete')).toBeNull();
    });

    it('starts the wait for the merge with the pass that holds now, not with a canceled one before it', async () => {
        // The read keeps one wait for a pull request, from the first pass; that pass was canceled and the work passed again.
        answer({ open_waits: [entry('wait', { state: 'unfinished', reason: 'awaiting_merge', started_at: '2026-12-16T14:50:00Z' })],
            entries: [entry('review', { outcome: 'passed', finished_at: '2026-12-16T14:50:00Z', assignment_id: 71, run_id: 41 }),
                entry('review', { outcome: 'passed', finished_at: '2026-12-16T20:50:00Z', assignment_id: 72, run_id: 41 })] });
        await show({ delivery_evidence: evidence({ ...open, review: { state: 'approved', assignment_id: 72 } }) });
        expect(row('Review')).toBe(`Passed, waits for the merge · ${local('2026-12-16T20:50:00Z')}`);
        expect(row('Still waiting')).toBe(`Waiting for the merge since ${local('2026-12-16T20:50:00Z')}`);
    });

    it.each([
        ['a person, whose approval time the read does not give', { state: 'approved' as const, approver_kind: 'person' as const }],
        ['an agent without an entry of this attempt', { state: 'approved' as const, assignment_id: 74 }],
    ])('waits for the merge without a time after the pass of %s', async (_name, review) => {
        answer({ open_waits: [wait('awaiting_merge')], entries: [rejection] });
        await show({ delivery_evidence: evidence({ ...open, review }) });
        expect(row('Still waiting')).toBe('Waiting for the merge');
    });

    it('waits for a reviewer without a time, because no read says when a canceled assignment ended', async () => {
        // A reviewer was assigned after the submission and taken off again: the read lists neither, so since the
        // submission would be wrong.
        answer({ open_waits: [entry('wait', { state: 'unfinished', reason: 'awaiting_review_assignment', started_at: '2026-12-16T05:23:31Z' })] });
        await show({ delivery_evidence: evidence({ ...open, review: { state: 'unassigned' } }) });
        expect(row('Still waiting')).toBe('Waiting for a reviewer');
        cleanup();
        answer({});
        await show({ delivery_evidence: evidence({ ...open, review: { state: 'unassigned' } }) });
        expect(row('Still waiting')).toBe('Waiting for a reviewer');
    });

    it('waits for a worker only on Active work that is not blocked or done by hand, and as long as the read says so', async () => {
        const worker = wait('awaiting_worker');
        answer({ open_waits: [worker] });
        await show({ status: 'active', delivery_evidence: undefined });
        expect(row('Still waiting')).toBe(`Waiting for a worker since ${local('2026-12-16T05:00:00Z')}`);
        const submitted = { status: 'resolved' as const, delivery_evidence: evidence({ ...open, review: { state: 'assigned', assignment_id: 72 } }) };
        for (const values of [{ execution_mode: 'manual' as const }, { blocked_reason: 'A supplier is missing' }, submitted]) {
            cleanup();
            await show({ status: 'active', delivery_evidence: undefined, ...values });
            expect(section()).not.toHaveTextContent('Waiting for a worker');
        }
        cleanup();
        answer({});
        await show({ status: 'active', delivery_evidence: undefined });
        expect(label('Still waiting')).toBeNull();
    });

    it('waits as blocked while the task has a blocker, with no time where the read lists no wait for it', async () => {
        answer({ open_waits: [wait('blocked')] });
        await show({ delivery_evidence: evidence({ ...open, review: { state: 'assigned', assignment_id: 72 } }) });
        expect(label('Still waiting')).toBeNull();
        cleanup();
        answer({});
        await show({ blocked_reason: 'A supplier is missing', delivery_evidence: evidence({ ...open, review: { state: 'assigned', assignment_id: 72 } }) });
        expect(row('Still waiting')).toBe('Blocked');
        cleanup();
        answer({ open_waits: [wait('blocked')] });
        await show({ blocked_reason: 'A supplier is missing', status: 'closed', delivery_evidence: evidence({ review: { state: 'unknown' } }) });
        expect(label('Still waiting')).toBeNull();
    });

    it('lists no reported wait: nothing in the present state of a task says that it still lasts', async () => {
        const reported = ['authorization', 'reviewer_availability', 'quota', 'failed_dependency', 'publication_hold', 'queue', 'a_new_wait'];
        answer({ open_waits: reported.map(wait) });
        await show({ delivery_evidence: evidence({ ...open, review: { state: 'assigned', assignment_id: 72, reviewer_name: 'Morgan' } }) });
        expect(label('Still waiting')).toBeNull();
    });

    // What a read lacks of a stage is what that stage's own line shows: a state without a time.
    it.each([
        ['a merge into another branch, whose time the line shows', { merge: { state: 'wrong_target' as const, target_branch: 'develop', merged_at: '2026-12-16T06:30:27Z' } },
            [{ stage: 'merge', code: 'not_recorded' }]],
        ['accepted work after the target branch changed', { review: { state: 'accepted' as const } },
            [{ stage: 'main_checks', code: 'not_recorded_for_revision' }, { stage: 'merge', code: 'not_recorded' }]],
        ['a merged delivery with a listed environment', {}, [{ stage: 'merge', code: 'not_recorded' }, { stage: 'deployment', code: 'revision_not_confirmed' },
            { stage: 'deployment', code: 'other_environment' }, { stage: 'review', code: 'not_recorded' }, { stage: 'ci', code: 'no_pull_request_link' }]],
        ['times of an earlier round', { ...open }, [{ stage: 'ci', code: 'unfinished' }, { stage: 'review', code: 'unknown' }]],
    ] as const)('names no stage as missing beside %s', async (_name, values, missing) => {
        answer({ missing: [...missing], entries: [entry('ci', { state: 'unfinished', revision: 'f'.repeat(40), superseded: true }),
            entry('review', { state: 'unknown', code: 'no_start', finished_at: '2026-12-16T04:00:00Z' })] });
        await show({ delivery_evidence: evidence(values) });
        expect(label('Times incomplete')).toBeNull();
    });

    it.each([
        ['the catch-up limit', 'truncated', 'Not all read yet; read GitHub again'],
        ['a refusal by GitHub', 'rate_limited', 'GitHub refused further reads for now'],
        ['a merge dated before the approval', 'clock_order', 'Some recorded times contradict each other'],
        ['a timeout', 'timeout', 'Could not be read completely'],
        ['a revision GitHub does not know', 'not_found', 'Could not be read completely'],
        ['a code this page does not know', 'a_new_code', 'Could not be read completely'],
    ])('says of %s what kept the times from being read, without a stage', async (_name, code, words) => {
        answer({ missing: [{ stage: 'main_checks', code }, { stage: 'ci', code }] });
        await show({});
        expect(row('Times incomplete')).toBe(words);
    });

    it('says that reports contradict each other, and that the list is cut', async () => {
        answer({ entries: [entry('local_qualification', { state: 'unknown', code: 'finish_before_start', source: 'local-ci' })], entries_truncated: true,
            missing: [{ stage: 'local_qualification', code: 'unknown' }] });
        await show({});
        expect(Array.from(label('Times incomplete')!.parentElement!.querySelectorAll('li'), item => item.textContent))
            .toEqual(['Some recorded times contradict each other', 'Not all records are listed']);
        cleanup();
        answer({ entries: [entry('local_qualification', { state: 'unknown', code: 'conflicting_times', source: 'local-ci' })] });
        await show({});
        expect(row('Times incomplete')).toBe('Some recorded times contradict each other');
    });

    it('says the two last lines in Russian, and of skipped runs only that no run check was found', async () => {
        await act(async () => { await changeAppLanguage('ru'); });
        answer({ open_waits: [wait('awaiting_merge')], missing: [{ stage: 'ci', code: 'rate_limited' }] });
        renderWithProviders(<TaskDeliverySection task={task({ delivery_evidence: evidence({ ...open, review: { state: 'approved', approver_kind: 'person' },
            checks: { state: 'none', total: 2, counts: { skipped: 2 } } }) })} />);
        await waitFor(() => expect(row('Ещё ждут')).toBe('Ожидание слияния'));
        await waitFor(() => expect(row('Сведения о времени неполны')).toBe('GitHub пока отказывает в новых запросах'));
        expect(row('Проверки на сервере')).toContain('Выполненных проверок не найдено');
        expect(row('Проверки на сервере')).toContain('пропущено: 2');
    });
});

describe('the delivery times block', () => {
    const figures: IterationDeliveryTime = {
        iteration_id: 2, tasks_counted: 3,
        first_commit_to_acceptance: { count: 2, median_seconds: 5400, longest_seconds: 90000, unknown: 1, open: 1 },
        acceptance_to_deployment: { count: 0, median_seconds: null, longest_seconds: null, unknown: 0, open: 0 },
        waits: [{ reason: 'awaiting_merge', count: 2, median_seconds: 60, longest_seconds: 120, open: 1 }],
        largest_waits: [{ task_id: 7, stage: 'wait', state: 'timed', reason: 'blocked', seconds: 30, origin: 'workchord', source: 'workchord' }],
        open_waits: [],
    };

    it('reads only when opened, and shows the figures of the read with their sample counts', async () => {
        times.getForIteration.mockResolvedValue(figures);
        renderWithProviders(<DeliveryTimesBlock iterationId={2} />);
        expect(times.getForIteration).not.toHaveBeenCalled();
        const details = document.querySelector('details')!;
        details.open = true;
        fireEvent(details, new Event('toggle'));
        await waitFor(() => expect(details).toHaveTextContent('Median 1 h 30 min, longest 1 d 1 h, from 2 tasks'));
        expect(details).toHaveTextContent('1 still open');
        expect(details).toHaveTextContent('1 cannot be measured');
        expect(details).toHaveTextContent('No finished sample');
        expect(details).toHaveTextContent('Waiting for the merge: Median 1 min, longest 2 min, from 2; not ended yet: 1');
        expect(details).toHaveTextContent('Task 7: Blocked, 30 s');
        expect(screen.queryByText('0 s')).toBeNull();
    });

    it('is absent without an iteration', () => {
        renderWithProviders(<DeliveryTimesBlock iterationId={0} />);
        expect(document.querySelector('details')).toBeNull();
    });
});

import { afterAll, afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { deliveryEvidence } from '../../test/fixtures/deliveryEvidence';
import { changeAppLanguage } from '../../i18n/i18n';
import { localTime } from './deliveryWords';
import type { IterationDeliveryTime, TaskDeliveryTime } from '../../types/deliveryTime';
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
    ...deliveryEvidence('approved'),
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
        { task_id: 101, stage: 'review', state: 'timed', outcome: 'passed', finished_at: '2026-12-16T05:24:45Z', origin: 'workchord', source: 'workchord', external_id: '7' },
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

    it('reads in Russian', async () => {
        await act(async () => { await changeAppLanguage('ru'); });
        renderWithProviders(<DeliveryToken task={task()} />);
        await waitFor(() => expect(shown()).toBe('Откат: production +1 · после слияния: не пройдены'));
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

    it('takes waits and what is missing from the delivery time read, with its own figures', async () => {
        renderWithProviders(<TaskDeliverySection task={task()} />);
        await waitFor(() => expect(row('Largest waits')).toContain('Waiting for the merge: 1 h 5 min'));
        expect(row('Still waiting')).toBe(`Blocked since ${localTime('2026-12-16T08:00:00Z', 'en')}`);
        expect(row('Missing from the history')).toContain('Checks after merge: not all read yet; read GitHub again');
        expect(row('Missing from the history')).toContain('Deployment: no deployment known to contain it');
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

    it('tells nothing read from read without a result', async () => {
        renderWithProviders(<TaskDeliverySection task={task({ delivery_evidence: evidence({ post_merge_checks: { state: 'not_read' }, deployment: { state: 'unknown' } }) })} />);
        await waitFor(() => expect(row('Checks after merge')).toBe('Not read'));
        expect(row('Deployment')).toBe('No deployment known to contain this merge');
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
        expect(details).toHaveTextContent('Waiting for the merge: Median 1 min, longest 2 min, from 2; still waiting: 1');
        expect(details).toHaveTextContent('Task 7: Blocked, 30 s');
        expect(screen.queryByText('0 s')).toBeNull();
    });

    it('is absent without an iteration', () => {
        renderWithProviders(<DeliveryTimesBlock iterationId={0} />);
        expect(document.querySelector('details')).toBeNull();
    });
});

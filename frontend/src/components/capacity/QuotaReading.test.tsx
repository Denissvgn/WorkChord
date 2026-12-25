import { act, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { refreshQuotaReadings } from '../../features/quotaReading';
import { changeAppLanguage } from '../../i18n/i18n';
import { createWorkspaceQueryClient, installWorkspaceQueryPolicy } from '../../features/workspaceQueryPolicy';
import { quotaAdminEnglish } from '../../i18n/quotaAdmin.en';
import { quotaAdminRussian } from '../../i18n/quotaAdmin.ru';
import { callFromAxiosArgs, contractViolations, loadContract } from '../../test/apiContract';
import { eligibleRoutingCandidate, modelAwareRoutingPreview, modelAwareRoutingRoster } from '../../test/fixtures/modelAwareRouting';
import { adminIdentity, confirmedLocalIdentity, memberIdentity } from '../../test/identityFixtures';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import type { AgentModelBinding } from '../../types/agent';
import type { QuotaUtilization, SupplierQuotaIssue } from '../../types/quota';
import type { QuotaObservation, SupplierAccount } from '../../types/supplierQuota';
import type { TeamMember } from '../../types/team';
import { RoutingCandidateComparison } from '../agent/RoutingCandidateComparison';
import { QuotaAccountPanel } from '../team/QuotaAccountPanel';
import { QuotaLedger } from '../team/QuotaLedger';
import { formatReadingTime } from '../team/quotaAdminModel';
import { TaskModelPicker } from '../team/TaskModelPicker';
import { CapacityTable } from './CapacityTable';
import { PlanQuotaWindows } from './PlanQuotaWindows';
import { QuotaReading } from './QuotaReading';
import { QuotaUtilizationPanel } from './QuotaUtilizationPanel';

const http = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn(), put: vi.fn(), patch: vi.fn(), delete: vi.fn() }));
vi.mock('../../services/api', async importOriginal => ({ ...await importOriginal<object>(), default: http }));

const NOW = '2026-12-25T06:00:00Z';
const clock = (minutes: number) => new Date(Date.parse(NOW) + minutes * 60_000).toISOString();

/** A reading taken ten minutes ago that counts for another hour, unless a case says otherwise. */
const reading = (overrides: Partial<QuotaObservation> = {}): QuotaObservation => ({
    state: 'current', reason: 'newer_reading_unknown', confidence: 'measured', source: 'measured', observed_at: clock(-10),
    age_seconds: 600, expires_at: clock(60), resets_at: '2026-12-28T00:00:00Z', window_key: 'weekly', revision: 3,
    next_action: 'none', ...overrides,
});
const paused = () => reading({ state: 'paused', reason: 'session_limited', expires_at: clock(120), next_action: 'wait_for_session' });

const account = (used: number, observation: QuotaObservation): SupplierAccount => ({
    id: 3, key: 'sub', name: 'Team subscription', provider: 'provider', harness: null, kind: 'subscription', quota_unit: 'percent',
    currency: null, billing_cycle_day: null, default_target_utilization_percent: '80', state: 'active', created_by: 'person',
    revision: 4, created_at: NOW, updated_at: NOW, amounts_visible: true, flagged_runs: null, min_reservation: null,
    cost_limits: null, dispatch_holds: [],
    actors: [
        { id: 12, name: 'builder', display_name: 'Builder', enabled: true },
        { id: 13, name: 'writer', display_name: 'Writer', enabled: true },
    ],
    windows: [{
        key: 'weekly', applies_to: [], limit: '100', revision: 2, observation,
        state: {
            starts_at: '2026-12-21T00:00:00Z', resets_at: '2026-12-28T00:00:00Z', used: String(used), estimated: '0', reserved: '0',
            remaining: String(100 - used), used_percent: String(used), remaining_percent: String(100 - used), source: 'measured',
            observed_at: observation.observed_at, age_seconds: observation.age_seconds, stale: false, reset_pending: false, revision: 3,
        },
    }],
});

const row = (observation: QuotaObservation): QuotaUtilization => ({
    account_id: 3, account_key: 'sub', account_name: 'Team subscription', account_kind: 'subscription', quota_unit: 'percent',
    currency: null, catalog_entry_id: 11, catalog_key: 'code.suite', team_member_ids: [2], status: 'available', reason: null,
    target_percent: '100', target_source: 'default', target_revision: null, utilization_percent: '80', binding_window: 'weekly',
    capacity_hours: '20', available_hours: '16', planned_hours: '8', unknown_effort_task_count: 0, pace_hours: '40', limited_by: 'quota',
    observation,
});

const member = (id: number, name: string): TeamMember => ({
    id, iteration_id: 9, profile_id: id + 100, name, position: 'Developer', email: '', availability_percent: 100,
    professionalism_coefficient: 1, operational_utilization: 20, vacations: [],
    profile: { id: id + 100, display_name: name, profile_kind: 'agent', skills: [] },
} as unknown as TeamMember);

const agentCapacity = (observation: QuotaObservation, catalogKey = 'code.suite') => ({
    calendar_year: 2026, days: [], capacity_basis: 'supplier_quota',
    supplier_quota: { actor_id: 12, account_id: 3, catalog_key: catalogKey, observation },
});

const agentTable = (ids: number[], account = reading()) => <CapacityTable members={ids.map(id => member(id, `Agent ${id}`))} workloads={[]}
    onEdit={vi.fn()} onTimeOff={vi.fn()} onRemove={vi.fn()} removing={false}
    quota={new Map(ids.map(id => [id, row(account)]))} />;

const profileReads = () => http.get.mock.calls.filter(([url]) => String(url).startsWith('/team-member-profiles/')).length;
const answer = <T,>(data: T) => Promise.resolve({ data });
const group = (subject: string) => screen.findByRole('group', { name: `Supplier quota reading: ${subject}` });
const shown = (observation: QuotaObservation | null | undefined, identity = confirmedLocalIdentity(), onQuotas = false) => renderWithProviders(
    <QuotaReading observation={observation} receivedAt={Date.now()} subject="Builder" accountId={3} onQuotas={onQuotas} />, { identity });
const later = (minutes: number) => act(async () => { await vi.advanceTimersByTimeAsync(minutes * 60_000); });
const visibility = (state: 'hidden' | 'visible') => Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => state });

const contracts = [loadContract('client-contract-v1'), loadContract('admin-client-contract-v1')];

beforeEach(async () => {
    await changeAppLanguage('en');
    vi.useFakeTimers({ shouldAdvanceTime: true });
    vi.setSystemTime(new Date(NOW));
    Object.values(http).forEach(mock => mock.mockReset());
});
afterEach(() => {
    vi.useRealTimers();
    visibility('visible');
    // Every read the screens made is one the server declares, and none of them changes anything.
    for (const args of http.get.mock.calls) {
        const call = callFromAxiosArgs('get', args);
        expect(contracts.map(contract => contractViolations(contract, call)), call.url).toContainEqual([]);
    }
    for (const write of [http.post, http.put, http.patch, http.delete]) expect(write).not.toHaveBeenCalled();
});

describe('what a supplier reading says', () => {
    it('gives state, saved time, age, confidence, the time it counts until and the reset apart from each other', () => {
        shown(reading());
        const block = screen.getByRole('group');
        expect(block).toHaveTextContent('Reading current · percent of the window, measured by the agent');
        expect(block).toHaveTextContent('Saved reading from 10 minutes ago:');
        expect(within(block).getByText(/Counts until/).querySelector('time')).toHaveAttribute('datetime', clock(60));
        expect(within(block).getByText(/Window resets/).querySelector('time')).toHaveAttribute('datetime', '2026-12-28T00:00:00Z');
        expect(block).toHaveTextContent('WorkChord cannot know whether the provider shows more use since this reading.');
    });

    it('lets the age grow while the page is open', async () => {
        shown(reading({ expires_at: clock(600) }));
        await later(61);
        expect(screen.getByRole('group')).toHaveTextContent('Saved reading from 1 hour ago:');
    });

    it.each([
        ['missing evidence is not known', null, 'Reading not known', 'Do not treat it as current.'],
        ['a reader without access', reading({ state: 'restricted', reason: null, confidence: 'none', source: null, observed_at: null,
            age_seconds: null, expires_at: null, resets_at: null, window_key: null, revision: null }), 'Quota evidence hidden from you', 'Ask someone with planning access about the quota.'],
        ['approved free local work', reading({ state: 'not_applicable', reason: 'free_local', confidence: 'none', source: null, observed_at: null,
            age_seconds: null, expires_at: null, resets_at: null, window_key: null, revision: null }), 'No supplier limit', 'Approved free local work: no subscription window.'],
    ])('shows no time for %s', (_case, observation, state, words) => {
        shown(observation);
        const block = screen.getByRole('group');
        expect(block).toHaveTextContent(state);
        expect(block).toHaveTextContent(words);
        expect(block.querySelector('time')).toBeNull();
        expect(block).not.toHaveTextContent('Reading current');
    });

    it('words an API account by its own booked costs and limit, not by a provider reading', () => {
        const booked = reading({ reason: null, confidence: 'booked', source: null, observed_at: null, age_seconds: null,
            expires_at: null, resets_at: '2027-01-01T00:00:00Z', window_key: 'month' });
        const view = shown(booked);
        expect(screen.getByRole('group')).toHaveTextContent('Within the cost limit · money, from WorkChord’s own cost bookings');
        expect(screen.getByRole('group')).toHaveTextContent('Cost total resets');
        expect(screen.getByRole('group')).toHaveTextContent('No provider reading is needed.');
        view.unmount();
        shown({ ...booked, state: 'exhausted', reason: 'agent_cost_allocation_reached', next_action: 'review_cost_limit' });
        expect(screen.getByRole('group')).toHaveTextContent('The cost total or the agent’s share has no room for new work. Dispatch of new work is on hold.');
        expect(screen.getByRole('group')).toHaveTextContent('the PM asks an admin to review');
        expect(screen.getByRole('group').querySelector('code')).toBeNull();
    });

    it('says which decision waits for a paused agent, until when, and who acts next', () => {
        shown(paused());
        const block = screen.getByRole('group');
        expect(within(block).getByText(/Session limit ends/).querySelector('time')).toHaveAttribute('datetime', clock(120));
        expect(block).toHaveTextContent('Dispatch to this agent is on hold until');
        expect(block).toHaveTextContent('This limit holds no other agent, and the account’s reading can still be current.');
        expect(block).toHaveTextContent('the worker waits for the limit to end');
        expect(block.querySelector('code')).toHaveTextContent('workchord-iteration quota-check --report');
    });

    it('asks for a new reading after a reset and takes the first one as current', () => {
        const observation = reading({ state: 'reset', reason: 'quota_window_reset', confidence: 'assumed', source: 'window_reset',
            observed_at: null, age_seconds: null, expires_at: null, next_action: 'report_reading' });
        const view = shown(observation);
        expect(screen.getByRole('group')).toHaveTextContent('Not read since the reset');
        expect(screen.getByRole('group')).toHaveTextContent('Next reset, assumed');
        expect(screen.getByRole('group')).toHaveTextContent('Dispatch of new work is on hold until a new reading.');
        expect(screen.getByRole('link', { name: 'Open quotas' })).toHaveAttribute('href', '/team?tab=quotas&accountId=3');
        view.rerender(<QuotaReading observation={reading({ observed_at: clock(0), age_seconds: 0, revision: 4 })}
            receivedAt={Date.now()} subject="Builder" />);
        expect(screen.getByRole('group')).toHaveTextContent('Reading current');
        expect(screen.getByRole('group')).toHaveTextContent('Saved reading from 0 minutes ago:');
    });

    it.each([
        'current', 'expired', 'reset', 'unavailable', 'exhausted', 'paused',
    ] as const)('gives a reader who may not write no link and no command for a %s reading, only whom to ask', state => {
        shown(reading({ state, next_action: state === 'current' ? 'none' : state === 'paused' ? 'wait_for_session' : 'report_reading' }), memberIdentity());
        const block = screen.getByRole('group');
        expect(within(block).queryByRole('link')).toBeNull();
        expect(within(block).queryByRole('button')).toBeNull();
        expect(block).not.toHaveTextContent('quota-check');
        expect(block).toHaveTextContent(/admin|PM/);
    });

    it.each([
        // Both sessions read the admin view, so only their being read-only keeps the link and the command away.
        ['an agent’s browser session', memberIdentity({ admin: true, workspace_role: null, principal: { id: 4, kind: 'agent', display_name: 'Reader agent' },
            agent_admin_session: { actor_id: 4, expires_at: '2030-01-01T00:00:00Z', renewable: false } })],
        ['a read-only session', adminIdentity({ access: 'observe' })],
    ])('gives %s no link and no command for any step', (_case, identity) => {
        for (const observation of [reading(), reading({ state: 'expired', reason: 'quota_reading_expired', next_action: 'report_reading' })]) {
            const view = shown(observation, identity);
            const block = screen.getByRole('group');
            expect(within(block).queryByRole('link')).toBeNull();
            expect(block.querySelector('code')).toBeNull();
            expect(block).toHaveTextContent(/admin/);
            view.unmount();
        }
    });

    it('reads in Russian with the same facts', async () => {
        await changeAppLanguage('ru');
        shown(paused());
        const block = screen.getByRole('group', { name: 'Показание квоты поставщика: Builder' });
        expect(block).toHaveTextContent('Действует лимит сессии');
        expect(block).toHaveTextContent('Сохранённое показание, 10 минут назад:');
        expect(block).toHaveTextContent('Отправка работы этому агенту приостановлена до');
        expect(block).toHaveTextContent('Лимит сессии закончится');
    });

    it('has words in both languages for every value the server contract declares', () => {
        const schema = contracts[0].components.schemas.QuotaObservation.properties!;
        const values = (name: string) => (schema[name].enum ?? schema[name].anyOf?.flatMap(option => option.enum ?? [])) as string[];
        const reasons = ['quota_not_measured', 'supplier_account_disabled', 'supplier_account_not_set', 'supplier_account_unlinked',
            'supplier_account_ambiguous', 'window_not_applicable', 'model_binding_missing', 'quota_local_approval_required',
            'agent_cost_allocation_missing', 'free_local', 'local_model'];
        for (const texts of [quotaAdminEnglish.reading, quotaAdminRussian.reading]) {
            expect(Object.keys(texts.state)).toEqual(expect.arrayContaining(values('state')));
            expect(Object.keys(texts.confidence)).toEqual(expect.arrayContaining(values('confidence').filter(value => value !== 'none')));
            const actions = values('next_action').filter(value => value !== 'none');
            expect(Object.keys(texts.next)).toEqual(expect.arrayContaining(actions));
            expect(Object.keys(texts.ask)).toEqual(expect.arrayContaining(actions));
            expect(Object.keys(texts.reason)).toEqual(expect.arrayContaining(reasons));
        }
        // The cases above are built as the contract declares an observation.
        expect(Object.keys(reading()).sort()).toEqual(Object.keys(schema).sort());
    });
});

describe('a reading that runs out while the page is open', () => {
    beforeEach(() => { http.get.mockImplementation(() => answer(agentCapacity(reading()))); });
    /** Runs out before the first slow re-read of a row, so that what is counted is the page's own question. */
    const short = () => reading({ expires_at: clock(1) });

    const open = async (ids = [1, 2, 3]) => {
        const queryClient = createTestQueryClient();
        const asks = vi.spyOn(queryClient, 'invalidateQueries');
        renderWithProviders(agentTable(ids), { queryClient });
        await waitFor(() => expect(screen.getAllByText('Reading current')).toHaveLength(ids.length));
        return asks;
    };
    const profileAsks = (asks: Awaited<ReturnType<typeof open>>) => asks.mock.calls.filter(([filters]) => filters?.queryKey?.[0] === 'profile-capacity').length;

    it.each([
        // A server whose clock has one second left still calls the reading current, then it runs out once more.
        ['the same', () => answer(agentCapacity(reading({ expires_at: clock(1), age_seconds: 659 })))],
        ['an error', () => Promise.reject({ response: { status: 403, data: {} } })],
        ['late', () => new Promise<never>(() => undefined)],
    ])('stops saying current and asks once, also when the answer is %s', async (_case, next) => {
        http.get.mockImplementation(() => answer(agentCapacity(short())));
        const asks = await open();
        http.get.mockImplementation(next);
        // In two steps, so that the answer to the question is on screen before its own time passes.
        await later(1.1);
        await later(0.6);
        await waitFor(() => expect(screen.getAllByText('Validity ended, not confirmed')).toHaveLength(3));
        expect(screen.queryAllByText('Reading current')).toHaveLength(0);
        // One request for each row's own read, not one for each row that noticed.
        expect(profileReads()).toBe(6);
        await later(30);
        expect(profileAsks(asks)).toBe(1);
    });

    it('asks a hidden tab only when it is seen again', async () => {
        const asks = await open();
        visibility('hidden');
        await later(61);
        expect(profileAsks(asks)).toBe(0);
        visibility('visible');
        act(() => { document.dispatchEvent(new Event('visibilitychange')); });
        expect(profileAsks(asks)).toBe(1);
        act(() => { document.dispatchEvent(new Event('visibilitychange')); });
        expect(profileAsks(asks)).toBe(1);
    });

    it('takes the next reading the server gives', async () => {
        http.get.mockImplementation(() => answer(agentCapacity(short())));
        await open([1]);
        http.get.mockImplementation(() => answer(agentCapacity(reading({ state: 'expired', reason: 'quota_reading_expired',
            expires_at: clock(1), age_seconds: 660, next_action: 'report_reading' }))));
        // Before the first slow re-read, so that only the page's own question can have brought the answer.
        await later(1.1);
        expect(await screen.findByText('Reading too old')).toBeVisible();
    });

    it.each([['ahead', 120], ['behind', -120]])('counts the time left on the server’s clock when the device clock is %s', async (_case, minutes) => {
        vi.setSystemTime(new Date(clock(minutes)));
        shown(reading());
        expect(screen.getByRole('group')).toHaveTextContent('Reading current');
        await later(59);
        expect(screen.getByRole('group')).toHaveTextContent('Reading current');
        await later(2);
        expect(screen.getByRole('group')).toHaveTextContent('Validity ended, not confirmed');
    });
});

describe('the slow re-read of the agent rows', () => {
    let stop: () => void = () => undefined;
    beforeEach(() => { http.get.mockImplementation(() => answer(agentCapacity(reading({ expires_at: clock(600) })))); });
    afterEach(() => stop());

    /** Under the query client of the app, whose live policy reads profile capacity every 30 seconds by default. */
    const open = async (table = agentTable([2]), ids = [2]) => {
        const queryClient = createWorkspaceQueryClient('test');
        stop = installWorkspaceQueryPolicy(queryClient);
        const view = renderWithProviders(table, { queryClient });
        await waitFor(() => expect(screen.getAllByRole('group', { name: /^Supplier quota reading:/ })).toHaveLength(ids.length));
        return view;
    };
    const seconds = (count: number) => later(count / 60);

    it('reads each row every two minutes and never faster while the page is seen', async () => {
        await open();
        await seconds(110);
        expect(profileReads()).toBe(1);
        await seconds(20);
        expect(profileReads()).toBe(2);
        await seconds(100);
        expect(profileReads()).toBe(2);
        await seconds(20);
        expect(profileReads()).toBe(3);
    });

    it('shows a session limit that starts while the page is open', async () => {
        await open();
        http.get.mockImplementation(() => answer(agentCapacity(paused())));
        await seconds(130);
        expect(await group('Agent 2 · code.suite')).toHaveTextContent('Session limit running');
    });

    it('asks nothing while the page is hidden', async () => {
        await open();
        visibility('hidden');
        act(() => { document.dispatchEvent(new Event('visibilitychange')); });
        await later(10);
        expect(profileReads()).toBe(1);
    });

    it('asks once for each of many rows in two minutes', async () => {
        const ids = [1, 2, 3, 4, 5];
        await open(agentTable(ids), ids);
        expect(profileReads()).toBe(5);
        await seconds(130);
        expect(profileReads()).toBe(10);
        await seconds(120);
        expect(profileReads()).toBe(15);
    });

    it('does not ask a failing server faster', async () => {
        await open();
        http.get.mockImplementation(() => Promise.reject({ response: { status: 500, data: {} } }));
        await seconds(130);
        expect(profileReads()).toBe(2);
        await seconds(120);
        expect(profileReads()).toBe(3);
        // The last answer stays on screen.
        expect(await group('Agent 2 · code.suite')).toHaveTextContent('Reading current');
    });

    it('retries a first read that fails as other reads do, then only every two minutes', async () => {
        http.get.mockImplementation(() => Promise.reject({ response: { status: 500, data: {} } }));
        const queryClient = createWorkspaceQueryClient('test');
        stop = installWorkspaceQueryPolicy(queryClient);
        renderWithProviders(agentTable([2]), { queryClient });
        await seconds(30);
        expect(profileReads()).toBe(4);
        await seconds(120);
        expect(profileReads()).toBe(5);
        await seconds(120);
        expect(profileReads()).toBe(6);
    });

    it.each([401, 403])('stops after a read is refused with %s', async status => {
        await open();
        http.get.mockImplementation(() => Promise.reject({ response: { status, data: {} } }));
        await seconds(130);
        await later(10);
        expect(profileReads()).toBe(2);
    });

    it('asks nothing again for an agent whose answer names no supplier account', async () => {
        http.get.mockImplementation(() => answer({ calendar_year: 2026, days: [], capacity_basis: 'days', supplier_quota: null }));
        await open();
        await later(10);
        expect(profileReads()).toBe(1);
    });

    it('asks nothing for a row that plans by days', async () => {
        const queryClient = createWorkspaceQueryClient('test');
        stop = installWorkspaceQueryPolicy(queryClient);
        renderWithProviders(<CapacityTable members={[member(2, 'Agent 2')]} workloads={[]} onEdit={vi.fn()} onTimeOff={vi.fn()}
            onRemove={vi.fn()} removing={false} />, { queryClient });
        await later(10);
        expect(profileReads()).toBe(0);
    });
});

describe('the screens of a planner and a dispatcher', () => {
    it('keeps the saved 23 percent until a newer figure is recorded, then shows the new one and its time', async () => {
        http.get.mockImplementation(() => answer([account(23, reading())]));
        const { user, queryClient } = renderWithProviders(<PlanQuotaWindows id={3} name="Team subscription" />, { identity: confirmedLocalIdentity() });
        await user.click(screen.getByRole('button', { name: /Current usage and reset/ }));
        expect(await screen.findByTestId('quota-window-remaining-weekly')).toHaveTextContent('Used 23%, remaining 77%');
        const block = await group('Team subscription · weekly');
        expect(block).toHaveTextContent('A newer figure counts once it is recorded');
        http.get.mockImplementation(() => answer([account(24, reading({ observed_at: clock(-1), age_seconds: 60, revision: 4 }))]));
        // The provider already shows 24; nothing changes here before WorkChord is told.
        expect(screen.getByTestId('quota-window-remaining-weekly')).toHaveTextContent('Used 23%');
        await act(async () => { await refreshQuotaReadings(queryClient); });
        await waitFor(() => expect(screen.getByTestId('quota-window-remaining-weekly')).toHaveTextContent('Used 24%, remaining 76%'));
        expect(block).toHaveTextContent('Saved reading from 1 minute ago:');
    });

    it('marks a reading that did not count in the ledger and keeps the saved figure', async () => {
        http.get.mockImplementation(() => answer({ has_more: false, limit: 50, items: [{
            id: 41, window_key: 'weekly', kind: 'observation', amount: '0', used_after: '23', estimate: false, actor_id: 12,
            details: { superseded: true, superseded_reason: 'possible_session_window', used_percent: '5' }, created_at: NOW,
        }] }));
        const { user } = renderWithProviders(<QuotaLedger account={account(23, reading())} />, { identity: confirmedLocalIdentity() });
        await user.click(screen.getByRole('button', { name: 'Show ledger' }));
        const entry = await screen.findByTestId('quota-ledger-entry');
        expect(entry).toHaveTextContent('Did not count. It sent 5% used; the saved figure stays. It could be a session window.');
        expect(entry).toHaveTextContent('→ 23%');
        expect(entry).not.toHaveTextContent('0% →');
    });

    it('shows two agents of one account their own state from the same account reading', async () => {
        http.get.mockImplementation((url: string) => answer(url === '/supplier-capacity' ? { computed_at: NOW, models: [], agents: [
            { actor_id: 12, status: 'available', account_id: 3, catalog_key: 'code.suite', observation: paused() },
            { actor_id: 13, status: 'available', account_id: 3, catalog_key: 'code.suite', observation: reading() },
        ] } : []));
        renderWithProviders(<QuotaAccountPanel account={account(23, reading())} accounts={[]} canEdit={false} now={Date.now()} />,
            { identity: memberIdentity() });
        const waiting = await group('Builder (builder) · code.suite');
        expect(waiting).toHaveTextContent('Session limit running');
        expect(waiting).toHaveTextContent('Dispatch to this agent is on hold until');
        expect(waiting).toHaveTextContent('Ask the PM about the work.');
        expect(await group('Writer (writer) · code.suite')).toHaveTextContent('Reading current · 10 minutes ago · Window resets');
        expect(screen.queryByRole('button', { name: 'Enter an observed quota' })).toBeNull();
        expect(screen.queryByRole('link', { name: 'Open quotas' })).toBeNull();
    });

    it('lets a plan row of the account stay current while the agent row waits, and says why', async () => {
        http.get.mockImplementation(() => answer(agentCapacity(paused())));
        renderWithProviders(<><QuotaUtilizationPanel quota={[row(reading())]} issues={[]} receivedAt={Date.now()} />{agentTable([2])}</>);
        expect(await group('Team subscription · code.suite')).toHaveTextContent('Reading current');
        const agent = await group('Agent 2 · code.suite');
        expect(agent).toHaveTextContent('Session limit running');
        expect(agent).toHaveTextContent('Dispatch to this agent is on hold until');
        expect(screen.getByText(/An agent’s own session limit shows on the agent’s row below/)).toBeVisible();
    });

    const unmeasured = reading({ state: 'unavailable', reason: 'quota_not_measured', confidence: 'none', source: null,
        observed_at: null, age_seconds: null, expires_at: null, resets_at: null, revision: null, next_action: 'report_reading' });
    it.each([
        ['a current reading', reading(), 'Reading current · 10 minutes ago · Window resets'],
        ['booked cost within its limit', reading({ confidence: 'booked', source: null, observed_at: null, age_seconds: null,
            expires_at: null, window_key: 'month' }), 'Within the cost limit · Cost total resets'],
        ['free local work', reading({ state: 'not_applicable', reason: 'free_local', confidence: 'none', source: null, observed_at: null,
            age_seconds: null, expires_at: null, resets_at: null }), 'No supplier limit'],
    ])('keeps an agent row to one line for %s', async (_case, observation, line) => {
        http.get.mockImplementation(() => answer(agentCapacity(observation)));
        renderWithProviders(agentTable([2]), { identity: confirmedLocalIdentity() });
        const block = await group('Agent 2 · code.suite');
        expect(block.textContent).toContain(line);
        expect(block.querySelector('p')).toBeNull();
        expect(within(block).queryByRole('link')).toBeNull();
    });

    it.each([
        ['a session limit', () => paused(), 'Dispatch to this agent is on hold until'],
        ['a missing reading', () => unmeasured, 'No reading was ever recorded.'],
        ['an expired reading', () => reading({ state: 'expired', reason: 'quota_reading_expired', next_action: 'report_reading' }), 'on hold until a new reading'],
        ['no evidence at all', () => null, 'Do not treat it as current.'],
    ])('keeps an agent row in full for %s', async (_case, observation, words) => {
        http.get.mockImplementation(() => answer({ ...agentCapacity(reading()), supplier_quota: observation()
            ? agentCapacity(observation()!).supplier_quota : null }));
        renderWithProviders(agentTable([2]));
        expect(await group('Agent 2 · code.suite')).toHaveTextContent(words);
    });

    it('turns an agent row from one line into full words when its answer runs out', async () => {
        http.get.mockImplementation(() => answer(agentCapacity(reading())));
        renderWithProviders(agentTable([2]));
        const block = await group('Agent 2 · code.suite');
        expect(block.querySelector('p')).toBeNull();
        http.get.mockImplementation(() => new Promise<never>(() => undefined));
        await later(61);
        await waitFor(async () => expect(await group('Agent 2 · code.suite')).toHaveTextContent('do not treat this reading as current'));
    });

    it('says the same time on the session limit pill, the hold banner and the readings beside them', async () => {
        const until = clock(120);
        const held = reading({ state: 'exhausted', reason: 'supplier_quota_exhausted', expires_at: until, resets_at: until,
            next_action: 'wait_for_reset' });
        http.get.mockImplementation((url: string) => answer(url === '/supplier-capacity' ? { computed_at: NOW, models: [], agents: [
            { actor_id: 12, status: 'available', account_id: 3, catalog_key: 'code.suite', observation: paused() },
        ] } : []));
        const base = account(100, held);
        renderWithProviders(<QuotaAccountPanel account={{ ...base,
            actors: [{ ...base.actors[0], session_limited_until: until }],
            dispatch_holds: [{ id: 1, reason: 'weekly_exhausted', window_key: 'weekly', applies_to: [], used_percent: '100', resets_at: until, since: NOW }] }}
            accounts={[]} canEdit={false} now={Date.now()} />);
        const said = (element: HTMLElement, after: string) => element.textContent!.split(after)[1];
        const time = formatReadingTime(until, 'en');
        const agent = await group('Builder (builder) · code.suite');
        expect(said(screen.getByText(/^Session limit until/), 'Session limit until ')).toBe(time);
        expect(within(agent).getByText(/Session limit ends/).textContent).toContain(time);
        expect(screen.getByTestId('quota-hold-banner')).toHaveTextContent(`until ${time}: the weekly window was used up.`);
        const window = screen.getByRole('group', { name: 'Supplier quota reading: Team subscription · weekly' });
        expect(within(window).getByText(`Dispatch of new work is on hold until the window resets, ${time}. Then a new reading is needed.`)).toBeVisible();
        // The sentence holds the time, so no second line repeats it.
        expect(within(window).queryByText(/^Work on hold until/)).toBeNull();
    });

    // The same words serve a hold that ends at the window's reset and one left over from a week that was reset early.
    const banners = {
        en: (at: string) => `No new work goes to this account’s agents until ${at}: the weekly window was used up.`,
        ru: (at: string) => `Новая работа агентам этого аккаунта не выдаётся до ${at}: окно weekly было исчерпано.`,
    };
    it.each([
        ['en', 'ends at the window’s reset', '2026-12-28T00:00:00Z', 100],
        ['en', 'is left over from an early reset', '2027-01-04T00:00:00Z', 10],
        ['ru', 'ends at the window’s reset', '2026-12-28T00:00:00Z', 100],
        ['ru', 'is left over from an early reset', '2027-01-04T00:00:00Z', 10],
    ] as const)('names only the end of a hold in the account banner, in %s, when the hold %s', async (language, _case, windowReset, used) => {
        await changeAppLanguage(language);
        const until = '2026-12-28T00:00:00Z';
        const base = account(used, reading({ state: 'exhausted', reason: 'supplier_quota_exhausted', expires_at: until,
            resets_at: windowReset, next_action: 'wait_for_reset' }));
        http.get.mockImplementation(() => answer({ computed_at: NOW, models: [], agents: [] }));
        renderWithProviders(<QuotaAccountPanel account={{ ...base,
            windows: [{ ...base.windows[0], state: { ...base.windows[0].state!, resets_at: windowReset } }],
            dispatch_holds: [{ id: 1, reason: 'weekly_exhausted', window_key: 'weekly', applies_to: [], used_percent: '100', resets_at: until, since: NOW }] }}
            accounts={[]} canEdit={false} now={Date.now()} />);
        expect(screen.getByTestId('quota-hold-banner').textContent).toBe(banners[language](formatReadingTime(until, language)));
    });

    it('shows a finding with the reading behind it', () => {
        const issue: SupplierQuotaIssue = { code: 'supplier_quota_drift', message_key: 'supplier_quota_drift', account_id: 3,
            account_key: 'sub', account_name: 'Team subscription', catalog_key: null, window_key: 'weekly', quota_unit: 'percent',
            params: { supplier: 'Team subscription', quota_unit: 'percent', window: 'weekly' },
            observation: reading({ state: 'exhausted', reason: 'supplier_quota_exhausted', expires_at: clock(90), next_action: 'wait_for_reset' }) };
        renderWithProviders(<QuotaUtilizationPanel quota={[]} issues={[issue]} receivedAt={Date.now()} />);
        expect(screen.getByRole('group', { name: 'Supplier quota reading: Team subscription · weekly' }))
            .toHaveTextContent('Quota used up · 10 minutes ago · Work on hold until');
    });

    it('reads an agent row again at once when the plan shows another account reading', async () => {
        http.get.mockImplementation(() => answer(agentCapacity(reading())));
        const queryClient = createWorkspaceQueryClient('test');
        const stop = installWorkspaceQueryPolicy(queryClient);
        const view = renderWithProviders(agentTable([2]), { queryClient });
        await group('Agent 2 · code.suite');
        await later(1);
        expect(profileReads()).toBe(1);
        http.get.mockImplementation(() => answer(agentCapacity(reading({ observed_at: clock(0), age_seconds: 60, revision: 4 }))));
        view.rerender(agentTable([2], reading({ observed_at: clock(0), revision: 4 })));
        await waitFor(async () => expect(await group('Agent 2 · code.suite')).toHaveTextContent('1 minute ago'));
        expect(profileReads()).toBe(2);
        view.unmount();
        stop();
    });

    it('reads an account’s agents again when the account list shows a session limit', async () => {
        let observation = reading();
        http.get.mockImplementation((url: string) => answer(url === '/supplier-capacity' ? { computed_at: NOW, models: [], agents: [
            { actor_id: 12, status: 'available', account_id: 3, catalog_key: 'code.suite', observation },
        ] } : []));
        const panel = (value: SupplierAccount) => <QuotaAccountPanel account={value} accounts={[]} canEdit={false} now={Date.now()} />;
        const before = account(23, reading());
        const view = renderWithProviders(panel(before), { identity: memberIdentity() });
        expect(await group('Builder (builder) · code.suite')).toHaveTextContent('Reading current');
        observation = paused();
        view.rerender(panel({ ...before, actors: [{ ...before.actors[0], session_limited_until: clock(120) }, before.actors[1]] }));
        await waitFor(async () => expect(await group('Builder (builder) · code.suite')).toHaveTextContent('Session limit running'));
    });

    it.each([
        ['another model', agentCapacity(reading(), 'another.model')],
        ['another account', { ...agentCapacity(reading()), supplier_quota: { ...agentCapacity(reading()).supplier_quota, account_id: 4 } }],
    ])('does not take an answer about %s for the agent’s row', async (_case, other) => {
        http.get.mockImplementation(() => answer(other));
        renderWithProviders(agentTable([2]));
        expect(await group('Agent 2 · code.suite')).toHaveTextContent('Reading not known');
    });

    const candidate = eligibleRoutingCandidate;
    const binding = (overrides: Partial<AgentModelBinding>) => ({
        id: candidate.model_binding_id, actor_id: candidate.actor_id, model_catalog_id: candidate.model_catalog_id,
        capacity: { status: 'available', reason: null, observation: reading() }, ...overrides,
    } as AgentModelBinding);

    it.each([
        ['its own agent and model', {}, 'Reading current'],
        ['another model of that agent', { model_catalog_id: candidate.model_catalog_id + 1 }, 'Reading not known'],
        ['another agent', { actor_id: candidate.actor_id + 1 }, 'Reading not known'],
    ])('gives a routing candidate the reading of %s only', (_case, change, state) => {
        renderWithProviders(<RoutingCandidateComparison preview={modelAwareRoutingPreview} roster={modelAwareRoutingRoster}
            selectedCandidateKey={null} onSelectCandidate={vi.fn()} bindings={[binding(change)]} bindingsReceivedAt={Date.now()} />);
        expect(screen.getByRole('group', { name: /^Supplier quota reading:/ })).toHaveTextContent(state);
    });

    const option = {
        actor_id: 12, actor_name: 'Agent 2', binding_id: 37, binding_revision: 2, catalog_key: 'code.suite', model: 'code.suite',
        assignee_id: 7, effort: 'high', quota_mode: 'subscription', available_hours: 6, reason: null, revision: 'a'.repeat(64),
    };
    const page = (options: object[], next: number | null) => ({ task_id: 17, title: 'Build compiler', project_id: null,
        iteration_id: 9, version: 8, assignee_id: null, reason: null, options, next_after_binding_id: next });
    const serve = (observation: () => QuotaObservation) => http.get.mockImplementation((url: string, config?: { params?: { after_binding_id?: number } }) => {
        if (url === '/tasks/routing/unassigned') return answer({ items: [], next_after_id: null });
        if (url === '/tasks/17/model-choice') {
            return config?.params?.after_binding_id
                ? answer(page([{ ...option, binding_id: 48, actor_id: 13, observation: observation() }], null))
                : answer(page([{ ...option, observation: observation() }], 37));
        }
        if (url.startsWith('/team-member-profiles/')) return answer(agentCapacity(observation()));
        return new Promise<never>(() => undefined);
    });
    const choose = async (user: ReturnType<typeof renderWithProviders>['user']) => user.selectOptions(
        await screen.findByRole('combobox', { name: 'Agent and model binding' }), '12:37');
    const readings = () => screen.getAllByRole('group', { name: 'Supplier quota reading: Agent 2 · code.suite' }).map(item => item.textContent);

    it('words the same agent and model alike in the plan and the model choice, also after late and reordered answers', async () => {
        let current = reading();
        serve(() => current);
        const { user, queryClient } = renderWithProviders(<>{agentTable([2])}<TaskModelPicker taskId={17} onSelect={vi.fn()} /></>);
        await choose(user);
        await waitFor(() => expect(readings()).toHaveLength(2));
        // Nothing is held yet: the row says the state and reset on one line, the choice says them in full.
        for (const text of readings()) {
            expect(text).toContain('Reading current');
            expect(text).toContain(`Window resets ${formatReadingTime('2026-12-28T00:00:00Z', 'en')}`);
        }
        // A request still under way when a new reading is recorded may answer last; it is dropped.
        const answerOld: (() => void)[] = [];
        const served = http.get.getMockImplementation()!;
        http.get.mockImplementation((url: string, config?: never) => {
            const old = served(url, config);
            return new Promise(resolve => answerOld.push(() => resolve(old)));
        });
        act(() => { void queryClient.invalidateQueries({ queryKey: ['profile-capacity'] }); });
        current = paused();
        http.get.mockImplementation(served);
        let refreshed: Promise<unknown> = Promise.resolve();
        await act(async () => {
            refreshed = refreshQuotaReadings(queryClient);
            await vi.advanceTimersByTimeAsync(10);
        });
        // The old answer arrives after the new one.
        await act(async () => {
            answerOld.forEach(release => release());
            await refreshed;
        });
        await waitFor(() => expect(readings().every(text => text?.includes('Session limit running'))).toBe(true));
        expect(readings()[0]).toBe(readings()[1]);
    });

    it('counts a chosen option’s age from the page that brought it, not from a later one', async () => {
        serve(() => reading({ expires_at: clock(45) }));
        const { user } = renderWithProviders(<TaskModelPicker taskId={17} onSelect={vi.fn()} />);
        await choose(user);
        await later(30);
        await user.click(screen.getByRole('button', { name: /more/i }));
        await waitFor(() => expect(screen.getByRole('option', { name: /binding #48|48/ })).toBeInTheDocument());
        expect(readings()[0]).toContain('40 minutes ago');
        // The page asks once when the reading runs out. No answer arrives, so none can call it current again
        // before the last check.
        http.get.mockImplementation(() => new Promise<never>(() => undefined));
        await later(16);
        expect(readings()[0]).toContain('Validity ended, not confirmed');
    });
});

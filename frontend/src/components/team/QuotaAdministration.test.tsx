import { PlanQuotaWindows } from '../capacity/PlanQuotaWindows';
import { act, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, confirmedLocalIdentity, localIdentity, memberIdentity } from '../../test/identityFixtures';
import { changeAppLanguage } from '../../i18n/i18n';
import type { QuotaObservation, SupplierAccount, SupplierCapacityRead } from '../../types/supplierQuota';
import { ConnectSupplierAccount } from './ConnectSupplierAccount';
import { QuotaAdministration } from './QuotaAdministration';
import { checkAllocations, formatReadingTime } from './quotaAdminModel';

const service = vi.hoisted(() => ({
    list: vi.fn(),
    coverage: vi.fn(),
    repairCoverage: vi.fn(),
    create: vi.fn(),
    rename: vi.fn(),
    merge: vi.fn(),
    setMonthLimit: vi.fn(),
    observe: vi.fn(),
    linkActor: vi.fn(),
    unlinkActor: vi.fn(),
    setAllocation: vi.fn(),
    ledger: vi.fn(),
    capacity: vi.fn(),
    setModelWeight: vi.fn(),
}));
vi.mock('../../services/supplierQuotaService', () => ({ supplierQuotaService: service }));
const roster = vi.hoisted(() => vi.fn());
vi.mock('../../services/agentService', () => ({ agentService: { getActorRoster: roster } }));

const NOW = '2026-12-06T10:00:00Z';

/** The evidence the server states beside each window; each case sets what differs. */
const reading = (overrides: Partial<QuotaObservation> = {}): QuotaObservation => ({
    state: 'current', reason: 'newer_reading_unknown', confidence: 'measured', source: 'measured', observed_at: NOW,
    age_seconds: 600, expires_at: '2999-01-01T00:00:00Z', resets_at: '2026-12-10T00:00:00Z', window_key: 'weekly',
    revision: 3, next_action: 'none', ...overrides,
});

const subscription = (overrides: Partial<SupplierAccount> = {}): SupplierAccount => ({
    id: 1, key: 'anthropic-claude-code-subscription', name: 'Claude subscription', provider: 'anthropic', harness: 'claude-code',
    kind: 'subscription', quota_unit: 'percent', currency: null, billing_cycle_day: null,
    default_target_utilization_percent: '80', state: 'active', created_by: 'auto', revision: 4, created_at: NOW, updated_at: NOW,
    amounts_visible: true, flagged_runs: null, min_reservation: null, cost_limits: null, dispatch_holds: [],
    actors: [{ id: 7, name: 'worker', display_name: 'Worker', enabled: true, session_limited_until: null }],
    windows: [{
        key: 'weekly', applies_to: [], limit: '100', revision: 2, observation: reading(),
        state: {
            starts_at: '2026-12-03T00:00:00Z', resets_at: '2026-12-10T00:00:00Z', used: '46', estimated: '0', reserved: '0', remaining: '54',
            used_percent: '46', remaining_percent: '54', source: 'measured', observed_at: NOW, age_seconds: 600, stale: false, reset_pending: false, revision: 3,
        },
    }],
    ...overrides,
});

const api = (overrides: Partial<SupplierAccount> = {}): SupplierAccount => ({
    ...subscription(),
    id: 2, key: 'anthropic-api', name: 'Anthropic API', kind: 'api', quota_unit: 'cost', currency: 'USD', created_by: 'person',
    harness: null, revision: 9,
    actors: [
        { id: 11, name: 'alpha', display_name: 'Alpha', enabled: true, session_limited_until: null },
        { id: 12, name: 'beta', display_name: 'Beta', enabled: true, session_limited_until: null },
    ],
    windows: [{
        key: 'month', applies_to: [], limit: '100', revision: 5,
        state: {
            starts_at: '2026-12-01T00:00:00Z', resets_at: '2027-01-01T00:00:00Z', used: '30', estimated: '0', reserved: '5', remaining: '65',
            used_percent: '30', remaining_percent: '65', source: 'measured', observed_at: NOW, age_seconds: 60, stale: false, reset_pending: false, revision: 1,
        },
    }],
    cost_limits: {
        currency: 'USD', resets_at: '2027-01-01T00:00:00Z', total: '100', spent: '30', reserved: '5', remaining: '65', min_reservation: '1',
        allocated: '40', unallocated: '60', spent_percent: '30', reserved_percent: '5', allocated_percent: '40', limit_reached: false,
        allocations: [{
            actor_id: 11, actor_name: 'Alpha', revision: 3, amount: '40', spent: '20', reserved: '0', remaining: '20',
            share_of_total_percent: '40', spent_percent: '20', limit_reached: false, updated_at: NOW,
        }],
    },
    ...overrides,
});

const capacity = (): SupplierCapacityRead => ({
    computed_at: NOW,
    agents: [],
    models: [{
        status: 'available', reason: null, account_id: 1, quota_unit: 'percent', catalog_key: 'anthropic.claude-opus-5-5.high',
        available_units: '54', available_hours: '12',
        weight: { weight_per_hour: '4.5', source: 'measured', person_weight: null, suggested_weight_per_hour: '4.5', sample_count: 5, samples_required: 3, revision: 6 },
    }],
});

const renderQuotas = (identity = confirmedLocalIdentity()) => renderWithProviders(<QuotaAdministration />, { identity });

describe('QuotaAdministration', () => {
    beforeEach(async () => {
        await changeAppLanguage('en');
        Object.values(service).forEach(mock => mock.mockReset());
        roster.mockReset();
        service.list.mockResolvedValue([subscription(), api()]);
        service.coverage.mockResolvedValue([]);
        service.capacity.mockResolvedValue(capacity());
        service.ledger.mockResolvedValue({ items: [], has_more: false, next_before_id: null, limit: 25 });
        service.setAllocation.mockResolvedValue(api());
        service.setMonthLimit.mockResolvedValue(api());
    });
    afterEach(() => vi.useRealTimers());

    it('identifies current models while keeping the catalog key available for inspection', async () => {
        service.coverage.mockResolvedValue([{ actor_id: 22, name: 'Worker', role: 'worker', enabled: true,
            account_id: 1, mode: 'subscription', bindings: [
                { binding_id: 5, catalog_key: 'old.model', configured_model_alias: 'current-model@high', mode: 'subscription' },
                { binding_id: 6, catalog_key: 'legacy-only', mode: 'subscription' },
            ] }]);
        renderWithProviders(<QuotaAdministration actorId={22} />, { identity: confirmedLocalIdentity() });
        expect(await screen.findByText('current-model@high')).toHaveAttribute('title', 'old.model');
        expect(screen.queryByText('old.model')).toBeNull();
        expect(screen.getByText('legacy-only')).toBeVisible();
    });

    it('repairs local coverage with the reviewed revision and refreshes the result', async () => {
        const missing = { actor_id: 22, name: 'Local worker', role: 'worker', enabled: false, account_id: null,
            free_local: false, revision: 'reviewed-22', reason: 'quota_local_approval_required', mode: null, bindings: [], local_runs: 0, local_seconds: 0 };
        service.coverage.mockResolvedValueOnce([missing]).mockResolvedValue([{ ...missing, free_local: true, revision: 'saved-22',
            reason: null, mode: 'free_local', local_runs: 2, local_seconds: 60 }]);
        service.repairCoverage.mockResolvedValue({});
        const { user } = renderWithProviders(<QuotaAdministration actorId={22} />, { identity: confirmedLocalIdentity() });
        await user.click(await screen.findByRole('button', { name: 'Change quota sources' }));
        const dialog = screen.getByRole('dialog');
        await user.click(within(dialog).getByRole('checkbox', { name: 'Approve free local execution' }));
        await user.type(within(dialog).getByRole('textbox', { name: 'Reason for this change' }), 'Approved local use');
        await user.click(within(dialog).getByRole('button', { name: 'Save' }));
        expect(service.repairCoverage).toHaveBeenCalledWith(22, {
            account_id: null, free_local: true, expected_revision: 'reviewed-22', reason: 'Approved local use',
        });
        expect(await screen.findByText('2 local runs · 60 s · zero supplier charge')).toBeVisible();
    });

    it('invalidates an open repair when refreshed coverage has a new revision', async () => {
        const entry = { actor_id: 22, name: 'Local worker', role: 'worker', enabled: false, account_id: null,
            free_local: false, revision: 'reviewed-22', reason: 'quota_local_approval_required', mode: null, bindings: [], local_runs: 0, local_seconds: 0 };
        service.coverage.mockResolvedValue([entry]);
        const { user, queryClient } = renderWithProviders(<QuotaAdministration actorId={22} />, { identity: confirmedLocalIdentity() });
        await user.click(await screen.findByRole('button', { name: 'Change quota sources' }));
        const dialog = within(screen.getByRole('dialog'));
        await user.click(dialog.getByRole('checkbox', { name: 'Approve free local execution' }));
        await user.type(dialog.getByRole('textbox', { name: 'Reason for this change' }), 'Approved local use');
        act(() => { queryClient.setQueryData(['supplier-accounts', 'coverage'], [{ ...entry, revision: 'changed-22' }]); });
        expect(await dialog.findByRole('alert')).toHaveTextContent('The quota sources changed while you were reviewing them');
        expect(dialog.getByRole('button', { name: 'Save' })).toBeDisabled();
        expect(service.repairCoverage).not.toHaveBeenCalled();
    });

    it('does not present a projected reset as spendable quota', async () => {
        const window = subscription().windows[0];
        const state = { ...window.state!, reset_pending: true, used: '0', remaining: '100', observed_at: null };
        const observation = reading({ state: 'reset', reason: 'quota_window_reset', confidence: 'assumed', source: 'window_reset',
            observed_at: null, age_seconds: null, expires_at: null, next_action: 'report_reading' });
        service.list.mockResolvedValue([subscription({ windows: [{ ...window, state, observation }] })]);
        renderQuotas();
        const row = within(await screen.findByTestId('quota-window-weekly'));
        expect(row.getByText('Not read since the reset')).toBeInTheDocument();
        expect(row.getByText('Dispatch of new work is on hold until a new reading.')).toBeInTheDocument();
        expect(row.getByText(/Next reset, assumed/)).toBeInTheDocument();
        expect(row.queryByRole('progressbar')).not.toBeInTheDocument();
        expect(row.queryByText(/100%/)).not.toBeInTheDocument();
    });

    it('loads the matching account only on demand in Plan and distinguishes model limits', async () => {
        const window = subscription().windows[0];
        const state = { ...window.state!, stale: true, resets_at: '2027-03-28T01:05:00Z' };
        const observation = reading({ state: 'expired', reason: 'quota_reading_expired', resets_at: state.resets_at,
            expires_at: '2026-12-07T10:00:00Z', next_action: 'report_reading' });
        service.list.mockResolvedValue([api(), subscription({ windows: [{ ...window, state, observation, applies_to: ['model-x'] }] })]);
        const { user } = renderWithProviders(<PlanQuotaWindows id={1} name="Subscription" />);
        expect(service.list).not.toHaveBeenCalled();
        const button = screen.getByRole('button', { name: /Current usage and reset for Subscription/ });
        await user.click(button);
        const row = within(await screen.findByTestId('quota-window-weekly'));
        expect(row.getByText('model-x')).toBeInTheDocument();
        expect(row.getByText('Reading too old')).toBeInTheDocument();
        expect(row.getByText('Dispatch of new work is on hold until a new reading.')).toBeInTheDocument();
        expect(row.getByText(/Window resets/).querySelector('time')).toHaveAttribute('datetime', state.resets_at);
        expect(screen.queryByTestId('quota-window-month')).not.toBeInTheDocument();
        await user.click(button);
        expect(button).toHaveAttribute('aria-expanded', 'false');
    });

    it('explains a weekly stop and an estimate hold separately', async () => {
        const window = subscription().windows[0];
        const state = { ...window.state!, used: '100', remaining: '0', used_percent: '100', remaining_percent: '0' };
        const usedUp = reading({ state: 'exhausted', reason: 'supplier_quota_exhausted', next_action: 'wait_for_reset',
            expires_at: '2026-12-10T00:00:00Z' });
        service.list.mockResolvedValue([subscription({ windows: [{ ...window, state, observation: usedUp }, {
            ...window, key: 'other', state: { ...state, used: '80', estimated: '20' },
            observation: reading({ state: 'exhausted', reason: 'quota_reserved_by_open_work', next_action: 'report_reading', window_key: 'other' }),
        }] })]);
        renderQuotas();
        expect(await screen.findByText(`Dispatch of new work is on hold until the window resets, ${formatReadingTime('2026-12-10T00:00:00Z', 'en')}. Then a new reading is needed.`)).toBeInTheDocument();
        expect(screen.getByText(/Estimates of running work take the rest/)).toBeInTheDocument();
    });

    it('shows each account with remaining quota, reset time, age and source', async () => {
        renderQuotas();
        const account = await screen.findByTestId('quota-account-1');
        expect(within(account).getByText('Claude subscription')).toBeInTheDocument();
        expect(within(account).getByTestId('quota-window-remaining-weekly')).toHaveTextContent('Used 46%, remaining 54%');
        const shown = within(account).getByRole('group', { name: 'Supplier quota reading: Claude subscription · weekly' });
        expect(shown).toHaveTextContent('Saved reading from 10 minutes ago');
        expect(shown).toHaveTextContent('percent of the window, measured by the agent');
        expect(within(account).getByText(/auto|automatically/)).toBeInTheDocument();
        expect(await within(account).findByTestId('quota-weight-value-anthropic.claude-opus-5-5.high')).toHaveTextContent(/4\.5/);
    });

    it('reconciles usage and open estimates in the total and its accessible explanation', async () => {
        const window = subscription().windows[0];
        const state = { ...window.state!, used: '12', estimated: '4', reserved: '0',
            used_percent: '16', remaining: '84', remaining_percent: '84' };
        service.list.mockResolvedValue([subscription({ windows: [{ ...window, state }] })]);
        renderQuotas();
        const account = await screen.findByTestId('quota-account-1');
        const bar = within(account).getByRole('progressbar');
        const summary = 'Used 12% · Estimated 4% · Reserved 0% · Available 84%';
        expect(bar).toHaveAttribute('aria-valuenow', '16');
        expect(bar).toHaveAttribute('aria-valuetext', summary);
        expect(within(account).getByText(summary)).toBeVisible();
    });

    it('marks stale readings, session-limited agents and holds with the reset time', async () => {
        const state = { ...subscription().windows[0].state!, stale: true, used_percent: '100', remaining_percent: '0' };
        service.list.mockResolvedValue([subscription({
            windows: [{ key: 'weekly', applies_to: [], limit: '100', revision: 2, state }],
            actors: [{ id: 7, name: 'worker', display_name: 'Worker', enabled: true, session_limited_until: '2999-01-01T00:00:00Z' }],
            dispatch_holds: [{ id: 1, reason: 'weekly_exhausted', window_key: 'weekly', applies_to: [], used_percent: '100', resets_at: '2026-12-10T00:00:00Z', since: NOW }],
        })]);
        renderQuotas();
        const banner = await screen.findByTestId('quota-hold-banner');
        expect(banner).toHaveTextContent(/weekly window was used up/);
        expect(banner).toHaveTextContent(formatReadingTime('2026-12-10T00:00:00Z', 'en'));
        expect(screen.getAllByText('Stale').length).toBeGreaterThan(0);
        expect(screen.getByText(/Session limit until/)).toBeInTheDocument();
    });

    it('edits the linked allocation against the reviewed revision while counting sibling shares', async () => {
        const { user, queryClient } = renderWithProviders(<QuotaAdministration accountId={2} actorId={12} />, { identity: confirmedLocalIdentity() });
        const share = await screen.findByLabelText('Share of Beta');
        expect(screen.queryByLabelText('Share of Alpha')).not.toBeInTheDocument();
        await user.type(share, '70');
        expect(screen.getByRole('button', { name: 'Set share' })).toBeDisabled();
        await user.clear(share);
        await user.type(share, '50');
        await user.click(screen.getByRole('button', { name: 'Set share' }));
        const dialog = await screen.findByRole('dialog');
        act(() => { queryClient.setQueryData(['supplier-accounts'], [api({ revision: 10 })]); });
        await user.type(within(dialog).getByRole('textbox'), 'Resume the queued task');
        await user.click(within(dialog).getByRole('button', { name: 'Confirm change' }));
        expect(service.setAllocation).toHaveBeenCalledWith(2, 12, 50, 9, 'Resume the queued task');
    });

    it('refuses to open another account when the selected actor moved', async () => {
        renderWithProviders(<QuotaAdministration accountId={1} actorId={12} />, { identity: confirmedLocalIdentity() });
        expect(await screen.findByText('No accessible supplier account matches this selection.')).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Set share' })).not.toBeInTheDocument();
    });

    it('links the chosen actor between accounts with the same provider and harness', async () => {
        const [worker] = subscription().actors;
        const other = { ...worker, id: 8, name: 'writer-two' };
        const work = subscription({ name: 'Work', actors: [] });
        const personal = subscription({ id: 3, name: 'Personal', key: 'personal', actors: [other] });
        roster.mockResolvedValue([worker, other]);
        service.list.mockResolvedValue([work, personal]);
        const { user } = renderQuotas();
        const account = await screen.findByTestId('quota-account-1');
        await user.click(within(account).getByRole('button', { name: 'Link agent' }));
        const dialog = screen.getByRole('dialog');
        const picker = await within(dialog).findByRole('combobox', { name: 'Agent' });
        expect(within(picker).getByRole('option', { name: /Worker \(worker\).*Unassigned/ })).toBeVisible();
        expect(within(picker).getByRole('option', { name: /Worker \(writer-two\).*Personal/ })).toBeVisible();
        await user.selectOptions(picker, String(other.id));
        expect(within(dialog).getByText('Move Worker (writer-two) from Personal to Work.')).toBeVisible();
        const updated = { ...work, actors: [{ ...other, assignment_source: 'admin' as const }] };
        service.linkActor.mockResolvedValue(updated);
        service.list.mockResolvedValue([updated, { ...personal, actors: [] }]);
        await user.click(within(dialog).getByRole('button', { name: 'Move agent' }));
        expect(service.linkActor).toHaveBeenCalledWith(work.id, other.id, personal.id, work.revision);
        expect(await within(account).findByText('Assigned by admin')).toBeVisible();
        expect(within(screen.getByTestId('quota-account-3')).queryByRole('link', { name: /writer-two/ })).not.toBeInTheDocument();
    });

    it('warns an admin that unlinking an API agent removes its allocation', async () => {
        const { user } = renderQuotas();
        const account = await screen.findByTestId('quota-account-2');
        const actor = within(account).getByRole('link', { name: /Alpha/ }).closest('li')!;
        await user.click(within(actor).getByRole('button', { name: 'Unlink' }));
        const dialog = screen.getByRole('dialog');
        expect(within(dialog).getByText(/removes the agent’s API allocation/)).toBeVisible();
        service.unlinkActor.mockResolvedValue(api());
        await user.click(within(dialog).getByRole('button', { name: 'Unlink agent' }));
        expect(service.unlinkActor).toHaveBeenCalledWith(2, 11, 9);
    });

    it('saves a Connect assignment by actor ID and retries that save on its own', async () => {
        const work = subscription({ name: 'Work', actors: [] });
        const personal = subscription({ id: 3, name: 'Personal', key: 'personal', actors: [] });
        service.list.mockResolvedValue([work, personal]);
        service.linkActor.mockRejectedValueOnce(new Error('Unavailable'));
        const { user } = renderWithProviders(<ConnectSupplierAccount actorId={7} provider="Anthropic" />, { identity: confirmedLocalIdentity() });
        const picker = await screen.findByRole('combobox', { name: 'Supplier account' });
        expect(picker).toHaveDisplayValue('Assign later');
        const save = screen.getByRole('button', { name: 'Assign supplier account' });
        expect(save).toBeDisabled();
        await user.selectOptions(picker, String(personal.id));
        await user.click(save);
        expect(await screen.findByRole('alert')).toHaveTextContent('The supplier account assignment could not be saved.');
        expect(service.linkActor).toHaveBeenNthCalledWith(1, personal.id, 7, null, personal.revision);
        const assigned = { ...personal, actors: [{ ...subscription().actors[0], assignment_source: 'admin' as const }] };
        service.linkActor.mockResolvedValue(assigned);
        service.list.mockResolvedValue([work, assigned]);
        await user.click(save);
        expect(service.linkActor).toHaveBeenNthCalledWith(2, personal.id, 7, null, personal.revision);
        expect(await screen.findByRole('link', { name: 'Personal' })).toHaveAttribute('href', '/team?tab=quotas&accountId=3');
        expect(screen.getByText(/Assigned by admin/)).toBeVisible();
    });

    it('lets an admin create an API account', async () => {
        service.create.mockResolvedValue(api());
        const { user } = renderQuotas();
        await user.click(await screen.findByRole('button', { name: 'Add supplier account' }));
        await user.type(screen.getByLabelText(/^Name/), 'Direct API');
        await user.type(screen.getByLabelText(/^Provider/), 'anthropic');
        await user.type(screen.getByLabelText(/^Monthly cost limit/), '250');
        await user.click(screen.getByRole('button', { name: 'Create account' }));
        await waitFor(() => expect(service.create).toHaveBeenCalledWith({ name: 'Direct API', provider: 'anthropic', kind: 'api', currency: 'USD', month_limit: 250 }));
    });

    it('enters an observed quota', async () => {
        service.observe.mockResolvedValue(subscription());
        const { user } = renderQuotas();
        const account = await screen.findByTestId('quota-account-1');
        await user.click(within(account).getByRole('button', { name: 'Enter an observed quota' }));
        await user.type(screen.getByLabelText(/^Amount/), '61');
        await user.click(screen.getByRole('button', { name: 'Save observation' }));
        await waitFor(() => expect(service.observe).toHaveBeenCalledWith(1, { window_key: 'weekly', used: 61 }));
    });

    it('refuses allocations above the total before sending, and sends ones that fit after confirmation', async () => {
        const { user } = renderQuotas();
        const account = await screen.findByTestId('quota-account-2');
        const share = within(account).getByLabelText('Share of Beta');
        await user.type(share, '70');
        expect(within(account).getByTestId('quota-allocation-sum')).toHaveTextContent(/110.*above the total of \$100/);
        expect(within(account).getByRole('alert')).toBeInTheDocument();
        const beta = within(account).getByTestId('quota-allocation-12');
        expect(within(beta).getByRole('button', { name: 'Set share' })).toBeDisabled();
        expect(service.setAllocation).not.toHaveBeenCalled();

        await user.clear(share);
        await user.type(share, '50');
        expect(within(account).getByTestId('quota-allocation-sum')).toHaveTextContent('Shares add up to $90.00 of $100.00.');
        await user.click(within(beta).getByRole('button', { name: 'Set share' }));
        const dialog = await screen.findByRole('dialog');
        expect(within(dialog).getByTestId('quota-change-summary')).toHaveTextContent('Set Beta to $50.00.');
        // A new share needs a reason on the server.
        expect(within(dialog).getByRole('button', { name: 'Confirm change' })).toBeDisabled();
        await user.type(within(dialog).getByLabelText(/^Reason/), 'New share for Beta');
        await user.click(within(dialog).getByRole('button', { name: 'Confirm change' }));
        await waitFor(() => expect(service.setAllocation).toHaveBeenCalledWith(2, 12, 50, 9, 'New share for Beta'));
    });

    it('names the old and new amounts when raising the total and requires a reason', async () => {
        const { user } = renderQuotas();
        const account = await screen.findByTestId('quota-account-2');
        await user.type(within(account).getByLabelText(/^New monthly total/), '150');
        await user.click(within(account).getByRole('button', { name: 'Change total' }));
        const dialog = await screen.findByRole('dialog');
        expect(within(dialog).getByTestId('quota-change-summary')).toHaveTextContent('Raise Monthly total from $100.00 to $150.00.');
        expect(within(dialog).getByText(/confirm your identity/)).toBeInTheDocument();
        const confirm = within(dialog).getByRole('button', { name: 'Confirm change' });
        expect(confirm).toBeDisabled();
        await user.type(within(dialog).getByLabelText(/^Reason/), 'Budget raised for December');
        await user.click(confirm);
        await waitFor(() => expect(service.setMonthLimit).toHaveBeenCalledWith(2, 'month', 150, 9, 'Budget raised for December'));
    });

    it('refuses a total below the shares already given', async () => {
        const { user } = renderQuotas();
        const account = await screen.findByTestId('quota-account-2');
        await user.type(within(account).getByLabelText(/^New monthly total/), '30');
        expect(within(account).getByRole('button', { name: 'Change total' })).toBeDisabled();
        expect(within(account).getByText(/below what the agents’ shares already add up to/)).toBeInTheDocument();
    });

    it('asks when an unmeasured subscription window resets and sends it with the observation', async () => {
        service.list.mockResolvedValue([subscription({ windows: [{ key: 'weekly', applies_to: [], limit: '100', revision: 1, state: null }] })]);
        service.observe.mockResolvedValue(subscription());
        const { user } = renderQuotas();
        const account = await screen.findByTestId('quota-account-1');
        await user.click(within(account).getByRole('button', { name: 'Enter an observed quota' }));
        await user.type(screen.getByLabelText(/^Amount/), '30');
        expect(screen.getByRole('button', { name: 'Save observation' })).toBeDisabled();
        await user.type(screen.getByLabelText(/^When the window resets/), '2999-01-01T00:00');
        await user.click(screen.getByRole('button', { name: 'Save observation' }));
        await waitFor(() => expect(service.observe).toHaveBeenCalledWith(1, { window_key: 'weekly', used: 30, resets_at: new Date('2999-01-01T00:00').toISOString() }));
    });

    it('reads the accounts again when a write is refused', async () => {
        service.rename.mockRejectedValue({ response: { status: 409, data: { detail: { code: 'supplier_account_revision_conflict', message: 'changed' } } } });
        const { user } = renderQuotas();
        const account = await screen.findByTestId('quota-account-1');
        await user.click(within(account).getByRole('button', { name: 'Rename' }));
        const input = screen.getByLabelText(/^Account name/);
        await user.clear(input);
        await user.type(input, 'Renamed');
        const calls = service.list.mock.calls.length;
        await user.click(screen.getByRole('button', { name: 'Save name' }));
        await waitFor(() => expect(service.list.mock.calls.length).toBeGreaterThan(calls));
    });

    it.each([
        ['en', 'The meter is too coarse', 'Unchanged readings 3'],
        ['ru', 'Точности счётчика недостаточно', 'Замеров без изменения показаний 3'],
    ])('explains an uncertain rate without hiding a manual weight in %s', async (language, message, flat) => {
        await changeAppLanguage(language);
        const data = capacity();
        data.models[0].weight = {
            weight_per_hour: '4.5', source: 'person', person_weight: '4.5', sample_count: 7, samples_required: 3,
            subscription_learning: { confidence: 'coarse', active_hours: '4', censored_count: 3, lower_per_hour: '0', upper_per_hour: '2.75' },
        };
        service.capacity.mockResolvedValue(data);
        renderQuotas();
        const row = await within(await screen.findByTestId('quota-account-1')).findByTestId('quota-weight-anthropic.claude-opus-5-5.high');
        expect(row).toHaveTextContent(message);
        expect(row).toHaveTextContent(flat);
        expect(row).toHaveTextContent(/2[.,]75/);
        expect(row).toHaveTextContent(/4[.,]5/);
    });

    it('says beside each model weight how far its supplier reading can be trusted', async () => {
        const data = capacity();
        data.models[0] = { ...data.models[0], observation: reading() } as typeof data.models[number];
        service.capacity.mockResolvedValue(data);
        renderQuotas();
        const row = await within(await screen.findByTestId('quota-account-1')).findByTestId('quota-weight-anthropic.claude-opus-5-5.high');
        const shown = within(row).getByRole('group', { name: /^Supplier quota reading: Claude subscription · / });
        expect(shown).toHaveTextContent('Reading current · 10 minutes ago · Window resets');
    });

    it('sets and clears a person weight', async () => {
        service.setModelWeight.mockResolvedValue(capacity().models[0]);
        const { user } = renderQuotas();
        const account = await screen.findByTestId('quota-account-1');
        const row = await within(account).findByTestId('quota-weight-anthropic.claude-opus-5-5.high');
        await user.type(within(row).getByLabelText(/^Weight for/), '5');
        await user.click(within(row).getByRole('button', { name: 'Set weight' }));
        await waitFor(() => expect(service.setModelWeight).toHaveBeenCalledWith(1, 'anthropic.claude-opus-5-5.high', 5, 6));
    });

    it('shows the quota state and no editing controls without admin authority', async () => {
        service.list.mockResolvedValue([subscription(), api({
            amounts_visible: false,
            cost_limits: { ...api().cost_limits!, total: null, spent: null, reserved: null, remaining: null, allocated: null, unallocated: null,
                allocations: [{ ...api().cost_limits!.allocations[0], amount: null, spent: null, remaining: null }] },
        })]);
        renderQuotas(localIdentity());
        const account = await screen.findByTestId('quota-account-2');
        expect(screen.getByTestId('admin-locked-surface')).toHaveAttribute('data-surface', 'quotas');
        expect(screen.queryByRole('button', { name: 'Add supplier account' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Rename' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Link agent' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Enter an observed quota' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Show ledger' })).not.toBeInTheDocument();
        expect(within(account).queryByLabelText(/^Share of/)).not.toBeInTheDocument();
        expect(within(account).queryByLabelText(/^New monthly total/)).not.toBeInTheDocument();
        expect(within(account).getByTestId('quota-limit-spent')).toHaveTextContent('30%');
        expect(within(account).getByTestId('quota-allocation-11')).toHaveTextContent('Share 40% of the total, spent 20%');
        expect(await within(screen.getByTestId('quota-account-1')).findByTestId('quota-weight-anthropic.claude-opus-5-5.high')).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Set weight' })).not.toBeInTheDocument();
    });

    it('treats a workspace member and an admin member by the server capability', async () => {
        renderQuotas(memberIdentity());
        await screen.findByTestId('quota-account-1');
        expect(screen.queryByRole('button', { name: 'Add supplier account' })).not.toBeInTheDocument();
    });

    it('offers the editing controls to a signed-in admin', async () => {
        renderQuotas(adminIdentity());
        await screen.findByTestId('quota-account-1');
        expect(screen.getByRole('button', { name: 'Add supplier account' })).toBeInTheDocument();
        expect(screen.queryByTestId('admin-locked-surface')).not.toBeInTheDocument();
    });

    it('uses the locked surface when the server refuses the read', async () => {
        service.list.mockRejectedValue({ response: { status: 403, data: { detail: 'forbidden' } } });
        renderQuotas(localIdentity());
        expect(await screen.findByTestId('admin-locked-surface')).toHaveAttribute('data-surface', 'quotas');
    });

    it('reads the list again every 30 seconds so remaining quota and its age update without a reload', async () => {
        vi.useFakeTimers({ shouldAdvanceTime: true });
        renderQuotas();
        const first = await screen.findByTestId('quota-window-remaining-weekly');
        expect(first).toHaveTextContent('46');
        const state = { ...subscription().windows[0].state!, used: '58', used_percent: '58', remaining: '42', remaining_percent: '42', age_seconds: 5 };
        service.list.mockResolvedValue([subscription({ revision: 5, windows: [{ key: 'weekly', applies_to: [], limit: '100', revision: 2, state,
            observation: reading({ age_seconds: 5 }) }] })]);
        await act(async () => { await vi.advanceTimersByTimeAsync(30_000); });
        await waitFor(() => expect(screen.getByTestId('quota-window-remaining-weekly')).toHaveTextContent('58'));
        expect(screen.getByRole('group', { name: 'Supplier quota reading: Claude subscription · weekly' })).toHaveTextContent('0 minutes ago');
    });

    it('is written in Russian', async () => {
        await changeAppLanguage('ru');
        renderQuotas();
        expect(await screen.findByRole('button', { name: 'Добавить аккаунт поставщика' })).toBeInTheDocument();
        expect(screen.getByRole('group', { name: 'Показание квоты поставщика: Claude subscription · weekly' })).toHaveTextContent('10 минут назад');
        await changeAppLanguage('en');
    });
});

describe('checkAllocations', () => {
    it('replaces saved shares with drafts and reports the excess', () => {
        const saved = [{ actorId: 1, amount: 40 }, { actorId: 2, amount: null }];
        expect(checkAllocations(100, saved, {})).toMatchObject({ allocated: 40, over: 0, ok: true });
        expect(checkAllocations(100, saved, { 2: '60' })).toMatchObject({ allocated: 100, over: 0, ok: true });
        expect(checkAllocations(100, saved, { 2: '60.5' })).toMatchObject({ over: 0.5, ok: false });
        expect(checkAllocations(100, saved, { 1: '10', 2: '60' })).toMatchObject({ allocated: 70, ok: true });
        expect(checkAllocations(null, saved, {}).ok).toBe(false);
    });
});

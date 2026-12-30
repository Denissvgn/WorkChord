import { describe, expect, it, vi, beforeEach } from 'vitest';
import { screen, waitFor, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { changeAppLanguage } from '../../i18n/i18n';
import { TeamList } from './TeamList';
import { CapacitySection } from './CapacitySection';
import { quotaByMember, effectAtTarget } from './quotaPlanning';
import type { TeamMember } from '../../types/team';
import type { Iteration } from '../../types/iteration';
import type { QuotaUtilization, SupplierQuotaIssue } from '../../types/quota';

const team = vi.hoisted(() => ({ getByIteration: vi.fn(), getWorkload: vi.fn(), getCapacity: vi.fn() }));
vi.mock('../../services/teamService', () => ({ teamService: team }));
const iterations = vi.hoisted(() => ({ setModelTarget: vi.fn() }));
vi.mock('../../services/iterationService', () => ({ iterationService: iterations }));
vi.mock('./PlanQuickAddCapacity', () => ({ PlanQuickAddCapacity: () => null }));

const member = (id: number, name: string, kind: 'person' | 'agent', availability = 100): TeamMember => ({
    id, iteration_id: 9, profile_id: id + 100, name, position: 'Developer', email: '', availability_percent: availability,
    professionalism_coefficient: 1, operational_utilization: 20, vacations: [],
    profile: { id: id + 100, display_name: name, profile_kind: kind, skills: [] },
} as unknown as TeamMember);
const workload = (id: number, capacity: number, planned: number) => ({ team_member_id: id, name: '', capacity_days: capacity / 8,
    allocated_days: planned / 8, free_days: (capacity - planned) / 8, workload_status: 'green', workload_percent: 0,
    capacity_hours: capacity, allocated_hours: planned, free_hours: capacity - planned, nominal_day_hours: 8 });

// 68.7 h of projected quota; the model's whole share at the default fills 80% of it: 55 h available.
const opus = (overrides: Partial<QuotaUtilization> = {}): QuotaUtilization => ({
    account_id: 3, account_key: 'claude-sub', account_name: 'Claude subscription', account_kind: 'subscription', quota_unit: 'percent',
    currency: null, catalog_entry_id: 11, catalog_key: 'claude-opus', team_member_ids: [2], status: 'available', reason: null,
    target_percent: '100.000000', target_source: 'default', target_revision: null, utilization_percent: '80.000000',
    weight_per_hour: null, binding_window: 'weekly', projected_units: '137.5', allotment_units: '137.5',
    capacity_hours: '68.750000', available_units: '110', available_hours: '55.000000', planned_hours: '40.000000',
    planned_units: '80', planned_percent: '58.2', unknown_effort_task_count: 0, pace_hours: '120', limited_by: 'quota', ...overrides,
});

const subscription = { supplier: 'Claude subscription', quota_unit: 'percent' as const, percent_base: 'weekly_window' as const };
const account = { account_id: 3, account_key: 'claude-sub', account_name: 'Claude subscription' };
const overcommitIssue: SupplierQuotaIssue = {
    code: 'supplier_quota_overcommitted', message_key: 'supplier_quota_overcommitted', ...account,
    catalog_key: 'claude-opus', quota_unit: 'percent', percent_base: 'weekly_window', planned_hours: 60, available_hours: 55,
    planned_units: 120, available_units: 110,
    params: { ...subscription, model: 'claude-opus', planned_hours: 60, available_hours: 55, planned_units: 120, available_units: 110 },
};

beforeEach(() => {
    vi.clearAllMocks();
    team.getByIteration.mockResolvedValue([member(1, 'Ada', 'person', 80), member(2, 'Opus agent', 'agent'), member(3, 'Day agent', 'agent', 50)]);
    team.getWorkload.mockImplementation(async (id: number) => workload(id, 32, 10));
});

describe('capacity rows by kind', () => {
    it('shows quota capacity and the target for a quota agent row, and availability for a person and a day-based agent', async () => {
        renderWithProviders(<TeamList iterationId={9} layout="table" onEdit={vi.fn()} quota={quotaByMember([opus()])} />);
        const agent = await screen.findByRole('row', { name: /Opus agent/ });
        expect(agent).toHaveTextContent('claude-opus · Claude subscription');
        expect(agent).toHaveTextContent('Target 100%');
        expect(agent).toHaveTextContent('55 h available');
        expect(agent).toHaveTextContent('40 h planned');
        expect(agent).toHaveTextContent('68.8 h of the quota share, filled to 80%');
        // Days of availability are not shown for it.
        expect(agent).not.toHaveTextContent('100%' + '10 h');
        expect(within(agent).queryByText('100%')).not.toBeInTheDocument();

        const person = screen.getByRole('row', { name: /Ada/ });
        expect(person).toHaveTextContent('80%');
        expect(person).toHaveTextContent('10 h of 32 h');
        expect(within(person).queryByRole('button', { name: /target/i })).not.toBeInTheDocument();

        const dayAgent = screen.getByRole('row', { name: /Day agent/ });
        expect(dayAgent).toHaveTextContent('50%');
        expect(dayAgent).toHaveTextContent('10 h of 32 h');
        expect(dayAgent).not.toHaveTextContent('Target');
    });

    it('says when the quota is unknown and flags planned work over what is available', async () => {
        const view = renderWithProviders(<TeamList iterationId={9} layout="table" onEdit={vi.fn()}
            quota={quotaByMember([opus({ status: 'unknown', reason: 'quota_not_measured', capacity_hours: null, available_hours: null })])} />);
        expect(await screen.findByRole('row', { name: /Opus agent/ })).toHaveTextContent('Quota unknown: the supplier quota has not been measured yet');
        view.unmount();
        renderWithProviders(<TeamList iterationId={9} layout="table" onEdit={vi.fn()}
            quota={quotaByMember([opus({ planned_hours: '60' })])} />);
        expect(await screen.findByRole('row', { name: /Opus agent/ })).toHaveTextContent('60 h planned · 5 h over');
    });
});

describe('target editing', () => {
    const open = async (item = opus(), more: QuotaUtilization[] = [], canManage = true) => {
        const view = renderWithProviders(<CapacitySection iteration={{ id: 9, start_date: '2026-01-01', end_date: '2026-01-31' } as Iteration}
            iterations={[]} members={[]} primary quota={[item, ...more]} quotaIssues={[]} canManage={canManage} />);
        await screen.findByRole('row', { name: /Opus agent/ });
        return view;
    };

    it('previews the effect of a target before saving and saves only on request', async () => {
        const view = await open();
        await view.user.click(screen.getAllByRole('button', { name: 'Edit the target for claude-opus' })[1]);
        const form = screen.getByRole('form', { name: 'Target for claude-opus' });
        const input = within(form).getByRole('spinbutton');
        await view.user.clear(input);
        await view.user.type(input, '50');
        // 50% of the share: 55 h × 0.5 = 27.5 h available against 40 h planned.
        const preview = within(form).getByTestId('quota-target-preview');
        await waitFor(() => expect(preview).toHaveTextContent('At 50%: 27.5 h available of a 34.4 h quota share.'));
        expect(preview).toHaveTextContent('40 h planned is 12.5 h over what is available.');
        expect(iterations.setModelTarget).not.toHaveBeenCalled();

        await view.user.clear(input);
        await view.user.type(input, '90');
        await waitFor(() => expect(preview).toHaveTextContent('40 h planned fits, with 9.5 h free.'));
        expect(preview).not.toHaveTextContent('projected quota');
        await view.user.clear(input);
        await view.user.type(input, '60');
        await waitFor(() => expect(preview).toHaveTextContent('At 60%: 33 h available'));

        iterations.setModelTarget.mockResolvedValue({});
        await view.user.click(within(form).getByRole('button', { name: 'Save target' }));
        await waitFor(() => expect(iterations.setModelTarget).toHaveBeenCalledWith(9, 'claude-opus', { target_utilization_percent: 60, account_id: 3 }));
    });

    // Opus planned 100% of its 60% share and Sonnet 80% of its 40% share: 60 + 32 = 92% of the account's quota.
    const sonnet = () => opus({ catalog_key: 'claude-sonnet', catalog_entry_id: 12, team_member_ids: [3], target_percent: '40', target_source: 'iteration',
        target_revision: 1, planned_percent: '80' });
    const opusSet = () => opus({ target_percent: '60', target_source: 'iteration', target_revision: 2, planned_percent: '100' });

    it('warns per supplier account above 90% planned and when the targets add up past 100%', async () => {
        const view = await open(opusSet(), [sonnet()]);
        expect(screen.getByTestId('quota-account-share')).toHaveTextContent('Planned: 92% of the supplier\'s projected quota · above 90% leaves Claude subscription no room');
        await view.user.click(screen.getAllByRole('button', { name: 'Edit the target for claude-opus' })[1]);
        const form = screen.getByRole('form', { name: 'Target for claude-opus' });
        const preview = within(form).getByTestId('quota-target-preview');
        expect(preview).toHaveTextContent('Planned: 92% of the supplier\'s projected quota · above 90% leaves');
        expect(preview).not.toHaveTextContent('add up to');
        const input = within(form).getByRole('spinbutton');
        await view.user.clear(input);
        await view.user.type(input, '70');
        await waitFor(() => expect(preview).toHaveTextContent('The targets set for Claude subscription add up to 110%, above 100%'));
    });

    it('does not warn for an account planned below 90%', async () => {
        await open(opus({ planned_percent: '58.2' }));
        expect(screen.getByTestId('quota-account-share')).toHaveTextContent('Planned: 58.2% of the supplier\'s projected quota');
        expect(screen.getByTestId('quota-account-share')).not.toHaveTextContent('above');
    });

    it('rounds the target to two decimals and refuses an out-of-range one', async () => {
        iterations.setModelTarget.mockResolvedValue({});
        const view = await open(opus({ planned_hours: '64' }));
        await view.user.click(screen.getAllByRole('button', { name: 'Edit the target for claude-opus' })[1]);
        const form = screen.getByRole('form', { name: 'Target for claude-opus' });
        expect(within(form).getByText("Share of the supplier's quota (%)")).toBeInTheDocument();
        const input = within(form).getByRole('spinbutton');
        await view.user.clear(input);
        await view.user.type(input, '120');
        expect(within(form).getByRole('button', { name: 'Save target' })).toBeDisabled();
        expect(within(form).getByTestId('quota-target-preview')).toHaveTextContent('Enter a target to see its effect.');
        await view.user.clear(input);
        await view.user.type(input, '33.33333333');
        await view.user.click(within(form).getByRole('button', { name: 'Save target' }));
        await waitFor(() => expect(iterations.setModelTarget).toHaveBeenCalledWith(9, 'claude-opus', { target_utilization_percent: 33.33, account_id: 3 }));
    });

    it('clears a stored target with the default and sends the stored revision', async () => {
        iterations.setModelTarget.mockResolvedValue({});
        const view = await open(opus({ target_percent: '60.000000', target_source: 'iteration', target_revision: 4, available_hours: '33', capacity_hours: '41.25' }));
        await view.user.click(screen.getAllByRole('button', { name: 'Edit the target for claude-opus' })[1]);
        await view.user.click(screen.getByRole('button', { name: 'Use the default' }));
        await waitFor(() => expect(iterations.setModelTarget).toHaveBeenCalledWith(9, 'claude-opus',
            { target_utilization_percent: null, account_id: 3, expected_revision: 4 }));
    });

    it('reloads and asks for a review when the target changed meanwhile', async () => {
        iterations.setModelTarget.mockRejectedValue({ isAxiosError: true, response: { status: 409, data: { detail: { code: 'model_target_revision_conflict', message: 'The model\'s target changed.' } } } });
        const view = await open(opus({ target_percent: '60', target_source: 'iteration', target_revision: 4 }));
        const before = team.getByIteration.mock.calls.length;
        await view.user.click(screen.getAllByRole('button', { name: 'Edit the target for claude-opus' })[1]);
        const form = screen.getByRole('form', { name: 'Target for claude-opus' });
        const input = within(form).getByRole('spinbutton');
        await view.user.clear(input);
        await view.user.type(input, '70');
        await view.user.click(within(form).getByRole('button', { name: 'Save target' }));
        expect(await within(form).findByRole('alert')).toHaveTextContent('This target changed meanwhile');
        expect(input).toHaveValue(60);
        await waitFor(() => expect(team.getByIteration.mock.calls.length).toBeGreaterThan(before));
    });

    it('shows the targets read-only to a reader who cannot manage the iteration', async () => {
        await open(opusSet(), [], false);
        expect(screen.getByRole('row', { name: /Opus agent/ })).toHaveTextContent('Target 60%');
        expect(screen.queryByRole('button', { name: /Edit the target/ })).not.toBeInTheDocument();
    });
});

describe('supplier quota findings', () => {
    it('shows planned against available per supplier and model with the issue and its next action', async () => {
        const view = renderWithProviders(<CapacitySection iteration={{ id: 9, start_date: '2026-01-01', end_date: '2026-01-31' } as Iteration}
            iterations={[]} members={[]} primary quota={[opus({ planned_hours: '60' })]} quotaIssues={[overcommitIssue]} />);
        const panel = await screen.findByRole('status', { name: /Supplier quota/ });
        expect(panel).toHaveTextContent('Claude subscription');
        expect(panel).toHaveTextContent('claude-opus');
        expect(panel).toHaveTextContent('60 h planned of 55 h available · 5 h over');
        // Each quota percentage names its base: one weekly window of the subscription.
        expect(panel).toHaveTextContent('More is planned than supplier Claude subscription allows for claude-opus: 60 h planned, 55 h available at the target. (120% of a weekly window planned, 110% of a weekly window available)');
        expect(panel).toHaveTextContent('Next: Reduce the model\'s work in this iteration, or raise its target.');
        // The next action opens the target editor on the capacity row.
        await view.user.click(within(panel).getAllByRole('button', { name: 'Edit the target for claude-opus' })[1]);
        expect(await screen.findByRole('form', { name: 'Target for claude-opus' })).toBeInTheDocument();
        view.unmount();

        await changeAppLanguage('ru');
        try {
            renderWithProviders(<CapacitySection iteration={{ id: 9, start_date: '2026-01-01', end_date: '2026-01-31' } as Iteration}
                iterations={[]} members={[]} primary quota={[opus({ planned_hours: '60' })]} quotaIssues={[overcommitIssue]} />);
            const ru = await screen.findByRole('status', { name: /Квота поставщика/ });
            expect(ru).toHaveTextContent('запланировано 60 ч, доступно 55 ч при цели. (запланировано 120% недельного окна, доступно 110% недельного окна)');
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('names the iterations, the tasks at risk and the unknown quota, in Russian too', async () => {
        const window = { window: 'weekly', resets_at: '2026-01-12T00:00:00Z' };
        const issues: SupplierQuotaIssue[] = [
            { code: 'supplier_quota_shared_overcommit', message_key: 'supplier_quota_shared_overcommit', ...account, quota_unit: 'percent',
                window_key: 'weekly', instance_resets_at: '2026-01-12T00:00:00Z', planned_units: 160, available_units: 137.5, hidden_iteration_count: 1,
                params: { ...subscription, ...window, planned_units: 160, available_units: 137.5, planned_percent: 116.4,
                    iterations: ['Sprint 4', 'Sprint 5'], hidden_iteration_count: 1 },
                iterations: [{ iteration_id: 9, name: 'Sprint 4', start_date: '2026-01-01', end_date: '2026-01-31', is_current: true, planned_units: 80 },
                    { iteration_id: 10, name: 'Sprint 5', start_date: '2026-01-05', end_date: '2026-01-30', is_current: false, planned_units: 80 }] },
            { code: 'supplier_quota_drift', message_key: 'supplier_quota_drift', ...account, quota_unit: 'percent',
                window_key: 'weekly', instance_resets_at: '2026-01-12T00:00:00Z', planned_units: 90, available_units: 60,
                params: { ...subscription, ...window, planned_units: 90, available_units: 60, task_ids: [77] },
                tasks_at_risk: [{ task_id: 77, title: 'Port the importer', catalog_key: 'claude-opus', start_date: '2026-01-08', planned_units: 30 }] },
            { code: 'supplier_quota_unknown', message_key: 'supplier_quota_unknown', ...account, catalog_key: 'claude-haiku',
                quota_unit: 'percent', reason: 'quota_not_measured',
                params: { ...subscription, model: 'claude-haiku', reason: 'quota_not_measured' } },
        ];
        const render = () => renderWithProviders(<CapacitySection iteration={{ id: 9, start_date: '2026-01-01', end_date: '2026-01-31' } as Iteration}
            iterations={[]} members={[]} primary quota={[opus()]} quotaIssues={issues} />);
        const view = render();
        const panel = await screen.findByRole('status', { name: /Supplier quota/ });
        expect(panel).toHaveTextContent('Open iterations together plan more than supplier Claude subscription has in its weekly window');
        expect(panel).toHaveTextContent('160% of a weekly window planned, 137.5% of a weekly window available.');
        expect(within(panel).getByRole('link', { name: 'Sprint 5' })).toHaveAttribute('href', expect.stringContaining('/plan'));
        expect(panel).toHaveTextContent('Sprint 4 (this iteration)');
        expect(panel).toHaveTextContent('1 more iterations you cannot read are involved.');
        expect(panel).toHaveTextContent('#77 Port the importer · claude-opus · starts');
        expect(panel).toHaveTextContent('90% of a weekly window planned, 60% of a weekly window available.');
        expect(panel).toHaveTextContent('Move these tasks to after the reset');
        expect(panel).toHaveTextContent('The quota of supplier Claude subscription for claude-haiku is unknown: the supplier quota has not been measured yet.');
        expect(within(panel).getByRole('link', { name: /Open Team/ })).toBeInTheDocument();
        view.unmount();

        await changeAppLanguage('ru');
        try {
            render();
            const ru = await screen.findByRole('status', { name: /Квота поставщика/ });
            expect(ru).toHaveTextContent('Открытые итерации вместе планируют больше квоты поставщика Claude subscription');
            expect(ru).toHaveTextContent('запланировано 160% недельного окна, доступно 137,5% недельного окна.');
            expect(ru).toHaveTextContent('запланировано 90% недельного окна, доступно 60% недельного окна.');
            // The reset date ends in its own stop, so it sits in brackets before the sentence's one.
            expect(ru).toHaveTextContent('в окне weekly (до 12 янв. 2026 г.). запланировано 160%');
            expect(ru).toHaveTextContent('осталось меньше, чем запланировано до сброса (12 янв. 2026 г.). запланировано 90%');
            expect(ru.textContent).not.toContain('г..');
            expect(ru).toHaveTextContent('Дальше: Перенесите эти задачи на время после сброса');
            expect(ru).toHaveTextContent('Квота поставщика Claude subscription для claude-haiku неизвестна: квота поставщика ещё не измерена.');
        } finally {
            await changeAppLanguage('en');
        }
    });

    it('hides money from planning readers: no units, only hours, and the section stays absent without quota rows', async () => {
        const money: SupplierQuotaIssue = { ...overcommitIssue, quota_unit: 'cost', percent_base: null, planned_units: null, available_units: null,
            params: { ...overcommitIssue.params, quota_unit: 'cost', percent_base: null, currency: 'USD', planned_units: null, available_units: null } };
        const view = renderWithProviders(<CapacitySection iteration={{ id: 9, start_date: '2026-01-01', end_date: '2026-01-31' } as Iteration}
            iterations={[]} members={[]} primary quota={[opus({ account_kind: 'api', quota_unit: 'cost', currency: 'USD', weight_per_hour: null })]} quotaIssues={[money]} />);
        const panel = await screen.findByRole('status', { name: /Supplier quota/ });
        expect(panel).toHaveTextContent('60 h planned, 55 h available at the target.');
        expect(panel).not.toHaveTextContent('$');
        view.unmount();

        // The iteration over what the month has: with the money hidden, the planned share of the window is the quantity.
        const accountWide: SupplierQuotaIssue = { code: 'supplier_quota_overcommitted', message_key: 'supplier_quota_overcommitted_account',
            ...account, quota_unit: 'cost', planned_percent: 128.4, window_key: 'month',
            params: { supplier: 'Claude subscription', quota_unit: 'cost', percent_base: null, currency: 'USD', window: 'month',
                resets_at: '2026-02-01T00:00:00Z', planned_units: null, available_units: null, planned_percent: 128.4 } };
        const wide = renderWithProviders(<CapacitySection iteration={{ id: 9, start_date: '2026-01-01', end_date: '2026-01-31' } as Iteration}
            iterations={[]} members={[]} primary quota={[opus({ account_kind: 'api', quota_unit: 'cost', currency: 'USD', weight_per_hour: null })]} quotaIssues={[accountWide]} />);
        const widePanel = await screen.findByRole('status', { name: /Supplier quota/ });
        expect(widePanel).toHaveTextContent('Over-committed across models');
        expect(widePanel).toHaveTextContent('128.4% of what the window has is planned.');
        await changeAppLanguage('ru');
        try {
            expect(await screen.findByRole('status', { name: /Квота поставщика/ })).toHaveTextContent('запланировано 128,4% доступного в окне.');
        } finally {
            await changeAppLanguage('en');
        }
        wide.unmount();
        renderWithProviders(<CapacitySection iteration={{ id: 9, start_date: '2026-01-01', end_date: '2026-01-31' } as Iteration}
            iterations={[]} members={[]} primary />);
        await screen.findByRole('row', { name: /Opus agent/ });
        expect(screen.queryByRole('status', { name: /Supplier quota/ })).not.toBeInTheDocument();
    });
});

describe('effect arithmetic', () => {
    it('scales available hours with the target and is unknown without a quota', () => {
        const at = effectAtTarget(opus(), 50);
        expect(at?.availableHours).toBeCloseTo(27.5);
        expect(at?.overHours).toBeCloseTo(12.5);
        expect(effectAtTarget(opus({ status: 'unknown', available_hours: null }), 50)).toBeNull();
    });
});

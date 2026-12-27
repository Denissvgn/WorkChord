import { describe, expect, it, vi } from 'vitest';
import { screen, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { TeamList } from './TeamList';
import { IterationCapacityLine } from '../iteration/IterationCapacityLine';
import type { CapacityAdjustment, TeamMember } from '../../types/team';

const team = vi.hoisted(() => ({ getByIteration: vi.fn(), getWorkload: vi.fn(), getCapacity: vi.fn() }));
vi.mock('../../services/teamService', () => ({ teamService: team }));
const iterations = vi.hoisted(() => ({ getPlanningReadiness: vi.fn() }));
vi.mock('../../services/iterationService', () => ({ iterationService: iterations }));

const member = (id: number, name: string): TeamMember => ({ id, iteration_id: 9, profile_id: null, name, position: 'Developer', email: '',
    availability_percent: 100, professionalism_coefficient: 1, operational_utilization: 20, profile: null, vacations: [] });
const workload = (id: number, capacity: number, planned: number) => ({ team_member_id: id, name: '', capacity_days: capacity / 8, allocated_days: planned / 8,
    free_days: (capacity - planned) / 8, workload_status: 'green', workload_percent: 0, capacity_hours: capacity, allocated_hours: planned,
    free_hours: capacity - planned, nominal_day_hours: 8 });

describe('capacity picture', () => {
    it('writes the fractions of the capacity breakdown in the interface language', async () => {
        team.getByIteration.mockResolvedValue([member(1, 'Precise')]);
        team.getWorkload.mockResolvedValue(workload(1, 32, 8));
        team.getCapacity.mockResolvedValue({ working_days: 10, vacation_days: 0.5, available_days: 9.5, effective_days: 22 / 3, adjusted_days: 6.6, hours: 176 / 3 });
        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        try {
            const { user } = renderWithProviders(<TeamList iterationId={9} onEdit={vi.fn()} />);
            await user.click(await screen.findByRole('button', { name: i18n.t('teamCapacity.capacityBreakdown') }));
            const value = async (key: string) => (await screen.findByText(i18n.t(key), { selector: 'p' })).nextElementSibling?.textContent;
            expect(await value('teamCapacity.vacationDays')).toBe('0,5');
            expect(await value('teamCapacity.effectiveDays')).toBe('7,33');
            expect(await value('teamCapacity.capacityHours')).toBe('58,67');
            expect(await value('teamCapacity.workingDays')).toBe('10');
        } finally {
            await i18n.changeLanguage('en');
        }
    });
    it('shows hundredths of an hour in the workload cell', async () => {
        team.getByIteration.mockResolvedValue([member(1, 'Precise')]);
        team.getWorkload.mockResolvedValue(workload(1, 29, 29.01));
        renderWithProviders(<TeamList iterationId={9} layout="table" onEdit={vi.fn()} />);
        expect(await screen.findByRole('row', { name: /Precise/ })).toHaveTextContent('29.01 h of 29 h · 0.01 h over');
    });
    it('shows current usage and overload in the table', async () => {
        team.getByIteration.mockResolvedValue([member(1, 'Finished'), member(2, 'Overloaded')]);
        team.getWorkload.mockImplementation(async (id: number) => id === 1 ? workload(1, 32, 0) : workload(2, 32, 40));
        renderWithProviders(<TeamList iterationId={9} layout="table" onEdit={vi.fn()} />);
        const finished = await screen.findByRole('row', { name: /Finished/ });
        const overloaded = screen.getByRole('row', { name: /Overloaded/ });
        expect(within(finished).getByText('0 h of 32 h')).toBeInTheDocument();
        expect(within(finished).queryByText(/over/)).not.toBeInTheDocument();
        expect(overloaded).toHaveTextContent('40 h of 32 h · 8 h over');
    });
    it('shows each person on one scale with hours, a team total, who is over, and the conversion once', async () => {
        team.getByIteration.mockResolvedValue([member(1, 'Ada'), member(2, 'Grace'), member(3, 'Linus')]);
        team.getWorkload.mockImplementation(async (id: number) => id === 1 ? workload(1, 64, 32) : id === 2 ? workload(2, 32, 40) : workload(3, 0, 6));
        renderWithProviders(<TeamList iterationId={9} onEdit={vi.fn()} />);
        expect(await screen.findByText('32 h of 64 h · 32 h free')).toBeInTheDocument();
        expect(screen.getByText('40 h of 32 h · 8 h over')).toBeInTheDocument();
        expect(screen.getByText(/Capacity unknown · 6 h planned/)).toBeInTheDocument();
        expect(await screen.findByText('78 h of 96 h')).toBeInTheDocument();
        expect(screen.getByText('1 person over capacity')).toBeInTheDocument();
        expect(screen.getByText('Hours throughout. One day is 8 h on these calendars.')).toBeInTheDocument();
    });

    it('lists the active dated adjustments of a row under its availability', async () => {
        const adjustment = (id: number, start: string, end: string, percent: number): CapacityAdjustment => ({ id, team_member_id: 1,
            start_date: start, end_date: end, availability_percent: percent, base_availability_percent: 100, reason: 'Shared', active: true });
        team.getByIteration.mockResolvedValue([{ ...member(1, 'Adjusted'), active_adjustments: [
            adjustment(5, '2027-01-04', '2027-01-05', 0), adjustment(6, '2027-01-06', '2027-01-06', 40)] }, member(2, 'Steady')]);
        team.getWorkload.mockImplementation(async (id: number) => workload(id, 64, 8));
        renderWithProviders(<TeamList iterationId={9} layout="table" onEdit={vi.fn()} />);
        const list = await screen.findByRole('list', { name: 'Dated adjustments of Adjusted' });
        expect(within(list).getAllByRole('listitem').map(item => item.textContent)).toEqual([
            '0% on Jan 4, 2027 – Jan 5, 2027', '40% on Jan 6, 2027']);
        expect(screen.getByRole('row', { name: /Adjusted/ })).toHaveTextContent('100%');
        expect(screen.queryByRole('list', { name: /Steady/ })).toBeNull();

        await ensureLanguageResources('ru');
        await i18n.changeLanguage('ru');
        try {
            expect(await screen.findByRole('list', { name: 'Изменения доступности по датам: Adjusted' })).toHaveTextContent('40% — ');
        } finally {
            await i18n.changeLanguage('en');
        }
    });

    it('labels an iteration card with planned hours against capacity, tasks and schedule state', async () => {
        iterations.getPlanningReadiness.mockResolvedValue({ iteration_id: 9, team_member_count: 2, team_capacity_hours: 160, planned_hours: 120,
            assigned_hours: 100, team_members_no_capacity: 0, task_count: 24, tasks_without_assignee: 2, tasks_without_effort: 0, has_schedule: false, risk_count: 0 });
        renderWithProviders(<IterationCapacityLine iterationId={9} />);
        expect(await screen.findByText('Planned 120 h of 160 h · 24 tasks · no schedule saved')).toBeInTheDocument();
    });
});

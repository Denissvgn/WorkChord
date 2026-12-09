import { afterEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { CapacityIssue } from '../../types/gantt';
import { getApiCapacityIssues } from '../../utils/apiError';
import { CapacityIssueList } from './CapacityIssueList';

const close = vi.hoisted(() => vi.fn());
vi.mock('../../services/iterationService', () => ({ iterationService: { close } }));

const conflict = (harbor: Record<string, unknown>, message = 'All work in Harbor delivery is finished: close it to release the capacity it holds.'): CapacityIssue[] => [{
    profile_id: 4, code: 'shared_capacity_overallocated', profile_name: 'Sam Rivera', dates: ['2026-01-05'],
    date_ranges: [{ start_date: '2026-01-05', end_date: '2026-01-05' }],
    iterations: [
        { iteration_id: 1, name: 'January delivery', start_date: '2026-01-05', end_date: '2026-01-30', availability_percent: 100, is_current: true, closable: false },
        { iteration_id: 2, name: 'Harbor delivery', start_date: '2026-01-05', end_date: '2026-01-30', availability_percent: 100, is_current: false, ...harbor },
    ],
    message,
}];

const refusal = {
    response: {
        status: 409,
        data: {
            detail: {
                code: 'shared_capacity_overallocated',
                message: 'Reduce overlapping allocations or change the plan dates before committing.',
                capacity_issues: [{
                    profile_id: 4, code: 'shared_capacity_overallocated', profile_name: 'Sam Rivera',
                    dates: ['2026-01-05', '2026-01-06'],
                    date_ranges: [{ start_date: '2026-01-05', end_date: '2026-01-06' }],
                    iterations: [
                        { iteration_id: 1, name: 'January delivery', start_date: '2026-01-05', end_date: '2026-01-30', availability_percent: 100, is_current: true },
                        { iteration_id: 2, name: 'Harbor delivery', start_date: '2026-01-05', end_date: '2026-01-30', availability_percent: 100, is_current: false },
                    ],
                    message: 'Reduce overlapping allocations or change the plan dates before committing.',
                }],
            },
        },
    },
};

describe('CapacityIssueList', () => {
    afterEach(async () => {
        close.mockReset();
        await i18n.changeLanguage('en');
    });

    it('names the person, the days in conflict and the iterations that share them', () => {
        renderWithProviders(<CapacityIssueList issues={getApiCapacityIssues(refusal)} />);
        const section = screen.getByRole('region', { name: 'Capacity needs attention' });
        expect(section).toHaveTextContent('Sam Rivera is allocated beyond available capacity on');
        expect(section).toHaveTextContent(/Jan(uary)? 5, 2026|5 Jan/);
        expect(section).toHaveTextContent('Shared by iterations: January delivery, Harbor delivery');
    });

    it('shows the sentence for a forecast that exceeds the iteration dates', () => {
        renderWithProviders(<CapacityIssueList issues={[{
            profile_id: null, code: 'schedule_outside_allocation', task_ids: [7, 8],
            message: 'The forecast exceeds its allocation dates. Extend the iteration or move the work before committing.',
        }]} />);
        expect(screen.getByRole('region', { name: 'Capacity needs attention' }))
            .toHaveTextContent('The forecast exceeds its allocation dates.');
    });

    it('shows nothing when the refusal carries no capacity issues', () => {
        expect(getApiCapacityIssues({ response: { data: { detail: 'Not found' } } })).toEqual([]);
        renderWithProviders(<CapacityIssueList issues={[]} />);
        expect(screen.queryByRole('region', { name: 'Capacity needs attention' })).not.toBeInTheDocument();
    });

    it('offers closing a sharing iteration whose work is all finished', async () => {
        close.mockResolvedValue({ revision: 8, can_manage: true, blocking_tasks: {}, closed_on: '2026-01-05', released_hours: 120 });
        const closed = vi.fn();
        const { user } = renderWithProviders(<CapacityIssueList issues={conflict({ closable: true, revision: 7, can_close: true })} onIterationClosed={closed} />);
        expect(screen.getByText('All work in Harbor delivery is finished. Closing a finished iteration releases the capacity it holds from today.')).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Close January delivery' })).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Close Harbor delivery' }));
        await waitFor(() => expect(closed).toHaveBeenCalledWith('Harbor delivery'));
        expect(close).toHaveBeenCalledWith(2, 7);
    });

    it('keeps closing a finished iteration off with the reason it is given', async () => {
        const { user } = renderWithProviders(<CapacityIssueList issues={conflict({ closable: true, revision: 7, can_close: true })} readOnlyReason="This session is read-only." />);
        const button = screen.getByRole('button', { name: 'Close Harbor delivery' });
        expect(button).toBeDisabled();
        expect(button).toHaveAccessibleDescription('This session is read-only.');
        await user.click(button);
        expect(close).not.toHaveBeenCalled();
    });

    it('names a finished iteration without a close action for a reader who cannot close it', () => {
        renderWithProviders(<CapacityIssueList issues={conflict({ closable: true, revision: 7, can_close: false })} />);
        expect(screen.getByText(/All work in Harbor delivery is finished/)).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: /Close/ })).not.toBeInTheDocument();
    });

    it('never offers closing an iteration with open work', () => {
        renderWithProviders(<CapacityIssueList issues={conflict({ closable: false }, 'Reduce overlapping allocations or change the plan dates before committing.')} />);
        expect(screen.queryByText(/is finished/)).not.toBeInTheDocument();
        expect(screen.getByText('Reduce overlapping allocations or change the plan dates before committing.')).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: /Close/ })).not.toBeInTheDocument();
    });

    it('shows the close refusal beside the conflict', async () => {
        close.mockRejectedValue(new Error('offline'));
        const { user } = renderWithProviders(<CapacityIssueList issues={conflict({ closable: true, revision: 7, can_close: true })} />);
        await user.click(screen.getByRole('button', { name: 'Close Harbor delivery' }));
        expect(await screen.findByRole('alert')).toBeInTheDocument();
    });

    it('asks to calculate again when the close is refused for a changed iteration', async () => {
        close.mockRejectedValue({ response: { status: 409, data: { detail: { code: 'iteration_version_conflict', message: 'Stale' } } } });
        const { user } = renderWithProviders(<CapacityIssueList issues={conflict({ closable: true, revision: 7, can_close: true })} />);
        await user.click(screen.getByRole('button', { name: 'Close Harbor delivery' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('Harbor delivery changed after this schedule was calculated. Calculate the schedule again before closing it.');
    });

    const commitment = (code: string): CapacityIssue[] => [{
        profile_id: 4, code, profile_name: 'Sam Rivera', dates: ['2026-01-05'],
        date_ranges: [{ start_date: '2026-01-05', end_date: '2026-01-05' }],
        iterations: [
            { iteration_id: 1, name: 'January delivery', start_date: '2026-01-05', end_date: '2026-01-30', availability_percent: 50, is_current: true, closable: false },
            { iteration_id: 2, name: 'Harbor delivery', start_date: '2026-01-05', end_date: '2026-01-30', availability_percent: 50, is_current: false, closable: false },
        ],
        tasks: [
            { task_id: 7, title: 'Committed analysis', status: 'active', effort_hours: 10, iteration_id: 2, iteration_name: 'Harbor delivery', baseline_start_date: '2026-01-05', baseline_end_date: '2026-01-05' },
            { task_id: 8, title: 'Small fix', status: 'planned', effort_hours: 4, iteration_id: 1, iteration_name: 'January delivery', baseline_start_date: '2026-01-05', baseline_end_date: '2026-01-05' },
        ],
        hidden_task_count: 1,
        message: 'This schedule adds work where Sam Rivera’s saved commitments exceed productive capacity: 2026-01-05.',
    }];

    it('names the person, days, committed tasks and remedy when the schedule adds to saved commitments, in Russian too', async () => {
        const { unmount } = renderWithProviders(<CapacityIssueList issues={commitment('committed_capacity_exceeded')} />);
        const section = screen.getByRole('region', { name: 'Capacity needs attention' });
        expect(section).toHaveTextContent(/Sam Rivera’s saved commitments exceed productive capacity on (Jan(uary)? 5, 2026|5 Jan 2026), and this schedule adds to them\./);
        expect(section).toHaveTextContent('Committed on those days: Committed analysis (Harbor delivery); Small fix (January delivery).');
        expect(section).toHaveTextContent('1 more in projects you cannot open');
        expect(section).toHaveTextContent('Move the new work to other days, accept resolved work that still holds those days, or raise this person’s availability on them.');
        expect(screen.queryByRole('button', { name: /Close/ })).not.toBeInTheDocument();
        unmount();
        await changeAppLanguage('ru');
        renderWithProviders(<CapacityIssueList issues={commitment('committed_capacity_exceeded')} />);
        expect(screen.getByText(/Сохранённые обязательства \(Sam Rivera\) превышают продуктивную мощность: .*, и это расписание их увеличивает\./)).toBeInTheDocument();
        expect(screen.getByText('Обязательства на эти дни: Committed analysis (Harbor delivery); Small fix (January delivery).')).toBeInTheDocument();
        expect(screen.getByText(/^Перенесите новую работу на другие дни/)).toBeInTheDocument();
    });

    it('says saved commitments that predate the schedule do not stop it', () => {
        renderWithProviders(<CapacityIssueList issues={commitment('committed_capacity_preexisting')} />);
        expect(screen.getByRole('region', { name: 'Capacity needs attention' })).toHaveTextContent(
            /Sam Rivera’s saved commitments already exceed productive capacity on .*\. This schedule adds nothing on those days, so it can be applied\./);
        expect(screen.queryByText(/Move the new work/)).not.toBeInTheDocument();
    });

    it('says the forecast, not the iteration, reaches a year without a calendar, in Russian too', async () => {
        const issues: CapacityIssue[] = [{ profile_id: null, code: 'calendar_outside_year', scope: 'forecast', forecast_date: '2027-01-04',
            missing_calendar_years: [2027], message: 'The forecast reaches 2027.' }];
        const { unmount } = renderWithProviders(<CapacityIssueList issues={issues} />);
        expect(screen.getByText(/The forecast reaches 2027, for which no working calendar is selected: its first date without a calendar is (Jan(uary)? 4, 2027|4 Jan)/)).toBeInTheDocument();
        unmount();
        await changeAppLanguage('ru');
        renderWithProviders(<CapacityIssueList issues={issues} />);
        expect(screen.getByText(/Прогноз доходит до 2027 года, для которого не выбран рабочий календарь: первая дата без календаря/)).toBeInTheDocument();
    });
});

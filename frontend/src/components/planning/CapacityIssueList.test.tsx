import { describe, expect, it } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { getApiCapacityIssues } from '../../utils/apiError';
import { CapacityIssueList } from './CapacityIssueList';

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
});

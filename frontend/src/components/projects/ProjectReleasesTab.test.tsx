import { expect, it } from 'vitest';
import { screen, within } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { ProjectReleasesTab } from './ProjectReleasesTab';
import type { Release } from '../../types/release';

const release = (id: number, overrides: Partial<Release>): Release => ({
    id, project_id: 1, name: `Release ${id}`, status: 'planned', version: '3.2.0', task_ids: [], tasks: [],
    created_at: '2026-11-20T00:00:00Z', updated_at: '2026-11-20T00:00:00Z', ...overrides,
} as Release);

it('lists canceled and archived releases apart from the live one they duplicate', () => {
    renderWithProviders(<ProjectReleasesTab isLoading={false} onCreate={() => undefined} releases={[
        release(9, { name: 'Atlas 3.2.0', status: 'building' }),
        release(8, { name: 'Atlas 3.2.0 (original)', status: 'canceled', archived_at: '2026-12-02T10:00:00Z' }),
        release(10, { name: 'Atlas 3.2.0 (recreated)', status: 'building', archived_at: '2026-12-02T10:00:00Z' }),
        release(7, { name: 'Old canceled', status: 'canceled' }),
        release(6, { name: 'Shipped', status: 'shipped' }),
    ]} />);
    const historical = screen.getByTestId('historical-releases');
    expect(within(historical).getByRole('heading', { name: 'Canceled and archived' })).toBeVisible();
    const historicalNames = within(historical).getAllByRole('link').map(link => link.textContent);
    expect(historicalNames).toHaveLength(3);
    expect(historicalNames.join(' ')).toContain('(original)');
    expect(historicalNames.join(' ')).toContain('(recreated)');
    expect(historicalNames.join(' ')).toContain('Old canceled');
    expect(within(historical).getAllByText('Archived')).toHaveLength(2);
    // The live release is the only one under Upcoming, so it cannot be mistaken for a duplicate.
    const upcoming = screen.getByRole('heading', { name: 'Upcoming' }).parentElement as HTMLElement;
    expect(within(upcoming).getAllByRole('link').map(link => link.textContent?.includes('Atlas 3.2.0'))).toEqual([true]);
    expect(within(upcoming).queryByText(/recreated|original/)).not.toBeInTheDocument();
});

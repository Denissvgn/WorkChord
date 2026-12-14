import { beforeEach, expect, it, vi } from 'vitest';
import { act, screen, waitFor } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { changeAppLanguage } from '../../i18n/i18n';
import type { Task } from '../../types/task';
import { QuotaReviewPanel } from './QuotaReviewPanel';

const reviewQuota = vi.hoisted(() => vi.fn());
vi.mock('../../services/iterationService', () => ({ iterationService: { reviewQuota } }));

const review = {
    digest: 'c'.repeat(64), at_risk_task_ids: [4], observed_at: '2026-03-10T09:00:00Z',
    expires_at: new Date(Date.now() + 60 * 60 * 1000).toISOString(), allowed_task_id: null, allowed_task_version: null,
};
const tasks = [3, 4, 5, 6].map(id => ({
    id, version: 2, iteration_id: id === 6 ? 7 : 1, title: 'Task ' + id, status: 'active',
    retained_work: id === 5 ? null : { run_id: 2, kind: 'local_commit' },
})) as Task[];

beforeEach(async () => {
    reviewQuota.mockReset();
    await changeAppLanguage('en');
});

it('limits review to unaffected retained work and refreshes the forecast after a refusal', async () => {
    reviewQuota.mockRejectedValueOnce(new Error('Forecast changed'));
    const { user, queryClient } = renderWithProviders(
        <QuotaReviewPanel review={review} tasks={tasks} iterationId={1} canDecide />,
    );
    const refresh = vi.spyOn(queryClient, 'invalidateQueries');
    expect(screen.getAllByRole('option')).toHaveLength(2);
    await user.selectOptions(screen.getByRole('combobox'), '3');
    const allow = screen.getByRole('button', { name: 'Allow this task' });
    expect(allow).toBeDisabled();
    await user.type(screen.getByRole('textbox'), '  Enough room  ');
    await user.click(allow);
    expect(await screen.findByRole('alert')).toBeVisible();
    expect(reviewQuota.mock.calls[0][0]).toEqual({ iterationId: 1, data: {
        digest: review.digest, task_id: 3, task_version: 2, decision: 'allow', reason: 'Enough room',
    } });
    expect(refresh).toHaveBeenCalledWith({ queryKey: ['planning-navigation-summary', 1] });
});

it('shows the scoped decision to a reader and lets an operator withdraw only that decision', async () => {
    const allowed = { ...review, allowed_task_id: 3, allowed_task_version: 2 };
    const props = { review: allowed, tasks, iterationId: 1 };
    const { user, rerender } = renderWithProviders(<QuotaReviewPanel {...props} canDecide={false} />);
    expect(screen.getByRole('status')).toHaveTextContent('Task #3');
    expect(screen.queryByRole('button')).toBeNull();
    rerender(<QuotaReviewPanel {...props} canDecide />);
    expect(screen.queryByRole('combobox')).toBeNull();
    await user.type(screen.getByRole('textbox'), 'Wait for next window');
    await user.click(screen.getByRole('button', { name: 'Withdraw permission' }));
    await waitFor(() => expect(reviewQuota).toHaveBeenCalledOnce());
    expect(reviewQuota.mock.calls[0][0].data).toEqual({ digest: review.digest, task_id: 3,
        task_version: 2, decision: 'hold', reason: 'Wait for next window' });
});

it('stops showing an allowance as soon as the observation expires', () => {
    vi.useFakeTimers();
    try {
        const allowed = { ...review, expires_at: new Date(Date.now() + 1000).toISOString(),
            allowed_task_id: 3, allowed_task_version: 2 };
        renderWithProviders(<QuotaReviewPanel review={allowed} tasks={tasks} iterationId={1} canDecide />);
        expect(screen.getByRole('status')).toHaveTextContent('Task #3');
        act(() => vi.advanceTimersByTime(1001));
        expect(screen.getByRole('status')).toHaveTextContent('expired');
        expect(screen.queryByRole('button')).toBeNull();
    } finally {
        vi.useRealTimers();
    }
});

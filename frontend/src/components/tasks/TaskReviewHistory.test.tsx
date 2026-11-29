import { expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { Task } from '../../types/task';
import { TaskReviewHistory } from './TaskReviewHistory';

vi.mock('../../services/taskService', () => ({ taskService: { reviews: vi.fn().mockResolvedValue([
    { id: 1, brief_revision: 1, artifact_revision: 1, verdict: 'reject', kind: 'review', principal_id: 5, created_at: '2026-01-01T00:00:00Z' },
    { id: 2, brief_revision: 2, artifact_revision: 2, verdict: 'accept', kind: 'review', principal_id: 6, created_at: '2026-01-02T00:00:00Z' },
]) } }));

it('labels reviews against the task revisions without asserting candidate currency', async () => {
    renderWithProviders(<TaskReviewHistory task={{ id: 1, version: 3, brief_revision: 2, artifact_revision: 2 } as Task} />);
    expect(await screen.findByText(/Superseded revisions/)).toBeInTheDocument();
    expect(screen.getByText(/Current revisions; candidate currency unknown/)).toBeInTheDocument();
});

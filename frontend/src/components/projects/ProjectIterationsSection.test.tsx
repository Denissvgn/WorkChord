import { describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { renderWithProviders } from '../../test/renderWithProviders';
import { memberIdentity } from '../../test/identityFixtures';
import type { Iteration } from '../../types/iteration';
import { ProjectIterationsSection } from './ProjectIterationsSection';

vi.mock('../../services/iterationService', () => ({ iterationService: { getAll: vi.fn().mockResolvedValue([]), update: vi.fn() } }));
vi.mock('../../services/planningInputService', () => ({ planningInputService: { readInitial: vi.fn() } }));

const iteration = { id: 3, name: 'Sprint 3', project_id: 1, start_date: '2026-12-01', end_date: '2026-12-14', working_days: 10 } as unknown as Iteration;
const renderAs = (access: 'observe' | 'full') => renderWithProviders(
    <ProjectIterationsSection projectId={1} projectName="Atlas" iterations={[iteration]} isLoading={false} />,
    { identity: memberIdentity({ access, projects: { '1': 'editor' } }) });

describe('project iterations in a read-only session', () => {
    it('lists the iterations but keeps attaching, creating, editing and removing off with the reason', async () => {
        const { user } = renderAs('observe');
        expect(screen.getByText('Sprint 3')).toBeVisible();
        for (const name of ['Attach unscoped iteration', 'Create project iteration', 'Edit', 'Remove from project']) {
            const button = screen.getByRole('button', { name });
            expect(button).toBeDisabled();
            expect(button).toHaveAccessibleDescription('This session is read-only.');
        }
        await user.click(screen.getByRole('button', { name: 'Create project iteration' }));
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });

    it('leaves the same actions open in an editable session', () => {
        renderAs('full');
        for (const name of ['Attach unscoped iteration', 'Create project iteration', 'Edit', 'Remove from project']) {
            expect(screen.getByRole('button', { name })).toBeEnabled();
        }
    });
});

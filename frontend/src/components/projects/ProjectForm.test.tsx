import { beforeEach, describe, expect, it, vi } from 'vitest';
import { screen, waitFor } from '@testing-library/react';
import { AxiosError } from 'axios';
import { renderWithProviders } from '../../test/renderWithProviders';
import { ProjectForm } from './ProjectForm';
import type { Project } from '../../types/project';

const teamOptions = vi.hoisted(() => ({ list: vi.fn(), directory: vi.fn() }));
vi.mock('../../services/operatingTeamService', async importOriginal => {
    const original = await importOriginal<typeof import('../../services/operatingTeamService')>();
    return { ...original, operatingTeamService: { ...original.operatingTeamService, ...teamOptions } };
});

const projects = vi.hoisted(() => ({ getInitiatives: vi.fn(), getTasks: vi.fn(), create: vi.fn(), update: vi.fn() }));
vi.mock('../../services/projectService', () => ({ projectService: projects }));
vi.mock('../../services/teamService', () => ({ teamService: { getProfiles: vi.fn().mockResolvedValue([{ id: 5, display_name: 'Priya Nair', profile_kind: 'human' }]) } }));
vi.mock('../../services/templateService', () => ({ templateService: { getAll: vi.fn().mockResolvedValue([]) } }));
const planning = vi.hoisted(() => ({ readInitial: vi.fn() }));
vi.mock('../../services/planningInputService', () => ({ planningInputService: planning }));

const project = { id: 3, name: 'Calendar import', description: '', status: 'active', health: 'on_track', owner_id: null, owner: null, owner_profile_id: null,
    owner_profile: null, initiative_id: null, initiative: null, start_date: null, target_date: null, completed_at: null, sort_order: 10,
    created_at: '2026-11-01T00:00:00Z', updated_at: '2026-11-01T00:00:00Z' } as unknown as Project;

beforeEach(() => {
    vi.clearAllMocks();
    teamOptions.list.mockResolvedValue([{ id: 20, name: 'Editors', archived: false, roster_complete: true, version: 1, members: [{ id: 5, kind: 'person' }] }]);
    teamOptions.directory.mockResolvedValue({ items: [], next_offset: null, required: true });
    projects.getTasks.mockResolvedValue([]);
});

describe('ProjectForm', () => {
    it('shows dates and owner without expanding anything', async () => {
        projects.getInitiatives.mockResolvedValue([]);
        renderWithProviders(<ProjectForm onSuccess={vi.fn()} onCancel={vi.fn()} />);
        expect(await screen.findByLabelText('Start date')).toBeVisible();
        expect(screen.getByLabelText('Target date')).toBeVisible();
        expect(screen.getByRole('combobox', { name: 'Owner' })).toBeVisible();
    });

    it('shows the revision controls only after a save meets a newer version', async () => {
        projects.getInitiatives.mockResolvedValue([]);
        planning.readInitial.mockResolvedValue({ resource: project, resource_id: 3, expected_revisions: { 3: 2 }, complete: true });
        projects.update.mockRejectedValue(new AxiosError('Conflict', '409', undefined, undefined, { status: 409, data: { detail: 'Project changed.' } } as never));
        const { user } = renderWithProviders(<ProjectForm initialData={project} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        const save = await screen.findByRole('button', { name: /Update project/ });
        expect(screen.queryByText(/Someone changed this project/)).toBeNull();
        await waitFor(() => expect(save).toBeEnabled());
        await user.click(save);
        expect(await screen.findByText(/Someone changed this project/)).toBeInTheDocument();
    });

    it('requires an explicit team for a standalone project', async () => {
        projects.getInitiatives.mockResolvedValue([]);
        projects.create.mockResolvedValue(project);
        const { user } = renderWithProviders(<ProjectForm onSuccess={vi.fn()} onCancel={vi.fn()} />);
        await user.type(await screen.findByRole('textbox', { name: 'Project name' }), 'New project');
        const selector = screen.getByRole('combobox', { name: /^Operating team/ });
        await waitFor(() => expect(selector).toBeEnabled());
        const save = screen.getByRole('button', { name: 'Create project' });
        expect(save).toBeDisabled();
        await user.selectOptions(selector, '20');
        await user.click(save);
        await waitFor(() => expect(projects.create).toHaveBeenCalledWith(expect.objectContaining({ team_override_id: 20 })));
    });

    it('restores inheritance only after reviewing affected work', async () => {
        const override = { ...project, initiative_id: 27, team_override_id: 20, team_revision: 'reviewed-scope' };
        projects.getInitiatives.mockResolvedValue([{ id: 27, name: 'Review', team_id: 20 }]);
        planning.readInitial.mockResolvedValue({ resource: override, resource_id: 3, expected_revisions: { 3: 2 }, complete: true });
        projects.update.mockResolvedValue(project);
        const { user } = renderWithProviders(<ProjectForm initialData={override} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        const selector = await screen.findByRole('combobox', { name: /^Operating team/ });
        await screen.findByRole('option', { name: 'Inherit from initiative · Editors' });
        await user.selectOptions(selector, '');
        const save = screen.getByRole('button', { name: 'Update project' });
        expect(save).toBeDisabled();
        await user.click(await screen.findByRole('checkbox', { name: 'I reviewed the affected work.' }));
        await user.click(save);
        await waitFor(() => expect(projects.update).toHaveBeenCalledWith(3, expect.objectContaining({
            team_override_id: null, expected_team_revision: 'reviewed-scope',
        }), { 3: 2 }));
    });

});

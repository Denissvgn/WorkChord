import { screen, waitFor, within } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { adminIdentity, memberIdentity } from '../../test/identityFixtures';
import { renderWithProviders } from '../../test/renderWithProviders';
import { OperatingTeams } from './OperatingTeams';
import { ActorDirectoryBrowser } from './ActorDirectoryBrowser';
import { teamService } from '../../services/teamService';
import { projectService } from '../../services/projectService';
import { TeamReview } from './TeamReview';
import type { TeamTransition } from '../../services/operatingTeamService';

const service = vi.hoisted(() => ({ list: vi.fn(), directory: vi.fn(), create: vi.fn(), change: vi.fn(), transition: vi.fn() }));
vi.mock('../../services/operatingTeamService', async importOriginal => {
    const original = await importOriginal<typeof import('../../services/operatingTeamService')>();
    return { ...original, operatingTeamService: service };
});

const alice = { id: 4, kind: 'person', profile_id: 4, display_name: 'Alice', role: 'person', available: true, capabilities: [] };
const assistant = { id: 4, kind: 'agent', profile_id: 40, display_name: 'Alice', role: 'worker', available: true, capabilities: [] };

const report: TeamTransition = {
    required: true, truncated: false, unmapped_initiatives: [7], unmapped_projects: [7], shared_profiles: [8],
    unlinked_agents: [11], unmapped_allocations: [1, 2, 3, 4, 5, 6],
    records: {
        unmapped_initiatives: [{ id: 7, name: 'Atlas', description: 'Deliver the roadmap' }],
        unmapped_projects: [{ id: 7, name: 'Delivery tools', description: 'Build tools', initiative_name: 'Atlas' }],
        shared_profiles: [{ id: 8, name: 'Alex' }],
        unlinked_agents: [{ id: 11, name: 'Build agent', role: 'worker' }],
        unmapped_allocations: Array.from({ length: 6 }, (_, index) => ({
            id: index + 1, name: 'Member ' + (index + 1), description: 'Analyst', iteration_id: 4,
            iteration_name: 'Autumn', project_id: 7, project_name: 'Delivery tools',
        })),
    },
};

describe('operating teams', () => {
    it('reviews names in context, pages long groups, and filters across names and descriptions', async () => {
        const { user } = renderWithProviders(<TeamReview report={report} />, { identity: adminIdentity() });
        expect(screen.getByText('Deliver the roadmap')).toBeVisible();
        await user.click(screen.getByText('Projects without an effective team'));
        expect(screen.getByText('Initiative · Atlas')).toBeVisible();
        expect(screen.getByRole('button', { name: 'Edit Delivery tools (#7)' })).toBeVisible();
        await user.click(screen.getByText('Capacity rows without a profile'));
        expect(screen.getByText('1–5 of 6')).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Next page' }));
        expect(screen.getByText('Member 6')).toBeVisible();
        expect(screen.getByText(/Project · Delivery tools.*Iteration · Autumn/)).toBeVisible();
        expect(screen.getByRole('link', { name: 'Open capacity' })).toHaveAttribute('href', '/plan?step=team&iteration=4&project=7');
        const search = screen.getByRole('searchbox');
        await user.type(search, 'analyst');
        expect(screen.getByText('Member 1')).toBeVisible();
        expect(screen.queryByText('Atlas')).not.toBeInTheDocument();
        await user.clear(search);
        await user.type(search, 'build');
        expect(screen.getByRole('link', { name: 'View agent' })).toHaveAttribute('href', '/team?actorId=11');
        expect(screen.getByText('Build tools')).toBeVisible();
        await user.type(search, ' unknown');
        expect(screen.getByText('No records match your search.')).toBeVisible();
    });

    it('opens the current initiative in the existing editor without saving it', async () => {
        const read = vi.spyOn(projectService, 'getInitiativeById').mockResolvedValue({
            id: 7, name: 'Atlas current', description: 'Current plan', health: 'unknown',
        } as Awaited<ReturnType<typeof projectService.getInitiativeById>>);
        const profiles = vi.spyOn(teamService, 'getProfiles').mockResolvedValue([]);
        service.list.mockResolvedValue([]);
        service.directory.mockResolvedValue({ items: [], required: true, next_offset: null, roster_complete: true });
        try {
            const { user } = renderWithProviders(<TeamReview report={report} />, { identity: adminIdentity() });
            await user.click(screen.getByRole('button', { name: 'Edit Atlas (#7)' }));
            const drawer = within(await screen.findByRole('dialog'));
            expect(await drawer.findByDisplayValue('Atlas current')).toBeVisible();
            expect(read).toHaveBeenCalledWith(7);
            await user.click(drawer.getByRole('button', { name: 'Cancel' }));
            expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        } finally {
            read.mockRestore();
            profiles.mockRestore();
        }
    });

    it.each(['delete', 'archive'] as const)('reviews the disabled agent by ID before choosing %s', async action => {
        const inactive = { ...assistant, profile_id: null, available: false, reason: 'inactive' };
        const old = { ...inactive, id: 5, display_name: 'Archived worker', reason: 'archived' };
        const page = { items: [old, inactive], next_offset: null, roster_complete: true };
        service.directory.mockResolvedValue(page);
        const plan = { name: 'worker', revision: 'a'.repeat(64), action, bindings: 0, project_grants: 0,
            setup_members: 0, setup_receipts: 0, assignments: 0, task_events: 0, blockers: [], protected_reason: null };
        const preview = vi.spyOn(teamService, 'previewAgentDeletion').mockResolvedValue(plan);
        const apply = vi.spyOn(teamService, action === 'archive' ? 'archiveAgent' : 'deleteAgent').mockResolvedValue(plan);
        try {
            const { user } = renderWithProviders(<ActorDirectoryBrowser onOpen={vi.fn()} />, { identity: adminIdentity() });
            await user.click(await screen.findByRole('button', { name: 'Clean up agent Alice · Agent #4' }));
            expect(screen.queryByText(/Archived worker/)).not.toBeInTheDocument();
            expect(preview).toHaveBeenCalledWith(4);
            expect(apply).not.toHaveBeenCalled();
            service.directory.mockResolvedValue({ ...page, items: [] });
            await user.click(await screen.findByRole('button', { name: action === 'archive' ? 'Archive agent' : 'Permanently delete' }));
            await waitFor(() => expect(apply).toHaveBeenCalledWith(4, plan.revision));
            await waitFor(() => expect(screen.queryByText('Alice · Agent #4')).not.toBeInTheDocument());
        } finally {
            preview.mockRestore();
            apply.mockRestore();
        }
    });

    it('does not give a plain reader cleanup controls', async () => {
        service.directory.mockResolvedValue({ items: [{ ...assistant, profile_id: null, available: false, reason: 'inactive' }],
            next_offset: null, roster_complete: true });
        renderWithProviders(<ActorDirectoryBrowser onOpen={vi.fn()} />, { identity: memberIdentity() });
        expect(await screen.findByText('Alice · Agent #4')).toBeVisible();
        expect(screen.queryByRole('button', { name: /Clean up agent/ })).not.toBeInTheDocument();
    });

    it('reviews two distinct typed references with matching names and IDs', async () => {
        service.list.mockResolvedValue([]);
        service.transition.mockResolvedValue({ required: true, unmapped_initiatives: [], unmapped_projects: [], unlinked_agents: [], shared_profiles: [], unmapped_allocations: [], truncated: false });
        service.directory.mockResolvedValue({ items: [alice, assistant], next_offset: null, roster_complete: true });
        service.create.mockResolvedValue({});
        const { user } = renderWithProviders(<OperatingTeams />, { identity: adminIdentity() });
        await user.click(screen.getByRole('button', { name: 'New operating team' }));
        const dialog = within(screen.getByRole('dialog'));
        await user.type(dialog.getByRole('textbox', { name: /^Team name/ }), 'Research');
        await user.click(await dialog.findByRole('checkbox', { name: 'Alice · Person #4' }));
        await user.click(dialog.getByRole('checkbox', { name: 'Alice · Agent #4' }));
        await user.click(dialog.getByRole('button', { name: 'Review team changes' }));
        expect(dialog.getByText('Alice · Person #4')).toBeVisible();
        expect(dialog.getByText('Alice · Agent #4')).toBeVisible();
        expect(service.create).not.toHaveBeenCalled();
        await user.click(dialog.getByRole('button', { name: 'Save' }));
        await waitFor(() => expect(service.create).toHaveBeenCalledWith({
            name: 'Research', members: [{ kind: 'person', id: 4 }, { kind: 'agent', id: 4 }],
        }));
    });
});

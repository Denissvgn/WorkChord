import { screen, waitFor, within } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { adminIdentity } from '../../test/identityFixtures';
import { renderWithProviders } from '../../test/renderWithProviders';
import { OperatingTeams } from './OperatingTeams';

const service = vi.hoisted(() => ({ list: vi.fn(), directory: vi.fn(), create: vi.fn(), change: vi.fn(), transition: vi.fn() }));
vi.mock('../../services/operatingTeamService', async importOriginal => {
    const original = await importOriginal<typeof import('../../services/operatingTeamService')>();
    return { ...original, operatingTeamService: service };
});

const alice = { id: 4, kind: 'person', profile_id: 4, display_name: 'Alice', role: 'person', available: true, capabilities: [] };
const assistant = { id: 4, kind: 'agent', profile_id: 40, display_name: 'Alice', role: 'worker', available: true, capabilities: [] };

describe('operating teams', () => {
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

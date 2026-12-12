import { act, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { renderWithProviders } from '../../test/renderWithProviders';
import type { TeamMember } from '../../types/team';
import type { DirectoryActor } from '../../services/operatingTeamService';
import { TeamForm } from './TeamForm';

const roster = vi.hoisted(() => vi.fn());
vi.mock('../../services/operatingTeamService', async importOriginal => {
    const original = await importOriginal<typeof import('../../services/operatingTeamService')>();
    return { ...original, operatingTeamService: { ...original.operatingTeamService, roster } };
});

const people = [
    { id: 4, profile_id: 4, display_name: 'Grace Hopper', kind: 'person', role: 'person', available: true, reason: null, capabilities: [] },
    { id: 8, profile_id: 3, display_name: 'Build agent', kind: 'agent', role: 'worker', available: true, reason: null, capabilities: [] },
] satisfies DirectoryActor[];

const planningMock = vi.hoisted(() => ({ readInitial: vi.fn() }));
vi.mock('../../services/planningInputService', () => ({ planningInputService: planningMock }));

const teamServiceMock = vi.hoisted(() => ({
    getProfiles: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
}));

vi.mock('../../services/teamService', () => ({
    teamService: teamServiceMock,
}));

const memberFixture = (overrides: Partial<TeamMember> = {}): TeamMember => ({
    id: 17,
    iteration_id: 9,
    profile_id: null,
    name: 'Ada Lovelace',
    position: 'Developer',
    email: '',
    availability_percent: 100,
    professionalism_coefficient: 1,
    operational_utilization: 20,
    profile: null,
    vacations: [],
    ...overrides,
});

const deferred = <T,>() => {
    let resolve!: (value: T) => void;
    const promise = new Promise<T>(next => {
        resolve = next;
    });
    return { promise, resolve };
};

describe('TeamForm', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        planningMock.readInitial.mockResolvedValue({ resource: memberFixture(), resource_id: 9, expected_revisions: { 9: 4, 10: 8 }, complete: true });
        roster.mockResolvedValue({ items: people, roster_complete: true, required: true });
        teamServiceMock.create.mockResolvedValue(memberFixture());
        teamServiceMock.update.mockResolvedValue(memberFixture());
    });

    it('blocks staffing on a directory failure and allows retry without free entry', async () => {
        roster.mockRejectedValueOnce(new Error('Directory is offline'));
        const { user } = renderWithProviders(<TeamForm iterationId={9} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        expect(await screen.findByRole('alert')).toHaveTextContent('The actor directory could not be loaded.');
        expect(screen.getByRole('combobox', { name: 'Staffing actor' })).toBeDisabled();
        expect(screen.queryByRole('textbox', { name: 'Person' })).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Add capacity' })).toBeDisabled();
        await user.click(screen.getByRole('button', { name: 'Retry' }));
        await user.selectOptions(await screen.findByRole('combobox', { name: 'Staffing actor' }), 'person:4');
        await user.click(screen.getByRole('button', { name: 'Add capacity' }));
        await waitFor(() => expect(teamServiceMock.create).toHaveBeenCalledWith(
            9, expect.objectContaining({ name: 'Grace Hopper', profile_id: 4 }), { 9: 4, 10: 8 },
        ));
    });

    it('reports dirty and pending state while freezing fields and cancel during submission', async () => {
        const createRequest = deferred<TeamMember>();
        teamServiceMock.create.mockReturnValueOnce(createRequest.promise);
        const onCancel = vi.fn();
        const onSuccess = vi.fn();
        const onStateChange = vi.fn();
        const { user } = renderWithProviders(
            <TeamForm
                iterationId={9}
                onSuccess={onSuccess}
                onCancel={onCancel}
                onStateChange={onStateChange}
            />,
        );

        const actor = await screen.findByRole('combobox', { name: 'Staffing actor' });
        await waitFor(() => {
            expect(onStateChange).toHaveBeenLastCalledWith({ dirty: false, pending: false });
        });

        await user.selectOptions(actor, 'person:4');
        await waitFor(() => {
            expect(onStateChange).toHaveBeenLastCalledWith({ dirty: true, pending: false });
        });

        await user.click(screen.getByRole('button', { name: 'Add capacity' }));
        await waitFor(() => {
            expect(onStateChange).toHaveBeenLastCalledWith({ dirty: true, pending: true });
        });

        const cancelButton = screen.getByRole('button', { name: 'Cancel' });
        expect(actor).toBeDisabled();
        expect(screen.getByRole('textbox', { name: 'Iteration role' })).toBeDisabled();
        expect(cancelButton).toBeDisabled();
        await user.click(cancelButton);
        expect(onCancel).not.toHaveBeenCalled();

        await act(async () => {
            createRequest.resolve(memberFixture());
        });

        await waitFor(() => {
            expect(onSuccess).toHaveBeenCalledOnce();
            expect(onStateChange).toHaveBeenLastCalledWith({ dirty: true, pending: false });
        });
        expect(actor).toBeEnabled();
    });

    it('announces mutation failures while preserving the editable draft', async () => {
        teamServiceMock.create.mockRejectedValueOnce({
            response: {
                status: 400,
                data: { detail: 'This profile is already assigned.' },
            },
        });
        const { user } = renderWithProviders(
            <TeamForm
                iterationId={9}
                onSuccess={vi.fn()}
                onCancel={vi.fn()}
            />,
        );

        const actor = await screen.findByRole('combobox', { name: 'Staffing actor' });
        await waitFor(() => expect(actor).toBeEnabled());
        await user.selectOptions(actor, 'person:4');
        await user.type(screen.getByRole('textbox', { name: 'Iteration role' }), ' revised');
        await user.click(screen.getByRole('button', { name: 'Add capacity' }));

        expect(await screen.findByRole('alert')).toHaveTextContent(
            'This profile is already assigned.',
        );
        expect(actor).toHaveValue('person:4');
        expect(actor).toBeEnabled();
    });

    it('starts a new agent capacity row with no overhead and says what its number means', async () => {
        const { user } = renderWithProviders(<TeamForm iterationId={9} onSuccess={vi.fn()} onCancel={vi.fn()} />);
        const profile = await screen.findByRole('combobox', { name: 'Staffing actor' });
        await waitFor(() => expect(profile).toBeEnabled());
        await user.selectOptions(profile, 'agent:8');
        expect(screen.getByText(/For an agent, capacity is the hours it can take work/)).toBeInTheDocument();
        expect(screen.getByRole('spinbutton', { name: /Overhead|Utilization/i })).toHaveValue(0);
        await user.selectOptions(profile, 'person:4');
        expect(screen.getByRole('spinbutton', { name: /Overhead|Utilization/i })).toHaveValue(20);
        expect(screen.getByText(/working hours on the calendar/)).toBeInTheDocument();
    });
});

import { act, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClientProvider } from '@tanstack/react-query';
import { createMemoryRouter, RouterProvider } from 'react-router-dom';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { adminAccess } from '../../test/adminAccessMock';
import type {
    AgentActor,
    AgentActorRosterItem,
    AgentCapabilities,
    AgentModelBinding,
    AgentModelCatalogEntry,
} from '../../types/agent';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { ToastProvider } from '../feedback/ToastProvider';
import { AgentModelAdministration } from './AgentModelAdministration';
import TeamPage from '../../pages/TeamPage';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import fixture from '../../test/fixtures/agentReasonRefusals.json';
import { setTestIdentity, testAdminIdentity } from '../../test/adminSession';
import { confirmedLocalIdentity, localIdentity } from '../../test/identityFixtures';
import { identityService } from '../../features/identity/identityService';
import { useIdentity } from '../../features/identity/identityContext';
import { isAdminIdentity } from '../../features/identity/adminState';

const agentAccessMock = vi.hoisted(() => ({
    useAgentAccess: vi.fn(),
}));
const adminAccessMock = vi.hoisted(() => ({
    useAdminAccess: vi.fn(),
}));

const localSession = () => testAdminIdentity() ?? localIdentity();

const cleanupService = vi.hoisted(() => ({ previewModelCleanup: vi.fn(), cleanModels: vi.fn(), previewBindingCleanup: vi.fn(), cleanBindings: vi.fn() }));
vi.mock('../../services/teamService', async importOriginal => {
    const actual = await importOriginal<typeof import('../../services/teamService')>();
    return { ...actual, teamService: { ...actual.teamService, ...cleanupService } };
});

const agentServiceMock = vi.hoisted(() => ({
    getCapabilities: vi.fn(),
    getActorRoster: vi.fn(),
    getModelCatalog: vi.fn(),
    getModelBindings: vi.fn(),
    createModelCatalogEntry: vi.fn(),
    updateModelCatalogEntry: vi.fn(),
    disableModelCatalogEntry: vi.fn(),
    createModelBinding: vi.fn(),
    updateModelBinding: vi.fn(),
    disableModelBinding: vi.fn(),
}));

vi.mock('../../hooks/useAgentAccess', () => agentAccessMock);
vi.mock('../../hooks/useAdminAccess', () => adminAccessMock);
vi.mock('../../services/agentService', () => ({
    agentService: agentServiceMock,
}));

const actorFixture = (overrides: Partial<AgentActor> = {}): AgentActor => ({
    id: 1,
    name: 'planning-pm',
    display_name: 'Planning PM',
    scopes: ['planning:read'],
    enabled: true,
    role: 'pm',
    profile_id: 10,
    work_policy: 'assigned_only',
    max_parallel_work: 1,
    queue_revision: 2,
    created_at: '2026-07-28T10:00:00Z',
    last_seen_at: '2026-07-28T10:30:00Z',
    ...overrides,
});

const catalogFixture = (
    overrides: Partial<AgentModelCatalogEntry> = {},
): AgentModelCatalogEntry => ({
    id: 11,
    key: 'balanced-code',
    provider: 'configured-provider',
    configured_model_alias: 'Balanced Code',
    reasoning_tier: 2,
    context_tier: 'medium',
    modality_tags: ['text'],
    cost_tier: 'medium',
    local_first: false,
    effort: 'unknown',
    latency_tier: 'balanced',
    enabled: true,
    revision: 3,
    last_verified_at: '2026-07-28T09:00:00Z',
    created_at: '2026-07-28T08:00:00Z',
    updated_at: '2026-07-28T09:00:00Z',
    ...overrides,
});

const bindingFixture = (
    overrides: Partial<AgentModelBinding> = {},
): AgentModelBinding => ({
    id: 21,
    actor_id: 2,
    model_catalog_id: 11,
    is_default: true,
    enabled: true,
    tool_tags: ['code-edit'],
    data_policy_tags: ['private-code'],
    revision: 4,
    model_catalog_key: 'balanced-code',
    selectable: true,
    model_catalog: catalogFixture(),
    live_assignment_count: 1,
    historical_assignment_count: 2,
    run_reference_count: 3,
    created_at: '2026-07-28T08:15:00Z',
    updated_at: '2026-07-28T09:15:00Z',
    ...overrides,
});

const rosterFixture = (
    overrides: Partial<AgentActorRosterItem> = {},
): AgentActorRosterItem => ({
    ...actorFixture({
        id: 2,
        name: 'worker-alpha',
        display_name: 'Worker Alpha',
        scopes: ['tasks:read'],
        role: 'worker',
        profile_id: 20,
        queue_revision: 7,
    }),
    actor_revision: 4,
    profile_revision: 'p20-rev4',
    profile: {
        id: 20,
        revision: 'p20-rev4',
        display_name: 'Frontend Worker',
        automation_enabled: true,
        profile_kind: 'agent',
        assignment_modes: ['execution'],
        skills: [],
        updated_at: '2026-07-28T09:10:00Z',
    },
    eligible_model_bindings: [bindingFixture()],
    queued_assignments: 2,
    accepted_assignments: 1,
    running_runs: 1,
    ...overrides,
});

const capabilitiesFixture = (scopes: string[]): AgentCapabilities => ({
    server_version: '1.6.2',
    api_contract: 'workchord-agent/v1',
    actor: actorFixture({ scopes }),
    scopes,
    lease_limits: {
        minimum_seconds: 60,
        default_seconds: 3600,
        maximum_seconds: 86400,
    },
    features: ['actor-roster-v1', 'model-aware-routing-v1'],
    model_aware_routing: {
        configured_mode: 'enforced',
        effective_mode: 'enforced',
        feature_advertised: true,
        blocker_codes: [],
        topology_readiness: {
            schema_version: 'model-aware-routing-topology-readiness-v1',
            status: 'ready',
            source: 'agent-team-master-v1',
            topology_id: 'routing-topology-1',
            topology_revision: 1,
            blocker_codes: [],
        },
    },
    recommended_skills: {},
    lifecycle_actions: [],
    skill_catalog_version: null,
    skill_catalog_url: null,
    skill_discovery_url: null,
});

describe('AgentModelAdministration', () => {
    beforeEach(() => {
        // Locked is a trusted-local browser the server has not confirmed; tests that unlock switch it.
        setTestIdentity(localIdentity());
        vi.clearAllMocks();
        agentAccessMock.useAgentAccess.mockReturnValue({ hasAgentKey: true });
        adminAccessMock.useAdminAccess.mockReturnValue(adminAccess({ hasAdminAccess: false }));
        agentServiceMock.getCapabilities.mockResolvedValue(capabilitiesFixture(['admin']));
        agentServiceMock.getActorRoster.mockResolvedValue([rosterFixture()]);
        agentServiceMock.getModelCatalog.mockResolvedValue([catalogFixture()]);
        agentServiceMock.getModelBindings.mockResolvedValue([bindingFixture()]);
        agentServiceMock.updateModelCatalogEntry.mockResolvedValue({});
        agentServiceMock.updateModelBinding.mockResolvedValue({});
    });

    it('reviews disabled agents and cleans their bindings even when the visible table is empty', async () => {
        agentAccessMock.useAgentAccess.mockReturnValue({ hasAgentKey: false });
        adminAccessMock.useAdminAccess.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getModelBindings.mockResolvedValue([]);
        const plan = { revision: 'b'.repeat(64), agents: [{ id: 8, name: 'retired-agent', bindings: 1 }],
            bindings: 1, hidden_by_catalog: 1, live_work: false };
        cleanupService.previewBindingCleanup.mockResolvedValue(plan);
        cleanupService.cleanBindings.mockResolvedValue(plan);
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await user.click(await screen.findByRole('button', { name: 'Clean up bindings' }));
        const dialog = await screen.findByRole('dialog');
        await user.click(await within(dialog).findByText('Disabled agents (1)'));
        expect(within(dialog).getByText('retired-agent (1)')).toBeVisible();
        await user.click(within(dialog).getByRole('button', { name: 'Remove bindings' }));
        expect(cleanupService.cleanBindings.mock.calls[0][0]).toBe(plan.revision);
        expect(cleanupService.cleanModels).not.toHaveBeenCalled();
    });

    it('reviews the exact duplicate and disabled keys before cleaning the catalog', async () => {
        agentAccessMock.useAgentAccess.mockReturnValue({ hasAgentKey: false });
        adminAccessMock.useAdminAccess.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        const plan = { revision: 'c'.repeat(64), disabled: ['old-key'], duplicates: [{ remove: 'copy', keep: 'kept' }],
            bindings: 2, remaining: 1, blockers: [] };
        cleanupService.previewModelCleanup.mockResolvedValue(plan);
        cleanupService.cleanModels.mockResolvedValue(plan);
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        const open = await screen.findByRole('button', { name: 'Clean up models' });
        await user.click(open);
        const dialog = await screen.findByRole('dialog');
        await user.click(await within(dialog).findByText('Duplicate entries (1)'));
        expect(within(dialog).getByText('Keep kept')).toBeVisible();
        await user.click(within(dialog).getByRole('button', { name: 'Cancel' }));
        expect(cleanupService.cleanModels).not.toHaveBeenCalled();
        await user.click(open);
        await user.click(await screen.findByRole('button', { name: 'Remove models' }));
        expect(cleanupService.cleanModels.mock.calls[0][0]).toBe(plan.revision);
    });

    it('lists catalog and bindings and saves both edits with an admin agent key and audit reason', async () => {
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        expect(await screen.findByRole('heading', { name: 'Model catalog' })).toBeVisible();
        expect(screen.getAllByRole('table')).toHaveLength(2);
        expect(screen.getAllByText('Balanced Code').length).toBeGreaterThan(0);
        expect(screen.getByText('Worker Alpha (worker-alpha) · Worker')).toBeVisible();
        expect(screen.getByText('private-code')).toBeVisible();
        expect(screen.queryByLabelText('Change rationale')).not.toBeInTheDocument();

        await user.click(screen.getByRole('button', { name: /Edit model catalog entry Balanced Code/i }));
        let drawer = screen.getByRole('dialog', { name: /Edit catalog entry/i });
        await user.clear(within(drawer).getByRole('textbox', { name: /provider/i }));
        await user.type(within(drawer).getByRole('textbox', { name: /provider/i }), 'new-provider');
        await user.click(within(drawer).getByRole('button', { name: 'Save' }));
        let dialog = screen.getByRole('dialog', { name: 'Save changes to this model catalog entry?' });
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Update catalog');
        await user.click(within(dialog).getByRole('button', { name: 'Save entry' }));
        await waitFor(() => expect(agentServiceMock.updateModelCatalogEntry).toHaveBeenCalledWith(11, expect.objectContaining({ provider: 'new-provider', expected_revision: 3 }), expect.objectContaining({ rationale: 'Update catalog' })));

        await user.click(screen.getByRole('button', { name: /Edit binding/i }));
        drawer = screen.getByRole('dialog', { name: /Edit model binding/i });
        await user.clear(within(drawer).getByLabelText('Tools'));
        await user.type(within(drawer).getByLabelText('Tools'), 'shell');
        await user.click(within(drawer).getByRole('button', { name: 'Save' }));
        dialog = screen.getByRole('dialog', { name: 'Save changes to this actor model binding?' });
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Update binding');
        await user.click(within(dialog).getByRole('button', { name: 'Save binding' }));
        await waitFor(() => expect(agentServiceMock.updateModelBinding).toHaveBeenCalledWith(21, expect.objectContaining({ tool_tags: ['shell'], expected_revision: 4 }), expect.objectContaining({ rationale: 'Update binding' })));
    });

    describe('narrow screens', () => {
        const mockTwins = () => {
            const first = catalogFixture({ id: 11, key: 'balanced-code', configured_model_alias: 'Balanced Code', effort: 'high' });
            const second = catalogFixture({ id: 12, key: 'balanced-code-2', configured_model_alias: 'Balanced Code', effort: 'high' });
            agentServiceMock.getModelCatalog.mockResolvedValue([first, second]);
            agentServiceMock.getActorRoster.mockResolvedValue([
                rosterFixture(),
                rosterFixture({ id: 3, name: 'worker-beta', display_name: 'Worker Beta' }),
            ]);
            agentServiceMock.getModelBindings.mockResolvedValue([
                bindingFixture({ id: 21, actor_id: 2, model_catalog_id: 11, model_catalog_key: 'balanced-code', model_catalog: first }),
                bindingFixture({ id: 22, actor_id: 3, model_catalog_id: 12, model_catalog_key: 'balanced-code-2', model_catalog: second }),
            ]);
        };

        it('pins the identity cell of every catalog and binding row beside a keyboard-scrollable table', async () => {
            mockTwins();
            renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
            await screen.findByRole('heading', { name: 'Model catalog' });
            const [catalogTable, bindingsTable] = screen.getAllByRole('table');
            for (const table of [catalogTable, bindingsTable]) {
                const scroller = table.parentElement as HTMLElement;
                expect(scroller).toHaveClass('overflow-x-auto');
                expect(scroller).toHaveAttribute('tabindex', '0');
                expect(scroller).toHaveAccessibleName(table === catalogTable ? 'Model catalog table' : 'Actor model bindings table');
                for (const row of within(table).getAllByRole('row')) {
                    const pinned = row.firstElementChild as HTMLElement;
                    // sticky left-0 keeps the first cell at the scroller's left edge; the opaque background hides what scrolls under it.
                    expect(pinned).toHaveClass('sticky', 'left-0', 'bg-surface-card', 'max-w-[9rem]');
                }
            }
            expect(within(catalogTable).getAllByRole('rowheader').map(cell => cell.textContent)).toEqual(['Balanced Codebalanced-code', 'Balanced Codebalanced-code-2']);
            expect(within(bindingsTable).getAllByRole('rowheader').map(cell => cell.textContent)).toEqual([
                'Worker Alpha (worker-alpha) · WorkerBalanced Code (High)',
                'Worker Beta (worker-beta) · WorkerBalanced Code (High)',
            ]);
        });

        it('stacks the actions, and edges the pinned cell, so nothing stays under it', async () => {
            mockTwins();
            renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
            await screen.findByRole('heading', { name: 'Model catalog' });
            for (const table of screen.getAllByRole('table')) {
                const group = within(table).getAllByRole('button', { name: /^Edit/ })[0].parentElement as HTMLElement;
                expect(group).toHaveClass('flex-col', 'sm:flex-row');
                expect(within(table).getAllByRole('rowheader')[0]).toHaveClass('border-r', 'border-border');
            }
        });

        it('shows the key once when a binding\'s catalog entry is missing', async () => {
            mockTwins();
            agentServiceMock.getModelBindings.mockResolvedValue([
                bindingFixture({ id: 23, model_catalog_id: 99, model_catalog_key: 'ghost-key', model_catalog: undefined }),
            ]);
            renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
            expect(await screen.findByRole('button', { name: 'Edit binding for Worker Alpha (worker-alpha) · Worker using ghost-key' })).toBeVisible();
        });

        it('keeps the row actions at least 44px tall on narrow screens and pins an opaque first cell', async () => {
            mockTwins();
            renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
            for (const name of ['Edit model catalog entry Balanced Code (High) · balanced-code', 'Disable model catalog entry Balanced Code (High) · balanced-code-2',
                'Edit binding for Worker Alpha (worker-alpha) · Worker using Balanced Code (High) · balanced-code']) {
                expect(await screen.findByRole('button', { name })).toHaveClass('max-sm:min-h-11', 'max-sm:h-auto');
            }
            const pinned = screen.getAllByRole('rowheader')[0];
            expect(pinned).toHaveClass('sticky', 'left-0', 'bg-surface-card', 'bg-clip-border');
        });

        it('names the exact row in every action and carries it into the confirmation from the keyboard', async () => {
            mockTwins();
            const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
            await screen.findByRole('heading', { name: 'Model catalog' });
            const second = await screen.findByRole('button', { name: 'Disable model catalog entry Balanced Code (High) · balanced-code-2' });
            expect(screen.getByRole('button', { name: 'Edit model catalog entry Balanced Code (High) · balanced-code' })).toBeVisible();
            second.focus();
            await user.keyboard('{Enter}');
            let dialog = await screen.findByRole('dialog', { name: /Disable/ });
            expect(within(dialog).getByText(/balanced-code-2/)).toBeVisible();
            await user.keyboard('{Escape}');

            const binding = await screen.findByRole('button', { name: 'Disable binding for Worker Beta (worker-beta) · Worker using Balanced Code (High) · balanced-code-2' });
            expect(screen.getByRole('button', { name: 'Edit binding for Worker Alpha (worker-alpha) · Worker using Balanced Code (High) · balanced-code' })).toBeVisible();
            binding.focus();
            await user.keyboard(' ');
            dialog = await screen.findByRole('dialog', { name: /Disable/ });
            expect(within(dialog).getByText(/Worker Beta \(worker-beta\)/)).toBeVisible();
            expect(within(dialog).getByText(/balanced-code-2/)).toBeVisible();
        });
    });

    it('lets Escape close only the audited confirmation over a dirty draft, and saves without an unsaved-changes prompt', async () => {
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await screen.findByRole('heading', { name: 'Model catalog' });
        await user.click(screen.getByRole('button', { name: /Edit model catalog entry Balanced Code/i }));
        const drawer = screen.getByRole('dialog', { name: /Edit catalog entry/i });
        await user.clear(within(drawer).getByRole('textbox', { name: /provider/i }));
        await user.type(within(drawer).getByRole('textbox', { name: /provider/i }), 'new-provider');
        await user.click(within(drawer).getByRole('button', { name: 'Save' }));
        expect(screen.getByRole('dialog', { name: 'Save changes to this model catalog entry?' })).toBeVisible();

        // Escape belongs to the confirmation on top: it closes that alone and leaves the draft open, unprompted.
        await user.keyboard('{Escape}');
        await waitFor(() => expect(screen.queryByRole('dialog', { name: 'Save changes to this model catalog entry?' })).not.toBeInTheDocument());
        expect(screen.queryByRole('dialog', { name: 'Unsaved changes' })).not.toBeInTheDocument();
        expect(within(screen.getByRole('dialog', { name: /Edit catalog entry/i })).getByRole('textbox', { name: /provider/i })).toHaveValue('new-provider');

        await user.click(within(screen.getByRole('dialog', { name: /Edit catalog entry/i })).getByRole('button', { name: 'Save' }));
        const dialog = screen.getByRole('dialog', { name: 'Save changes to this model catalog entry?' });
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Update catalog');
        await user.click(within(dialog).getByRole('button', { name: 'Save entry' }));
        await waitFor(() => expect(agentServiceMock.updateModelCatalogEntry).toHaveBeenCalled());
        await waitFor(() => expect(screen.queryByRole('dialog', { name: /Edit catalog entry/i })).not.toBeInTheDocument());
        expect(screen.queryByRole('dialog', { name: 'Unsaved changes' })).not.toBeInTheDocument();
    });

    it('keeps a catalog draft until the operator discards it, and closes a clean drawer at once', async () => {
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await screen.findByRole('heading', { name: 'Model catalog' });
        const header = screen.getByTestId('page-header');
        await user.click(within(header).getByRole('button', { name: 'More actions' }));
        await user.click(screen.getByRole('menuitem', { name: 'New model' }));
        await user.keyboard('{Escape}');
        expect(screen.queryByRole('dialog', { name: 'Create catalog entry' })).not.toBeInTheDocument();

        await user.click(within(header).getByRole('button', { name: 'More actions' }));
        await user.click(screen.getByRole('menuitem', { name: 'New model' }));
        await user.type(within(screen.getByRole('dialog', { name: 'Create catalog entry' })).getByRole('textbox', { name: /Stable catalog key/ }), 'draft-key');
        await user.keyboard('{Escape}');
        expect(await screen.findByRole('dialog', { name: 'Unsaved changes' })).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Keep editing' }));
        expect(within(screen.getByRole('dialog', { name: 'Create catalog entry' })).getByRole('textbox', { name: /Stable catalog key/ })).toHaveValue('draft-key');

        await user.click(within(screen.getByRole('dialog', { name: 'Create catalog entry' })).getByRole('button', { name: 'Cancel' }));
        await user.click(await screen.findByRole('button', { name: 'Discard changes' }));
        expect(screen.queryByRole('dialog', { name: 'Create catalog entry' })).not.toBeInTheDocument();
    });

    it('keeps an edited binding draft on Close until discarded, and ignores an unchanged edit', async () => {
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await screen.findByRole('heading', { name: 'Model catalog' });

        await user.click(screen.getByRole('button', { name: /Edit binding/i }));
        await user.keyboard('{Escape}');
        expect(screen.queryByRole('dialog', { name: /Edit model binding/i })).not.toBeInTheDocument();

        await user.click(screen.getByRole('button', { name: /Edit binding/i }));
        const tools = within(screen.getByRole('dialog', { name: /Edit model binding/i })).getByLabelText('Tools');
        await user.type(tools, ', shell');
        await user.click(within(screen.getByRole('dialog', { name: /Edit model binding/i })).getByRole('button', { name: 'Close' }));
        expect(await screen.findByRole('dialog', { name: 'Unsaved changes' })).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Keep editing' }));
        expect(within(screen.getByRole('dialog', { name: /Edit model binding/i })).getByLabelText('Tools')).toHaveValue('code-edit, shell');
        await user.keyboard('{Escape}');
        await user.click(await screen.findByRole('button', { name: 'Discard changes' }));
        expect(screen.queryByRole('dialog', { name: /Edit model binding/i })).not.toBeInTheDocument();
    });

    it.each([
        ['catalog', /Edit model catalog entry Balanced Code/i, /Edit catalog entry/i, /provider/i],
        ['binding', /Edit binding/i, /Edit model binding/i, /^Tools/],
    ])('asks before in-app navigation leaves a %s draft, in a data router', async (_kind, openName, dialogName, fieldName) => {
        const router = createMemoryRouter([
            { path: '/team', element: <TeamPage /> },
            { path: '*', element: <p>Elsewhere</p> },
        ], { initialEntries: ['/team?tab=models'] });
        const user = userEvent.setup();
        render(<QueryClientProvider client={createTestQueryClient()}><ToastProvider><RouterProvider router={router} /></ToastProvider></QueryClientProvider>);
        await screen.findByRole('heading', { name: 'Model catalog' });
        await user.click(screen.getByRole('button', { name: openName }));
        const field = within(screen.getByRole('dialog', { name: dialogName })).getByLabelText(fieldName);
        await user.type(field, 'zz');

        await act(async () => { void router.navigate('/elsewhere'); });
        expect(await screen.findByRole('dialog', { name: 'Unsaved changes' })).toBeVisible();
        expect(router.state.location.pathname).toBe('/team');
        await user.click(screen.getByRole('button', { name: 'Keep editing' }));
        expect((within(screen.getByRole('dialog', { name: dialogName })).getByLabelText(fieldName) as HTMLInputElement).value).toContain('zz');

        await act(async () => { void router.navigate('/elsewhere'); });
        await user.click(await screen.findByRole('button', { name: 'Discard changes' }));
        await waitFor(() => expect(router.state.location.pathname).toBe('/elsewhere'));
    });

    it('marks a catalog entry as a local or free model and saves the preference', async () => {
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await screen.findByRole('heading', { name: 'Model catalog' });

        await user.click(screen.getByRole('button', { name: /Edit model catalog entry Balanced Code/i }));
        const drawer = screen.getByRole('dialog', { name: /Edit catalog entry/i });
        const checkbox = within(drawer).getByRole('checkbox', { name: 'Local or free model' });
        expect(checkbox).not.toBeChecked();
        expect(within(drawer).getByText(/never overrides a capability, schedule or adequacy check/i)).toBeVisible();
        await user.click(checkbox);
        await user.click(within(drawer).getByRole('button', { name: 'Save' }));
        const dialog = screen.getByRole('dialog', { name: 'Save changes to this model catalog entry?' });
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Prefer the local model');
        await user.click(within(dialog).getByRole('button', { name: 'Save entry' }));
        await waitFor(() => expect(agentServiceMock.updateModelCatalogEntry).toHaveBeenCalledWith(11, expect.objectContaining({ local_first: true, expected_revision: 3 }), expect.objectContaining({ rationale: 'Prefer the local model' })));
    });

    it('records a catalog entry effort, shows it in the catalog and where a binding names the model', async () => {
        const high = catalogFixture({ effort: 'high' });
        agentServiceMock.getModelCatalog.mockResolvedValue([high]);
        agentServiceMock.getModelBindings.mockResolvedValue([bindingFixture({ model_catalog: high })]);
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await screen.findByRole('heading', { name: 'Model catalog' });

        const [catalogTable, bindingTable] = screen.getAllByRole('table');
        expect(within(catalogTable).getByRole('columnheader', { name: 'Effort' })).toBeVisible();
        expect(within(catalogTable).getByRole('cell', { name: 'High' })).toBeVisible();
        expect(within(bindingTable).getByText('Effort: High')).toBeVisible();

        await user.click(screen.getByRole('button', { name: /Edit model catalog entry Balanced Code/i }));
        const drawer = screen.getByRole('dialog', { name: /Edit catalog entry/i });
        const effort = within(drawer).getByRole('combobox', { name: /Effort/ });
        expect(effort).toHaveValue('high');
        expect(within(effort).getAllByRole('option').map(option => option.getAttribute('value'))).toEqual(
            ['unknown', 'low', 'medium', 'high', 'xhigh', 'max'],
        );
        await user.selectOptions(effort, 'xhigh');
        await user.click(within(drawer).getByRole('button', { name: 'Save' }));
        const dialog = screen.getByRole('dialog', { name: 'Save changes to this model catalog entry?' });
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Record the effort');
        await user.click(within(dialog).getByRole('button', { name: 'Save entry' }));
        await waitFor(() => expect(agentServiceMock.updateModelCatalogEntry).toHaveBeenCalledWith(11, expect.objectContaining({ effort: 'xhigh', expected_revision: 3 }), expect.objectContaining({ rationale: 'Record the effort' })));
    });

    it('names the reasoning tiers in the catalog and the entry drawer, keeping the stored number on save', async () => {
        const high = catalogFixture({ effort: 'high' });
        agentServiceMock.getModelCatalog.mockResolvedValue([high]);
        agentServiceMock.getModelBindings.mockResolvedValue([]);
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await screen.findByRole('heading', { name: 'Model catalog' });

        const [catalogTable] = screen.getAllByRole('table');
        expect(within(catalogTable).getByRole('cell', { name: 'Standard (2)' })).toBeVisible();

        await user.click(screen.getByRole('button', { name: /Edit model catalog entry Balanced Code/i }));
        const drawer = screen.getByRole('dialog', { name: /Edit catalog entry/i });
        const tier = within(drawer).getByRole('combobox', { name: /Reasoning tier/ });
        expect(tier).toHaveValue('2');
        expect(within(tier).getAllByRole('option').map(option => option.textContent)).toEqual(['Routine (1)', 'Standard (2)', 'Advanced (3)']);
        await user.selectOptions(tier, '3');
        await user.click(within(drawer).getByRole('button', { name: 'Save' }));
        const dialog = screen.getByRole('dialog', { name: 'Save changes to this model catalog entry?' });
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Raise the tier');
        await user.click(within(dialog).getByRole('button', { name: 'Save entry' }));
        await waitFor(() => expect(agentServiceMock.updateModelCatalogEntry).toHaveBeenCalledWith(11, expect.objectContaining({ reasoning_tier: 3, expected_revision: 3 }), expect.objectContaining({ rationale: 'Raise the tier' })));
    });

    it('shows held qualification keys and leaves unedited keys out of an effort change', async () => {
        const qualified = catalogFixture({ effort: 'high', qualification_keys: ['backend-python', 'qualified.schema-review'] });
        agentServiceMock.getModelCatalog.mockResolvedValue([qualified]);
        agentServiceMock.getModelBindings.mockResolvedValue([bindingFixture({ model_catalog: qualified })]);
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await screen.findByRole('heading', { name: 'Model catalog' });
        const [catalogTable] = screen.getAllByRole('table');
        expect(within(catalogTable).getByText('backend-python, qualified.schema-review')).toBeVisible();

        const save = async (rationale: string) => {
            await user.click(within(screen.getByRole('dialog', { name: /Edit catalog entry/i })).getByRole('button', { name: 'Save' }));
            const dialog = screen.getByRole('dialog', { name: 'Save changes to this model catalog entry?' });
            await user.type(within(dialog).getByLabelText('Change rationale'), rationale);
            await user.click(within(dialog).getByRole('button', { name: 'Save entry' }));
        };
        await user.click(screen.getByRole('button', { name: /Edit model catalog entry Balanced Code/i }));
        let drawer = screen.getByRole('dialog', { name: /Edit catalog entry/i });
        expect(within(drawer).getByLabelText('Qualification keys')).toHaveValue('backend-python, qualified.schema-review');
        await user.selectOptions(within(drawer).getByRole('combobox', { name: /Effort/ }), 'medium');
        await save('Run at medium effort');
        await waitFor(() => expect(agentServiceMock.updateModelCatalogEntry).toHaveBeenCalledTimes(1));
        expect(agentServiceMock.updateModelCatalogEntry.mock.calls[0][1]).not.toHaveProperty('qualification_keys');

        await user.click(screen.getByRole('button', { name: /Edit model catalog entry Balanced Code/i }));
        drawer = screen.getByRole('dialog', { name: /Edit catalog entry/i });
        const keys = within(drawer).getByLabelText('Qualification keys');
        await user.clear(keys);
        await user.type(keys, 'qualified.schema-review');
        await save('Keep the schema review qualification');
        await waitFor(() => expect(agentServiceMock.updateModelCatalogEntry).toHaveBeenCalledTimes(2));
        expect(agentServiceMock.updateModelCatalogEntry.mock.calls[1][1]).toEqual(expect.objectContaining({ qualification_keys: ['qualified.schema-review'] }));
    });

    it('warns before a change of model run clears the keys and restates them when kept', async () => {
        const qualified = catalogFixture({ effort: 'high', qualification_keys: ['qualified.schema-review'] });
        agentServiceMock.getModelCatalog.mockResolvedValue([qualified]);
        agentServiceMock.getModelBindings.mockResolvedValue([bindingFixture({ model_catalog: qualified })]);
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await screen.findByRole('heading', { name: 'Model catalog' });
        await user.click(screen.getByRole('button', { name: /Edit model catalog entry Balanced Code/i }));
        const drawer = screen.getByRole('dialog', { name: /Edit catalog entry/i });
        expect(within(drawer).queryByText(/will be cleared/)).not.toBeInTheDocument();

        const alias = within(drawer).getByRole('textbox', { name: /Configured model alias/ });
        await user.type(alias, '-v2');
        expect(within(drawer).getByText('This change makes the entry a different model run, so its qualification keys (qualified.schema-review) will be cleared.')).toBeVisible();
        await user.click(within(drawer).getByRole('checkbox', { name: 'Keep these keys' }));
        expect(within(drawer).getByText('The qualification keys (qualified.schema-review) will be restated with this change.')).toBeVisible();
        await user.click(within(drawer).getByRole('button', { name: 'Save' }));
        const dialog = screen.getByRole('dialog', { name: 'Save changes to this model catalog entry?' });
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Same model under a new alias');
        await user.click(within(dialog).getByRole('button', { name: 'Save entry' }));
        await waitFor(() => expect(agentServiceMock.updateModelCatalogEntry).toHaveBeenCalledTimes(1));
        expect(agentServiceMock.updateModelCatalogEntry.mock.calls[0][1]).toEqual(expect.objectContaining({
            configured_model_alias: expect.stringMatching(/-v2$/),
            qualification_keys: ['qualified.schema-review'],
        }));
    });

    it('loads catalog and bindings and creates a binding with only the saved admin key', async () => {
        agentAccessMock.useAgentAccess.mockReturnValue({ hasAgentKey: false });
        adminAccessMock.useAdminAccess.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.createModelBinding.mockResolvedValue({});
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        expect(await screen.findByRole('heading', { name: 'Model catalog' })).toBeVisible();
        expect(screen.getByText('Worker Alpha (worker-alpha) · Worker')).toBeVisible();
        expect(agentServiceMock.getCapabilities).not.toHaveBeenCalled();
        expect(agentServiceMock.getModelCatalog).toHaveBeenCalledWith(true);
        expect(agentServiceMock.getModelBindings).toHaveBeenCalledWith({ includeDisabled: true });
        await user.click(within(screen.getByTestId('page-header')).getByRole('button', { name: 'Add a binding' }));
        const drawer = screen.getByRole('dialog', { name: 'Create model binding' });
        await user.selectOptions(within(drawer).getByRole('combobox', { name: 'Actor' }), '2');
        await user.selectOptions(within(drawer).getByRole('combobox', { name: 'Catalog entry' }), '11');
        await user.click(within(drawer).getByRole('button', { name: 'Create' }));
        const dialog = screen.getByRole('dialog', { name: 'Bind this model to this actor?' });
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Connect the worker model');
        await user.click(within(dialog).getByRole('button', { name: 'Create binding' }));
        await waitFor(() => expect(agentServiceMock.createModelBinding).toHaveBeenCalledWith(
            expect.objectContaining({ actor_id: 2, model_catalog_id: 11 }),
            expect.objectContaining({ rationale: 'Connect the worker model' }),
        ));
    });

    it('excludes archived actors from new bindings and clears a choice archived while the form is open', async () => {
        agentAccessMock.useAgentAccess.mockReturnValue({ hasAgentKey: false });
        adminAccessMock.useAdminAccess.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        const archived = rosterFixture({ id: 2, name: 'retired-actor', display_name: 'Retired agent', directory_archived: true, enabled: false });
        const visible = rosterFixture({ id: 3, name: 'new-actor', display_name: 'New agent', enabled: false });
        agentServiceMock.getActorRoster.mockResolvedValue([archived, visible]);
        const { user, queryClient } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        expect(await screen.findByText(/Retired agent \(retired-actor\)/)).toBeVisible();
        expect(screen.queryByRole('link', { name: /Retired agent \(retired-actor\)/ })).not.toBeInTheDocument();
        await user.click(within(screen.getByTestId('page-header')).getByRole('button', { name: 'Add a binding' }));
        const drawer = within(screen.getByRole('dialog', { name: 'Create model binding' }));
        const picker = drawer.getByRole('combobox', { name: 'Actor' });
        expect(drawer.queryByRole('option', { name: /Retired agent/ })).not.toBeInTheDocument();
        await user.selectOptions(picker, '3');
        expect(picker).toHaveValue('3');

        act(() => queryClient.setQueryData(['agent-actor-roster', true], [archived, { ...visible, directory_archived: true }]));
        await waitFor(() => expect(picker).toHaveValue(''));
        expect(drawer.getByRole('option', { name: 'No agents available' })).toBeVisible();
        expect(drawer.getByRole('button', { name: 'Create' })).toBeDisabled();
    });

    it('tells actors with the same display name and role apart in the picker and the bindings table', async () => {
        agentAccessMock.useAgentAccess.mockReturnValue({ hasAgentKey: false });
        adminAccessMock.useAdminAccess.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        const twin = (id: number, name: string) => rosterFixture({ id, name, display_name: 'Project Manager', role: 'pm' });
        agentServiceMock.getActorRoster.mockResolvedValue([twin(31, 'pm-one'), twin(32, 'pm-two'), rosterFixture({ id: 33, name: 'solo', display_name: 'Solo', role: 'worker' })]);
        agentServiceMock.getModelBindings.mockResolvedValue([bindingFixture({ id: 91, actor_id: 32 })]);
        agentServiceMock.createModelBinding.mockResolvedValue({});
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        expect(await screen.findByText('Project Manager (pm-two) · PM')).toBeVisible();
        expect(screen.getByRole('button', { name: /^Edit binding for Project Manager \(pm-two\) · PM/ })).toBeVisible();

        await user.click(within(screen.getByTestId('page-header')).getByRole('button', { name: 'Add a binding' }));
        const drawer = screen.getByRole('dialog', { name: 'Create model binding' });
        const picker = within(drawer).getByRole('combobox', { name: 'Actor' });
        expect(within(picker).getAllByRole('option').map(option => option.textContent)).toEqual([
            'Select an actor…', 'Project Manager (pm-one) · PM', 'Project Manager (pm-two) · PM', 'Solo (solo) · Worker',
        ]);
        // Keyboard selection by the accessible option name picks the stable actor behind the label.
        await user.selectOptions(picker, within(picker).getByRole('option', { name: 'Project Manager (pm-two) · PM' }));
        expect(picker).toHaveValue('32');
        expect(within(picker).getByRole('option', { name: 'Solo (solo) · Worker' })).toBeInTheDocument();
        await user.selectOptions(within(drawer).getByRole('combobox', { name: 'Catalog entry' }), '11');
        await user.click(within(drawer).getByRole('button', { name: 'Create' }));
        const dialog = screen.getByRole('dialog', { name: 'Bind this model to this actor?' });
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Bind the second manager');
        await user.click(within(dialog).getByRole('button', { name: 'Create binding' }));
        await waitFor(() => expect(agentServiceMock.createModelBinding).toHaveBeenCalledWith(
            expect.objectContaining({ actor_id: 32, model_catalog_id: 11 }),
            expect.objectContaining({ rationale: 'Bind the second manager' }),
        ));
    });

    it('names the catalog entry and its live assignments before disabling it, and sends the reconcile choice', async () => {
        const high = catalogFixture({ effort: 'high' });
        agentServiceMock.getModelCatalog.mockResolvedValue([high, catalogFixture({ id: 12, key: 'balanced-code-low', effort: 'low' })]);
        agentServiceMock.getModelBindings.mockResolvedValue([
            bindingFixture({ model_catalog: high, live_assignment_count: 1 }),
            bindingFixture({ id: 22, actor_id: 3, model_catalog: high, live_assignment_count: 2 }),
        ]);
        agentServiceMock.disableModelCatalogEntry.mockResolvedValue({});
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await screen.findByRole('heading', { name: 'Model catalog' });

        const first = screen.getByRole('button', { name: 'Disable model catalog entry Balanced Code (High) · balanced-code' });
        await user.click(first);
        const dialog = screen.getByRole('dialog', { name: 'Disable this model catalog entry?' });
        // The target is named before any rationale is typed: the name with its effort, and the stable key.
        const target = within(dialog).getByLabelText('Change target');
        expect(target).toHaveTextContent('Balanced Code (High)');
        expect(target).toHaveTextContent('Catalog key: balanced-code');
        expect(within(dialog).getByText(/^3 queued or accepted assignments run on this entry\./)).toBeVisible();
        const commit = within(dialog).getByRole('button', { name: 'Disable entry' });
        expect(commit).toBeDisabled();
        expect(within(dialog).queryByRole('button', { name: 'Save' })).not.toBeInTheDocument();

        await user.click(within(dialog).getByRole('checkbox', { name: 'Reconcile the affected assignments' }));
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Retire the high effort run');
        await user.click(commit);
        await waitFor(() => expect(agentServiceMock.disableModelCatalogEntry).toHaveBeenCalledWith(
            11,
            { expected_revision: 3, reconcile_live_assignments: true },
            expect.objectContaining({ rationale: 'Retire the high effort run' }),
        ));
    });

    it('offers no reconciliation when creating a catalog entry, and names the draft', async () => {
        agentServiceMock.createModelCatalogEntry.mockResolvedValue({});
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        const header = within(await screen.findByTestId('page-header'));
        await user.click(await header.findByRole('button', { name: 'More actions' }));
        await user.click(screen.getByRole('menuitem', { name: 'New model' }));
        const drawer = screen.getByRole('dialog', { name: 'Create catalog entry' });
        await user.type(within(drawer).getByRole('textbox', { name: /Stable catalog key/ }), 'Fast-Draft');
        await user.type(within(drawer).getByRole('textbox', { name: /Configured provider/ }), 'local');
        await user.type(within(drawer).getByRole('textbox', { name: /Configured model alias/ }), 'Fast Draft');
        await user.selectOptions(within(drawer).getByRole('combobox', { name: /Effort/ }), 'low');
        await user.click(within(drawer).getByRole('button', { name: 'Create' }));

        const dialog = screen.getByRole('dialog', { name: 'Create this model catalog entry?' });
        expect(dialog).toHaveTextContent('Fast Draft (Low)');
        expect(dialog).toHaveTextContent('Catalog key: fast-draft');
        expect(within(dialog).queryByRole('checkbox')).not.toBeInTheDocument();
        expect(within(dialog).queryByText(/queued or accepted/)).not.toBeInTheDocument();
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Add a local draft model');
        await user.click(within(dialog).getByRole('button', { name: 'Create entry' }));
        await waitFor(() => expect(agentServiceMock.createModelCatalogEntry).toHaveBeenCalledTimes(1));
        expect(agentServiceMock.createModelCatalogEntry.mock.calls[0][0]).toEqual(expect.objectContaining({ key: 'fast-draft', configured_model_alias: 'Fast Draft' }));
        expect(agentServiceMock.createModelCatalogEntry.mock.calls[0][0]).not.toHaveProperty('reconcile_live_assignments');
    });

    it('names the exact actor and model of a binding and hides reconciliation when no live work uses it', async () => {
        const twin = (id: number, name: string) => rosterFixture({ id, name, display_name: 'Project Manager', role: 'pm' });
        agentServiceMock.getActorRoster.mockResolvedValue([twin(31, 'pm-one'), twin(32, 'pm-two')]);
        agentServiceMock.getModelBindings.mockResolvedValue([
            bindingFixture({ id: 91, actor_id: 31, live_assignment_count: 2 }),
            bindingFixture({ id: 92, actor_id: 32, live_assignment_count: 0 }),
        ]);
        agentServiceMock.disableModelBinding.mockResolvedValue({});
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await user.click(await screen.findByRole('button', { name: /^Disable binding for Project Manager \(pm-two\) · PM/ }));

        const dialog = screen.getByRole('dialog', { name: 'Disable this actor model binding?' });
        expect(dialog).toHaveTextContent('Project Manager (pm-two) · PM');
        expect(dialog).not.toHaveTextContent('pm-one');
        expect(dialog).toHaveTextContent('Balanced Code');
        expect(dialog).toHaveTextContent('Catalog key: balanced-code');
        expect(within(dialog).getByText('No queued or accepted work uses this binding, so no assignment is affected.')).toBeVisible();
        expect(within(dialog).queryByRole('checkbox')).not.toBeInTheDocument();
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Pause the second manager');
        await user.click(within(dialog).getByRole('button', { name: 'Disable binding' }));
        await waitFor(() => expect(agentServiceMock.disableModelBinding).toHaveBeenCalledWith(
            92,
            { expected_revision: 4, reconcile_live_assignments: false },
            expect.objectContaining({ rationale: 'Pause the second manager' }),
        ));
    });

    it('labels enabling a binding as enabling and leaves nothing sent when the confirmation is canceled', async () => {
        agentServiceMock.getModelBindings.mockResolvedValue([bindingFixture({ enabled: false, live_assignment_count: 1 })]);
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await user.click(await screen.findByRole('button', { name: /^Enable binding for Worker Alpha/ }));
        const dialog = screen.getByRole('dialog', { name: 'Enable this actor model binding?' });
        expect(dialog).toHaveTextContent('Worker Alpha (worker-alpha) · Worker');
        expect(within(dialog).getByText(/^1 queued or accepted assignment uses this binding\./)).toBeVisible();
        expect(within(dialog).getByRole('button', { name: 'Enable binding' })).toBeDisabled();
        await user.click(within(dialog).getByRole('button', { name: 'Cancel' }));
        expect(screen.queryByRole('dialog', { name: 'Enable this actor model binding?' })).not.toBeInTheDocument();
        expect(agentServiceMock.updateModelBinding).not.toHaveBeenCalled();
    });

    it('shows reconciliation after a refusal reveals live work the loaded evidence did not', async () => {
        agentServiceMock.getModelBindings
            .mockResolvedValueOnce([bindingFixture({ live_assignment_count: 0 })])
            .mockResolvedValue([bindingFixture({ live_assignment_count: 1 })]);
        agentServiceMock.disableModelBinding.mockRejectedValueOnce({
            response: { status: 409, data: { detail: { code: 'agent_model_live_assignments', message: 'Model mutation would invalidate live assignments' } } },
        });
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await user.click(await screen.findByRole('button', { name: /^Disable binding for Worker Alpha/ }));
        let dialog = screen.getByRole('dialog', { name: 'Disable this actor model binding?' });
        expect(within(dialog).queryByRole('checkbox')).not.toBeInTheDocument();
        await user.type(within(dialog).getByLabelText('Change rationale'), 'Retire the binding');
        await user.click(within(dialog).getByRole('button', { name: 'Disable binding' }));
        expect(await screen.findByText('Authoritative state changed')).toBeVisible();
        await waitFor(() => expect(agentServiceMock.getModelBindings).toHaveBeenCalledTimes(2));

        await user.click(screen.getByRole('button', { name: /^Disable binding for Worker Alpha/ }));
        dialog = screen.getByRole('dialog', { name: 'Disable this actor model binding?' });
        expect(await within(dialog).findByRole('checkbox', { name: 'Reconcile the affected assignments' })).not.toBeChecked();
        expect(within(dialog).getByText(/^1 queued or accepted assignment uses this binding\./)).toBeVisible();
    });

    it('names the operation, target and commit in Russian', async () => {
        await changeAppLanguage('ru');
        agentServiceMock.disableModelCatalogEntry.mockResolvedValue({});
        agentServiceMock.getModelBindings.mockResolvedValue([bindingFixture({ live_assignment_count: 2 })]);
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await user.click(await screen.findByRole('button', { name: 'Отключить запись каталога модели Balanced Code · balanced-code' }));
        const dialog = screen.getByRole('dialog', { name: 'Отключить эту запись каталога моделей?' });
        expect(dialog).toHaveTextContent('Ключ каталога: balanced-code');
        expect(within(dialog).getByText(/^На этой записи выполняются 2 назначения/)).toBeVisible();
        expect(within(dialog).getByRole('checkbox', { name: 'Согласовать затронутые назначения' })).not.toBeChecked();
        expect(within(dialog).getByRole('button', { name: 'Отключить запись' })).toBeDisabled();
    });

    it.each([
        [false, false, 'Add a model'],
        [false, true, 'Add a model'],
        [true, false, 'Add a binding'],
        [true, true, 'Add a binding'],
    ])('shows one primary action for catalog %s and bindings %s', async (hasCatalog, hasBindings, action) => {
        agentServiceMock.getModelCatalog.mockResolvedValue(hasCatalog ? [catalogFixture()] : []);
        agentServiceMock.getModelBindings.mockResolvedValue(hasBindings ? [bindingFixture()] : []);
        const { container } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await waitFor(() => expect(within(screen.getByTestId('page-header')).getByRole('button', { name: action })).toBeEnabled());
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
        expect(within(screen.getByTestId('page-header')).getByRole('button', { name: action })).toHaveClass('btn-primary');
    });

    describe.each([
        ['en', 'Add a model', 'Unlock admin view', 'Retry', 'Open Settings → Access'],
        ['ru', 'Добавить модель', 'Включить режим администратора', 'Повторить', 'Открыть Настройки → Доступ'],
    ])('unavailable next steps in %s', (language, addLabel, unlockLabel, retryLabel, removeKeyLabel) => {
        it.each([
            ['checking access', 'loading'],
            ['access error', 'retry'],
            ['access denied', 'unlock'],
            ['no key', 'unlock'],
            ['loading roster', 'loading'],
            ['loading catalog', 'loading'],
            ['loading bindings', 'loading'],
            ['roster error', 'retry'],
            ['catalog error', 'retry'],
            ['bindings error', 'retry'],
        ])('shows exactly one header primary while %s', async (state, action) => {
            await changeAppLanguage(language);
            const pending = () => new Promise<never>(() => {});
            const error = { response: { status: 503 } };
            if (state === 'checking access') agentServiceMock.getCapabilities.mockImplementation(pending);
            if (state === 'access error') agentServiceMock.getCapabilities.mockRejectedValue(error);
            if (state === 'access denied') agentServiceMock.getCapabilities.mockResolvedValue(capabilitiesFixture([]));
            if (state === 'no key') agentAccessMock.useAgentAccess.mockReturnValue({ hasAgentKey: false });
            if (state === 'loading roster') agentServiceMock.getActorRoster.mockImplementation(pending);
            if (state === 'loading catalog') agentServiceMock.getModelCatalog.mockImplementation(pending);
            if (state === 'loading bindings') agentServiceMock.getModelBindings.mockImplementation(pending);
            if (state === 'roster error') agentServiceMock.getActorRoster.mockRejectedValue(error);
            if (state === 'catalog error') agentServiceMock.getModelCatalog.mockRejectedValue(error);
            if (state === 'bindings error') agentServiceMock.getModelBindings.mockRejectedValue(error);

            const { container } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
            const header = within(screen.getByTestId('page-header'));
            // An agent key that cannot read the catalog outranks the admin key, so it is sent to Settings to be removed.
            const agentKeyBlocked = state === 'access denied';
            // Without any key the locked card carries the one unlock action instead of the header.
            const lockedCard = state === 'no key';
            const scope = lockedCard ? within(await waitFor(() => container.querySelector('[data-testid="admin-locked-surface"]') as HTMLElement)) : header;
            const primary = await scope.findByRole(agentKeyBlocked ? 'link' : 'button', {
                name: agentKeyBlocked ? removeKeyLabel : action === 'unlock' ? unlockLabel : action === 'retry' ? retryLabel : addLabel,
            });
            expect(primary).toHaveClass('btn-primary');
            if (lockedCard) expect(header.queryByRole('button', { name: unlockLabel })).not.toBeInTheDocument();
            else expect(primary.parentElement).toHaveClass('wc-page-primary');
            expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
            expect(screen.queryByRole('menu')).not.toBeInTheDocument();
            expect(screen.getByTestId('page-header').querySelector('.wc-page-overflow')).toBeNull();
            if (action === 'loading') expect(primary).toBeDisabled();
            if (action === 'retry') {
                expect(primary).toBeEnabled();
                expect(screen.getAllByRole('button', { name: retryLabel })).toHaveLength(1);
                expect(screen.getByRole('alert')).toBeVisible();
            }
            if (agentKeyBlocked) expect(primary).toHaveAttribute('href', '/settings?tab=access');
            else if (action === 'unlock') {
                expect(primary).toHaveAttribute('aria-expanded', 'false');
                expect(primary).not.toHaveAttribute('href');
            }
        });
    });

    it.each(['getCapabilities', 'getActorRoster', 'getModelCatalog', 'getModelBindings'] as const)(
        'retries the failed %s read from the sole header primary', async failedRead => {
            agentServiceMock[failedRead].mockRejectedValueOnce({ response: { status: 403 } });
            const { user, container } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
            const header = within(screen.getByTestId('page-header'));
            await user.click(await header.findByRole('button', { name: 'Retry' }));
            expect(await header.findByRole('button', { name: 'Add a binding' })).toBeVisible();
            expect(agentServiceMock[failedRead]).toHaveBeenCalledTimes(2);
            for (const read of ['getCapabilities', 'getActorRoster', 'getModelCatalog', 'getModelBindings'] as const) {
                if (read !== failedRead) expect(agentServiceMock[read]).toHaveBeenCalledTimes(1);
            }
            expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
        },
    );

    it('shows one disabled loading primary during a failed-read retry', async () => {
        agentServiceMock.getModelCatalog.mockRejectedValueOnce({ response: { status: 403 } });
        const { user, container } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        const header = within(screen.getByTestId('page-header'));
        const retry = await header.findByRole('button', { name: 'Retry' });
        agentServiceMock.getModelCatalog.mockImplementation(() => new Promise<never>(() => {}));
        await user.click(retry);
        expect(header.getByRole('button', { name: 'Add a model' })).toBeDisabled();
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
    });

    it('retries a failed read while another evidence read is still loading', async () => {
        agentServiceMock.getActorRoster.mockImplementation(() => new Promise<never>(() => {}));
        agentServiceMock.getModelCatalog.mockRejectedValueOnce({ response: { status: 403 } });
        const { user, container } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        const header = within(screen.getByTestId('page-header'));
        const retry = await header.findByRole('button', { name: 'Retry' });
        expect(retry).toBeEnabled();
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
        await user.click(retry);
        await waitFor(() => expect(header.getByRole('button', { name: 'Add a model' })).toBeDisabled());
        expect(agentServiceMock.getModelCatalog).toHaveBeenCalledTimes(2);
        expect(agentServiceMock.getActorRoster).toHaveBeenCalledTimes(1);
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
    });

    it('replaces known creation actions with one Retry primary when a catalog refresh fails', async () => {
        const { container, queryClient } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        const header = within(screen.getByTestId('page-header'));
        await header.findByRole('button', { name: 'Add a binding' });
        agentServiceMock.getModelCatalog.mockRejectedValue({ response: { status: 503 } });
        await act(async () => {
            await queryClient.refetchQueries({ queryKey: ['agent-model-catalog'] });
        });
        expect(await screen.findByText('Model and actor evidence could not be loaded.')).toBeVisible();
        expect(await header.findByRole('button', { name: 'Retry' })).toHaveClass('btn-primary');
        expect(header.queryByRole('button', { name: 'Add a binding' })).not.toBeInTheDocument();
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
        expect(header.queryByRole('button', { name: 'More actions' })).not.toBeInTheDocument();
    });

    it('shows one unlock action, and unlocks in place, when no agent key is saved', async () => {
        agentAccessMock.useAgentAccess.mockReturnValue({ hasAgentKey: false });
        const { container, user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
        // The locked card carries the one unlock action; the header does not repeat it.
        const emptyCard = container.querySelector('[data-testid="admin-locked-surface"]') as HTMLElement;
        const unlock = within(emptyCard).getByRole('button', { name: 'Unlock admin view' });
        expect(unlock).toHaveClass('btn-primary');
        expect(screen.getAllByRole('button', { name: 'Unlock admin view' })).toHaveLength(1);
        expect(within(screen.getByTestId('page-header')).queryByRole('button', { name: 'Unlock admin view' })).not.toBeInTheDocument();
        expect(screen.queryByRole('link', { name: 'Unlock admin view' })).not.toBeInTheDocument();
        expect(emptyCard).toHaveTextContent('planning:read');
        expect(emptyCard).toHaveTextContent('one-time code');
        await user.click(unlock);
        expect(unlock).toHaveAttribute('aria-expanded', 'true');
        expect(screen.getByLabelText('Admin code')).toBeVisible();
        expect(screen.queryByLabelText(/Admin key/i)).not.toBeInTheDocument();
        expect(screen.getByRole('tab', { name: 'Models' })).toHaveAttribute('aria-selected', 'true');
    });

    it('closes the unlock panel, announces the result and returns focus to the tab after unlocking', async () => {
        agentAccessMock.useAgentAccess.mockReturnValue({ hasAgentKey: false });
        vi.spyOn(identityService, 'confirmLocalAdmin').mockResolvedValue({ local_admin_confirmed: true, elevated_until: null, csrf_token: 'fresh' });
        // The hook follows the identity the server describes, as it does outside a test.
        adminAccessMock.useAdminAccess.mockImplementation(() => adminAccess({ hasAdminAccess: isAdminIdentity(useIdentity()?.identity) }));
        const view = renderWithProviders(<TeamPage />, {
            initialEntries: ['/team?tab=models'], identity: () => localSession(),
            refreshIdentity: () => { setTestIdentity(confirmedLocalIdentity()); view.rerender(<TeamPage />); },
        });
        const { container, user } = view;
        const unlock = within(container.querySelector('[data-testid="admin-locked-surface"]') as HTMLElement).getByRole('button', { name: 'Unlock admin view' });
        await user.click(unlock);
        expect(screen.getByLabelText('Admin code')).toBeVisible();

        await user.type(screen.getByLabelText('Admin code'), 'GOODCODE1');
        await user.click(screen.getByRole('button', { name: 'Confirm' }));
        await waitFor(() => expect(screen.queryByLabelText('Admin code')).not.toBeInTheDocument());
        expect(await screen.findByText('Admin view is on.')).toBeVisible();
        expect(screen.getByRole('tab', { name: 'Models' })).toHaveFocus();
        expect(await within(screen.getByTestId('page-header')).findByRole('button', { name: 'Add a binding' })).toBeVisible();
        expect(screen.getByRole('tab', { name: 'Models' })).toHaveAttribute('aria-selected', 'true');
    });

    it.each([
        ['en', 'Add a model', 'More actions', 'New model', 'New binding', 'Create catalog entry', 'Create model binding'],
        ['ru', 'Добавить модель', 'Другие действия', 'Новая модель', 'Новая привязка', 'Создать запись каталога', 'Создать привязку модели'],
    ])('opens both creation drawers from the header overflow in %s', async (language, primaryLabel, overflowLabel, modelLabel, bindingLabel, catalogTitle, bindingTitle) => {
        await changeAppLanguage(language);
        agentServiceMock.getModelCatalog.mockResolvedValue([]);
        agentServiceMock.getModelBindings.mockResolvedValue([]);
        const { user, container } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        const header = screen.getByTestId('page-header');
        const primary = await within(header).findByRole('button', { name: primaryLabel });
        await waitFor(() => expect(primary).toBeEnabled());
        expect(primary.parentElement).toHaveClass('wc-page-primary');
        expect(primary.parentElement?.children).toHaveLength(1);
        const overflow = within(header).getByRole('button', { name: overflowLabel });
        expect(overflow.closest('.wc-page-overflow')).not.toBeNull();
        expect(overflow.closest('.wc-page-primary')).toBeNull();
        expect(header.querySelectorAll('.wc-page-overflow')).toHaveLength(1);
        await user.click(overflow);
        await user.click(screen.getByRole('menuitem', { name: modelLabel }));
        const catalogDrawer = screen.getByRole('dialog', { name: catalogTitle });
        expect(catalogDrawer).toBeVisible();
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
        expect(catalogDrawer.querySelectorAll('.btn-primary')).toHaveLength(1);
        await user.keyboard('{Escape}');
        expect(overflow).toHaveFocus();
        await user.click(overflow);
        await user.click(screen.getByRole('menuitem', { name: bindingLabel }));
        const bindingDrawer = screen.getByRole('dialog', { name: bindingTitle });
        expect(bindingDrawer).toBeVisible();
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
        expect(bindingDrawer.querySelectorAll('.btn-primary')).toHaveLength(1);
    });

    it.each([false, true])('shows one header unlock primary to a planning reader with catalog %s', async hasCatalog => {
        agentServiceMock.getCapabilities.mockResolvedValue(capabilitiesFixture(['planning:read']));
        agentServiceMock.getModelCatalog.mockResolvedValue(hasCatalog ? [catalogFixture()] : []);
        agentServiceMock.getModelBindings.mockResolvedValue([]);
        const { container } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        const header = within(screen.getByTestId('page-header'));
        // The saved agent key outranks the admin key, so no in-place unlock is offered: the reader is told to remove it.
        const removeKey = await header.findByRole('link', { name: 'Open Settings → Access' });
        expect(removeKey).toHaveClass('btn-primary');
        expect(removeKey).toHaveAttribute('href', '/settings?tab=access');
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
        expect(screen.getByText(/uses an agent key, which takes precedence over your admin session here/)).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Unlock admin view' })).not.toBeInTheDocument();
        expect(header.queryByRole('button', { name: 'More actions' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: /^Edit / })).not.toBeInTheDocument();
    });

    it.each([
        [false, 'Добавить модель'],
        [true, 'Добавить привязку'],
    ])('shows one Russian next-step primary with catalog %s', async (hasCatalog, label) => {
        await changeAppLanguage('ru');
        agentServiceMock.getModelCatalog.mockResolvedValue(hasCatalog ? [catalogFixture()] : []);
        const { container } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
        await waitFor(() => expect(within(screen.getByTestId('page-header')).getByRole('button', { name: label })).toBeEnabled());
        expect(within(screen.getByTestId('page-header')).getByRole('button', { name: label })).toHaveClass('btn-primary');
        expect(container.querySelectorAll('.btn-primary')).toHaveLength(1);
    });

    it('keeps mutation controls unavailable to a planning reader', async () => {
        agentServiceMock.getCapabilities.mockResolvedValue(capabilitiesFixture(['planning:read']));
        renderWithProviders(<AgentModelAdministration />);
        expect(await screen.findByRole('heading', { name: 'Model catalog' })).toBeVisible();
        expect(screen.queryByRole('button', { name: /^Edit / })).not.toBeInTheDocument();
    });
    const reasonAnswers = [
        ['an empty reason', 400, { detail: fixture.emptyReason }, 'agentTeamSetup.requestFailure.reasonNotReceived'],
        ['a missing reason header', 422, { detail: [{ type: 'missing', loc: ['header', 'X-Agent-Rationale'], msg: 'Field required' }] }, 'agentTeamSetup.requestFailure.reasonNotReceived'],
        ['a reason it cannot read', 400, { detail: { code: 'agent_rationale_malformed', message: 'Words of the server' } }, 'agentTeamSetup.refusals.agent_rationale_malformed.label'],
        ['an unusable character', 400, { detail: { code: 'agent_rationale_unprintable', message: 'Words of the server' } }, 'agentTeamSetup.refusals.agent_rationale_unprintable.label'],
    ] as const;

    it.each((['catalog', 'binding'] as const).flatMap(scope => reasonAnswers.map(answer => [scope, ...answer] as const)))(
        'says for a refused %s change what %s means', async (scope, _name, status, data, key) => {
            const refusal = { response: { status, data } };
            agentServiceMock.updateModelCatalogEntry.mockRejectedValue(refusal);
            agentServiceMock.updateModelBinding.mockRejectedValue(refusal);
            const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team?tab=models'] });
            await screen.findByRole('heading', { name: 'Model catalog' });

            await user.click(screen.getByRole('button', { name: scope === 'catalog' ? /Edit model catalog entry Balanced Code/i : /Edit binding/i }));
            const drawer = screen.getByRole('dialog', { name: scope === 'catalog' ? /Edit catalog entry/i : /Edit model binding/i });
            const input = scope === 'catalog' ? within(drawer).getByRole('textbox', { name: /provider/i }) : within(drawer).getByLabelText('Tools');
            await user.clear(input);
            await user.type(input, 'changed');
            await user.click(within(drawer).getByRole('button', { name: 'Save' }));
            const dialog = screen.getByRole('dialog', { name: scope === 'catalog' ? 'Save changes to this model catalog entry?' : 'Save changes to this actor model binding?' });
            await user.type(within(dialog).getByLabelText('Change rationale'), 'Fixture reason');
            await user.click(within(dialog).getByRole('button', { name: scope === 'catalog' ? 'Save entry' : 'Save binding' }));

            await waitFor(() => expect(document.body).toHaveTextContent(i18n.t(key)));
            expect(document.body).not.toHaveTextContent(/Words of the server|AgentPlanningCommandContext|Field required/);
        });

});

import { act, render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClientProvider } from '@tanstack/react-query';
import { createMemoryRouter, RouterProvider } from 'react-router-dom';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type { AgentActorRosterItem, AgentModelBinding, AgentTeamMaster, AgentTeamMemberSpec, AgentTeamMemberStatus, AgentTeamStatus } from '../../types/agent';
import type {
    TeamMemberProfile,
    TeamMemberProfileCreate,
    TeamMemberProfileUpdate,
} from '../../types/team';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { ToastProvider } from '../feedback/ToastProvider';
import { TeamProfileManager } from './TeamProfileManager';
import { ASSIGNMENT_MODES_FOR_ROLE } from './roleAssignmentModes';
import { buildDirectory, indexTeamStatus, type DirectoryRow } from './directoryModel';
import { grantTestAdmin, revokeTestAdmin, testAdminIdentity } from '../../test/adminSession';
import { localIdentity } from '../../test/identityFixtures';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';

const teamServiceMock = vi.hoisted(() => ({
    getProfiles: vi.fn(),
    getProfileMergePreview: vi.fn(),
    mergeProfile: vi.fn(),
    createProfile: vi.fn(),
    updateProfile: vi.fn(),
    deleteProfile: vi.fn(),
    createProfileSkill: vi.fn(),
    updateProfileSkill: vi.fn(),
    deleteProfileSkill: vi.fn(),
}));
const planningMock = vi.hoisted(() => ({ readInitial: vi.fn() }));
const agentServiceMock = vi.hoisted(() => ({
    linkActorProfile: vi.fn(), getActorRoster: vi.fn(), getAgentTeamStatus: vi.fn(), getAgentTeamStartingPoints: vi.fn(), acknowledgeRuntimeIdentityChange: vi.fn(),
}));
vi.mock('../../services/supplierQuotaService', () => ({ supplierQuotaService: { list: async () => [] } }));
vi.mock('../../services/agentService', () => ({ agentService: agentServiceMock }));
vi.mock('../../services/planningInputService', () => ({ planningInputService: planningMock }));
vi.mock('../../services/teamService', () => ({ teamService: teamServiceMock }));
const apiMock = vi.hoisted(() => ({ get: vi.fn(), put: vi.fn(), post: vi.fn() }));
vi.mock('../../services/api', () => ({ default: apiMock }));

const profileFixture = (overrides: Partial<TeamMemberProfile> = {}): TeamMemberProfile => ({
    id: 42,
    seed_key: 'frontend-worker',
    display_name: 'Frontend Worker',
    email: null,
    headline: 'React implementation worker',
    summary: null,
    notes: null,
    automation_enabled: true,
    profile_kind: 'agent',
    assignment_modes: ['execution'],
    skills: [],
    created_at: '2026-07-28T10:00:00Z',
    updated_at: '2026-07-28T10:00:00Z',
    ...overrides,
});

const bindingFixture = (): AgentModelBinding => ({
    id: 5, actor_id: 9, model_catalog_id: 3, is_default: true, enabled: true, tool_tags: [], data_policy_tags: [],
    revision: 1, model_catalog_key: 'sonnet', selectable: true, live_assignment_count: 0, historical_assignment_count: 0,
    run_reference_count: 0, created_at: '', updated_at: '',
    model_catalog: {
        id: 3, key: 'sonnet', provider: 'anthropic', configured_model_alias: 'claude-sonnet-5-5', reasoning_tier: 3,
        context_tier: 'large', modality_tags: [], cost_tier: 'medium', latency_tier: 'balanced', local_first: false, effort: 'unknown', enabled: true, revision: 1,
        last_verified_at: null, created_at: '', updated_at: '',
    },
});

const actorFixture = (): AgentActorRosterItem => ({
    id: 9, name: 'frontend-worker', display_name: 'Frontend Worker', scopes: [], enabled: true, role: 'worker', profile_id: 42,
    work_policy: 'default', max_parallel_work: 1, queue_revision: 1, created_at: '', last_seen_at: '2026-07-28T10:00:00Z',
    actor_revision: 1, profile_revision: null, profile: null, eligible_model_bindings: [bindingFixture()],
    queued_assignments: 0, accepted_assignments: 0, running_runs: 0,
});

const rowFor = (profile: TeamMemberProfile, roster: AgentActorRosterItem[] = [], state: 'loaded' | 'unavailable' = 'loaded'): DirectoryRow => (
    buildDirectory([profile], roster, state, Date.parse('2026-07-28T10:05:00Z'))[0]
);

const renderDrawer = (row: DirectoryRow | null, extra: { onCreated?: (id: number) => void; onClose?: () => void } = {}) => renderWithProviders(
    <TeamProfileManager row={row}
        onClose={extra.onClose ?? vi.fn()} onCreated={extra.onCreated ?? vi.fn()} />,
    { identity: () => testAdminIdentity() ?? localIdentity() },
);

describe('team profile drawer', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        planningMock.readInitial.mockImplementation(async (_kind: string, id: number) => ({
            resource_id: id, resource: profileFixture({ id }), expected_revisions: { 1: 7, 2: 3 }, complete: true,
        }));
        teamServiceMock.createProfile.mockImplementation(async (data: TeamMemberProfileCreate) => profileFixture({ id: 101, ...data }));
        teamServiceMock.updateProfile.mockImplementation(async (_id: number, data: TeamMemberProfileUpdate) => profileFixture(data));
    });

    it('round-trips seed key, profile kind, and assignment modes in create payloads', async () => {
        const onCreated = vi.fn();
        const { user } = renderDrawer(null, { onCreated });

        expect(screen.getByRole('dialog', { name: 'Add person' })).toBeVisible();
        expect(screen.queryByRole('heading', { name: 'Capabilities' })).not.toBeInTheDocument();
        await user.type(screen.getByRole('textbox', { name: 'Seed key' }), 'frontend-specialist');
        await user.type(screen.getByRole('textbox', { name: 'Display name' }), 'Frontend Specialist');
        await user.selectOptions(screen.getByRole('combobox', { name: 'Profile kind' }), 'agent');
        await user.click(screen.getByRole('checkbox', { name: 'Execution' }));
        await user.click(screen.getByRole('checkbox', { name: 'Verification' }));
        await user.click(screen.getByRole('button', { name: 'Create agent profile' }));

        await waitFor(() => expect(teamServiceMock.createProfile).toHaveBeenCalledWith({
            seed_key: 'frontend-specialist',
            display_name: 'Frontend Specialist',
            email: null,
            headline: null,
            summary: null,
            notes: null,
            automation_enabled: true,
            profile_kind: 'agent',
            assignment_modes: ['execution', 'verification'],
        }));
        await waitFor(() => expect(onCreated).toHaveBeenCalledWith(101));
    });

    it('describes the chosen profile kind in the title, subtitle, guidance and create action', async () => {
        const { user } = renderDrawer(null);
        const kindSelect = screen.getByRole('combobox', { name: 'Profile kind' });

        expect(screen.getByRole('dialog', { name: 'Add person' })).toBeVisible();
        expect(screen.getByText('A new person on the team')).toBeVisible();
        expect(screen.getByRole('button', { name: 'Add person' })).toBeEnabled();

        await user.selectOptions(kindSelect, 'agent');
        expect(screen.getByRole('dialog', { name: 'Add agent profile' })).toBeVisible();
        expect(screen.getByText('Describes what an agent can do and when it is available')).toBeVisible();
        expect(screen.getByText(/does not connect a runtime/)).toBeVisible();
        expect(kindSelect).toHaveAccessibleDescription(/does not connect a runtime/);
        expect(screen.getByRole('button', { name: 'Create agent profile' })).toBeEnabled();
        expect(screen.getByRole('status')).toHaveTextContent(/^Add agent profile$/);

        await user.selectOptions(kindSelect, 'hybrid');
        expect(screen.getByRole('dialog', { name: 'Add hybrid profile' })).toBeVisible();
        expect(screen.getByRole('status')).toHaveTextContent(/^Add hybrid profile$/);
        expect(screen.getByText(/covers work by a person and an agent/)).toBeVisible();
        expect(screen.getByRole('button', { name: 'Create hybrid profile' })).toBeEnabled();
        expect(screen.queryByRole('button', { name: 'Create agent profile' })).not.toBeInTheDocument();
    });

    it('omits immutable seed key from updates while preserving kind and modes', async () => {
        const profile = profileFixture({ seed_key: 'immutable-hybrid', profile_kind: 'hybrid', assignment_modes: ['execution', 'verification'] });
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 7, 2: 3 }, complete: true });
        const { user } = renderDrawer(rowFor(profile));

        expect(await screen.findByRole('textbox', { name: 'Seed key' })).toHaveAttribute('readonly');
        expect(screen.getByRole('combobox', { name: 'Profile kind' })).toHaveValue('hybrid');
        expect(screen.getByRole('checkbox', { name: 'Execution' })).toBeChecked();
        expect(screen.getByRole('checkbox', { name: 'Verification' })).toBeChecked();

        await waitFor(() => expect(screen.getByRole('button', { name: 'Save' })).toBeEnabled());
        await user.click(screen.getByRole('button', { name: 'Save' }));

        await waitFor(() => expect(teamServiceMock.updateProfile).toHaveBeenCalledTimes(1));
        const [profileId, payload, revisions] = teamServiceMock.updateProfile.mock.calls[0] as [number, TeamMemberProfileUpdate, Record<number, number>];
        expect(profileId).toBe(profile.id);
        expect(payload).toEqual({
            display_name: profile.display_name,
            email: null,
            headline: profile.headline,
            summary: null,
            notes: null,
            automation_enabled: true,
            profile_kind: 'hybrid',
            assignment_modes: ['execution', 'verification'],
        });
        expect(payload).not.toHaveProperty('seed_key');
        expect(revisions).toEqual({ 1: 7, 2: 3 });
    });

    it('shows an agent its read-only model binding and one sentence about when it receives work', async () => {
        const profile = profileFixture();
        renderDrawer(rowFor(profile, [actorFixture()]));

        const binding = await screen.findByRole('list', { name: 'Model binding' });
        expect(binding).toHaveTextContent('claude-sonnet-5-5');
        expect(binding).toHaveTextContent('anthropic');
        expect(screen.getByText(/An agent receives work only while it is connected/)).toBeVisible();
        expect(screen.queryByText(/Automation is only one routing prerequisite/)).not.toBeInTheDocument();
        expect(screen.queryByRole('note')).not.toBeInTheDocument();
        expect(screen.getByText('Default availability')).toBeVisible();
        // The roster was read, so nothing in the drawer stands in for a hidden section.
        expect(screen.queryByTestId('admin-locked-surface')).not.toBeInTheDocument();
    });

    it('gives a hybrid profile the person calendar, because it shares the calendar of the person it covers', async () => {
        const profile = profileFixture({ profile_kind: 'hybrid', assignment_modes: ['execution'] });
        renderDrawer(rowFor(profile, [actorFixture()]));
        await screen.findByRole('textbox', { name: 'Display name' });

        apiMock.get.mockImplementation(async (path: string) => ({
            data: path === '/calendars' ? [{ id: 1, name: 'Work', year: 2026, timezone: 'UTC' }]
                : path.endsWith('/availability') ? { version: 1, calendar_id: 1, calendar_selection_required: false, allocation_calendar_conflicts: [], absences: [] }
                    : { days: [], allocations: [], timezone: 'UTC' },
        }));
        await userEvent.setup().click(screen.getByText('Default availability'));

        expect(await screen.findByText('Person calendar')).toBeInTheDocument();
        expect(screen.queryByText('Agent calendar')).not.toBeInTheDocument();
    });

    it('says Unknown for the model and connection when the roster cannot be read', async () => {
        renderDrawer(rowFor(profileFixture(), [], 'unavailable'));
        await screen.findByRole('textbox', { name: 'Display name' });

        expect(screen.getAllByText('Unknown')).toHaveLength(2);
        expect(screen.getByRole('heading', { name: 'Hidden: This agent\'s connection steps' })).toBeVisible();
        expect(screen.getByRole('button', { name: 'Unlock admin view' })).toBeVisible();
    });

    it('does not describe a person with a model or routing sentence', async () => {
        renderDrawer(rowFor(profileFixture({ profile_kind: 'human' })));
        await screen.findByRole('textbox', { name: 'Display name' });

        expect(screen.queryByRole('heading', { name: 'Model binding' })).not.toBeInTheDocument();
        expect(screen.queryByText(/An agent receives work/)).not.toBeInTheDocument();
    });

    it('adds a capability with the observed revisions', async () => {
        teamServiceMock.createProfileSkill.mockResolvedValue({});
        const { user } = renderDrawer(rowFor(profileFixture({ profile_kind: 'human' })));

        await waitFor(() => expect(screen.getByRole('button', { name: 'Add capability' })).toBeEnabled());
        await user.click(screen.getByRole('button', { name: 'Add capability' }));
        await user.type(screen.getByRole('textbox', { name: /^Capability/ }), 'Cryptography');
        const form = screen.getByRole('form', { name: 'Capabilities' });
        await user.click(within(form).getByRole('button', { name: 'Add capability' }));

        await waitFor(() => expect(teamServiceMock.createProfileSkill).toHaveBeenCalledTimes(1));
        const [profileId, data, revisions] = teamServiceMock.createProfileSkill.mock.calls[0];
        expect(profileId).toBe(42);
        expect(data).toMatchObject({ skill_name: 'Cryptography', skill_key: 'cryptography', level: 3 });
        expect(revisions).toEqual({ 1: 7, 2: 3 });
    });

    it('announces profile mutation failures to assistive technology', async () => {
        teamServiceMock.createProfile.mockRejectedValueOnce({ response: { status: 400, data: { detail: 'Profile save failed.' } } });
        const { user } = renderDrawer(null);

        await user.type(screen.getByRole('textbox', { name: 'Display name' }), 'Unavailable Worker');
        await user.click(screen.getByRole('button', { name: 'Add person' }));

        expect(await screen.findByRole('alert')).toHaveTextContent('Profile save failed.');
    });
});

describe('profile conflict observation', () => {
    it('keeps the typed value and original complete map until explicit reapply', async () => {
        const profile = profileFixture();
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 7, 2: 3 }, complete: true });
        teamServiceMock.updateProfile.mockRejectedValue({ response: { status: 409, data: { detail: 'Scope changed' } } });
        const { user } = renderDrawer(rowFor(profile));
        await waitFor(() => expect(screen.getByRole('button', { name: 'Save' })).toBeEnabled());
        const input = screen.getByRole('textbox', { name: 'Display name' });
        await user.clear(input); await user.type(input, 'Retained draft');
        const reads = planningMock.readInitial.mock.calls.length;
        planningMock.readInitial.mockResolvedValue({ resource: { ...profile, display_name: 'Peer update' }, expected_revisions: { 1: 8, 2: 4, 3: 1 }, complete: true });
        await user.click(screen.getByRole('button', { name: 'Save' }));
        await screen.findByRole('alert');
        expect(input).toHaveValue('Retained draft');
        expect(planningMock.readInitial.mock.calls.length).toBe(reads);
        expect(teamServiceMock.updateProfile.mock.lastCall?.[2]).toEqual({ 1: 7, 2: 3 });
        await user.click(screen.getByRole('button', { name: 'Keep draft with current version' }));
        await waitFor(() => expect(planningMock.readInitial.mock.calls.length).toBe(reads + 1));
        await user.click(screen.getByRole('button', { name: 'Save' }));
        await waitFor(() => expect(teamServiceMock.updateProfile.mock.lastCall?.[2]).toEqual({ 1: 8, 2: 4, 3: 1 }));
        expect(input).toHaveValue('Retained draft');
    });
});


describe('capability edit controls', () => {
    const skillFixture = (id: number, name: string) => ({
        id, profile_id: 42, skill_key: name.toLowerCase(), skill_name: name, category: null, level: 3, interest: 3,
        is_weakness: false, keywords_json: [], notes: null, created_at: '', updated_at: '',
    });

    beforeEach(() => {
        vi.clearAllMocks();
        teamServiceMock.updateProfileSkill.mockResolvedValue({});
    });

    it('names every capability edit button after its capability and returns focus to that capability on cancel', async () => {
        const profile = profileFixture({
            profile_kind: 'human',
            skills: [skillFixture(1, 'Cryptography'), skillFixture(2, 'Frontend'), skillFixture(3, 'Design'), skillFixture(4, 'Testing')] as TeamMemberProfile['skills'],
        });
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 7 }, complete: true });
        const { user } = renderDrawer(rowFor(profile));

        expect(await screen.findByRole('button', { name: 'Edit Testing' })).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Edit' })).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Edit Frontend' }));
        await user.click(within(screen.getByRole('form', { name: 'Capabilities' })).getByRole('button', { name: 'Cancel' }));

        await waitFor(() => expect(screen.queryByRole('form', { name: 'Capabilities' })).not.toBeInTheDocument());
        expect(screen.getByRole('button', { name: 'Edit Frontend' })).toHaveFocus();
    });

    it('returns focus to the renamed capability after saving its edit', async () => {
        const profile = profileFixture({
            profile_kind: 'human',
            skills: [skillFixture(1, 'Cryptography'), skillFixture(2, 'Frontend')] as TeamMemberProfile['skills'],
        });
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 7 }, complete: true });
        const { user } = renderDrawer(rowFor(profile));

        await user.click(await screen.findByRole('button', { name: 'Edit Frontend' }));
        const form = screen.getByRole('form', { name: 'Capabilities' });
        const nameInput = within(form).getByRole('textbox', { name: /^Capability/ });
        await user.clear(nameInput);
        await user.type(nameInput, 'Frontend UI');
        const renamed = {
            ...profile,
            skills: [skillFixture(1, 'Cryptography'), skillFixture(2, 'Frontend UI')] as TeamMemberProfile['skills'],
        };
        planningMock.readInitial.mockResolvedValue({ resource: renamed, expected_revisions: { 1: 8 }, complete: true });
        await user.click(within(form).getByRole('button', { name: 'Save capability' }));

        await waitFor(() => expect(screen.queryByRole('form', { name: 'Capabilities' })).not.toBeInTheDocument());
        await waitFor(() => expect(screen.getByRole('button', { name: 'Edit Frontend UI' })).toHaveFocus());
    });

    it('sends focus to Add capability after adding a capability', async () => {
        const profile = profileFixture({ profile_kind: 'human' });
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 7 }, complete: true });
        teamServiceMock.createProfileSkill.mockResolvedValue({});
        const { user } = renderDrawer(rowFor(profile));

        await user.click(await screen.findByRole('button', { name: 'Add capability' }));
        await user.type(screen.getByRole('textbox', { name: /^Capability/ }), 'Cryptography');
        await user.click(within(screen.getByRole('form', { name: 'Capabilities' })).getByRole('button', { name: 'Add capability' }));

        await waitFor(() => expect(screen.queryByRole('form', { name: 'Capabilities' })).not.toBeInTheDocument());
        await waitFor(() => expect(screen.getByRole('button', { name: 'Add capability' })).toHaveFocus());
    });
});

describe('profile drawer keeps its values and revisions together', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        teamServiceMock.updateProfile.mockImplementation(async (_id: number, data: TeamMemberProfileUpdate) => profileFixture(data));
    });

    it('fills the form from the profile as observed, not from the cached row, and saves it at the same revisions', async () => {
        const cached = profileFixture({ display_name: 'Cached Name', headline: 'Cached headline' });
        planningMock.readInitial.mockResolvedValue({
            resource: profileFixture({ display_name: 'Peer Name', headline: 'Peer headline' }), expected_revisions: { 1: 9 }, complete: true,
        });
        const { user } = renderDrawer(rowFor(cached));

        expect(await screen.findByRole('textbox', { name: 'Display name' })).toHaveValue('Peer Name');
        expect(screen.getByRole('textbox', { name: 'Headline' })).toHaveValue('Peer headline');
        await user.click(screen.getByRole('button', { name: 'Save' }));

        await waitFor(() => expect(teamServiceMock.updateProfile).toHaveBeenCalledTimes(1));
        const [, payload, revisions] = teamServiceMock.updateProfile.mock.calls[0] as [number, TeamMemberProfileUpdate, Record<number, number>];
        expect(payload).toMatchObject({ display_name: 'Peer Name', headline: 'Peer headline' });
        expect(revisions).toEqual({ 1: 9 });
    });

    it('does not show the cached values while the profile is still being read', async () => {
        let release: (value: unknown) => void = () => {};
        planningMock.readInitial.mockReturnValue(new Promise(resolve => { release = resolve; }));
        renderDrawer(rowFor(profileFixture({ display_name: 'Cached Name' })));

        expect(await screen.findByRole('status')).toHaveTextContent('Loading');
        expect(screen.queryByRole('textbox', { name: 'Display name' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Save' })).not.toBeInTheDocument();
        release({ resource: profileFixture({ display_name: 'Observed Name' }), expected_revisions: { 1: 2 }, complete: true });
        expect(await screen.findByRole('textbox', { name: 'Display name' })).toHaveValue('Observed Name');
    });

    it('moves the saved revisions on after a capability change only when nobody else changed the profile', async () => {
        const profile = profileFixture({ profile_kind: 'human' });
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 7 }, complete: true });
        teamServiceMock.createProfileSkill.mockResolvedValue({});
        const { user } = renderDrawer(rowFor(profile));
        await user.click(await screen.findByRole('button', { name: 'Add capability' }));
        await user.type(screen.getByRole('textbox', { name: /^Capability/ }), 'Cryptography');
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 8 }, complete: true });
        await user.click(within(screen.getByRole('form', { name: 'Capabilities' })).getByRole('button', { name: 'Add capability' }));
        await waitFor(() => expect(teamServiceMock.createProfileSkill).toHaveBeenCalledTimes(1));
        await waitFor(() => expect(screen.queryByRole('form', { name: 'Capabilities' })).not.toBeInTheDocument());

        await user.click(screen.getByRole('button', { name: 'Save' }));
        await waitFor(() => expect(teamServiceMock.updateProfile).toHaveBeenCalledTimes(1));
        expect(teamServiceMock.updateProfile.mock.lastCall?.[2]).toEqual({ 1: 8 });
    });

    it('keeps the older revisions after a capability change when someone else edited the profile fields', async () => {
        const profile = profileFixture({ profile_kind: 'human' });
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 7 }, complete: true });
        teamServiceMock.createProfileSkill.mockResolvedValue({});
        const { user } = renderDrawer(rowFor(profile));
        await user.click(await screen.findByRole('button', { name: 'Add capability' }));
        await user.type(screen.getByRole('textbox', { name: /^Capability/ }), 'Cryptography');
        planningMock.readInitial.mockResolvedValue({
            resource: { ...profile, display_name: 'Peer edit' }, expected_revisions: { 1: 8 }, complete: true,
        });
        await user.click(within(screen.getByRole('form', { name: 'Capabilities' })).getByRole('button', { name: 'Add capability' }));
        await waitFor(() => expect(screen.queryByRole('form', { name: 'Capabilities' })).not.toBeInTheDocument());

        await user.click(screen.getByRole('button', { name: 'Save' }));
        await waitFor(() => expect(teamServiceMock.updateProfile).toHaveBeenCalledTimes(1));
        expect(teamServiceMock.updateProfile.mock.lastCall?.[2]).toEqual({ 1: 7 });
    });
});

describe('profile drawer says which changes save on their own', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        teamServiceMock.updateProfile.mockImplementation(async (_id: number, data: TeamMemberProfileUpdate) => profileFixture(data));
        teamServiceMock.createProfileSkill.mockResolvedValue({});
    });

    it('labels the footer as profile-only and each child section as saving on its own', async () => {
        renderDrawer(rowFor(profileFixture({ profile_kind: 'human' })));

        expect(await screen.findByText('Saved with the Save button at the bottom of this drawer.')).toBeVisible();
        expect(screen.getByText('Each capability is saved when you add, edit or delete it.')).toBeVisible();
        expect(screen.getByText(/not with the profile Save/)).toBeVisible();
        expect(screen.getByRole('button', { name: 'Cancel' })).toHaveAccessibleDescription(/Save and Cancel apply to the profile fields above only/);
        expect(screen.getByRole('button', { name: 'Cancel' })).toHaveAccessibleDescription(/Cancel does not undo them/);
    });

    it('does not describe the footer scope when adding a person, where no child sections exist', async () => {
        renderDrawer(null);

        expect(await screen.findByRole('textbox', { name: 'Display name' })).toBeVisible();
        expect(screen.queryByText(/Cancel does not undo them/)).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Cancel' })).not.toHaveAttribute('aria-describedby');
    });

    it('confirms a saved capability, and the outer Cancel leaves it saved while discarding the unsaved profile draft', async () => {
        const profile = profileFixture({ profile_kind: 'human' });
        const onClose = vi.fn();
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 7 }, complete: true });
        const { user } = renderDrawer(rowFor(profile), { onClose });

        await user.click(await screen.findByRole('button', { name: 'Add capability' }));
        await user.type(screen.getByRole('textbox', { name: /^Capability/ }), 'Cryptography');
        await user.click(within(screen.getByRole('form', { name: 'Capabilities' })).getByRole('button', { name: 'Add capability' }));

        expect(await screen.findByText('Capability saved.')).toBeVisible();
        await user.type(screen.getByRole('textbox', { name: 'Headline' }), ' unsaved draft');
        await user.click(screen.getByRole('button', { name: 'Cancel' }));
        expect(onClose).not.toHaveBeenCalled();
        await user.click(await screen.findByRole('button', { name: 'Discard changes' }));

        expect(onClose).toHaveBeenCalledTimes(1);
        expect(teamServiceMock.createProfileSkill).toHaveBeenCalledTimes(1);
        expect(teamServiceMock.updateProfile).not.toHaveBeenCalled();
        expect(screen.getByText('Capability saved.')).toBeVisible();
    });
});

describe('profile drawer protects unsaved edits on dismissal', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        planningMock.readInitial.mockImplementation(async (_kind: string, id: number) => ({
            resource_id: id, resource: profileFixture({ id, profile_kind: 'human' }), expected_revisions: { 1: 7 }, complete: true,
        }));
    });

    it('offers keep editing or discard on Escape, Close and Cancel after a new person gets a name', async () => {
        const onClose = vi.fn();
        const { user } = renderDrawer(null, { onClose });
        await user.selectOptions(screen.getByRole('combobox', { name: 'Profile kind' }), 'agent');
        await user.type(screen.getByRole('textbox', { name: 'Display name' }), 'Draft Agent');

        for (const dismiss of [
            () => user.keyboard('{Escape}'),
            () => user.click(screen.getByRole('button', { name: 'Close' })),
            () => user.click(screen.getByRole('button', { name: 'Cancel' })),
        ]) {
            await dismiss();
            expect(await screen.findByRole('dialog', { name: 'Unsaved changes' })).toBeVisible();
            expect(onClose).not.toHaveBeenCalled();
            await user.click(screen.getByRole('button', { name: 'Keep editing' }));
            expect(screen.queryByRole('dialog', { name: 'Unsaved changes' })).not.toBeInTheDocument();
            expect(screen.getByRole('textbox', { name: 'Display name' })).toHaveValue('Draft Agent');
        }

        await user.keyboard('{Escape}');
        await user.click(await screen.findByRole('button', { name: 'Discard changes' }));
        expect(onClose).toHaveBeenCalledTimes(1);
    });

    it('asks before in-app navigation leaves a drawer with a draft, in a data router', async () => {
        const router = createMemoryRouter([
            { path: '/team', element: <TeamProfileManager row={null} onClose={vi.fn()} onCreated={vi.fn()} /> },
            { path: '*', element: <p>Elsewhere</p> },
        ], { initialEntries: ['/team'] });
        const user = userEvent.setup();
        render(<QueryClientProvider client={createTestQueryClient()}><ToastProvider><RouterProvider router={router} /></ToastProvider></QueryClientProvider>);
        await user.type(screen.getByRole('textbox', { name: 'Display name' }), 'Draft Person');

        await act(async () => { void router.navigate('/elsewhere'); });
        expect(await screen.findByRole('dialog', { name: 'Unsaved changes' })).toBeVisible();
        expect(router.state.location.pathname).toBe('/team');
        await user.click(screen.getByRole('button', { name: 'Keep editing' }));
        expect(screen.getByRole('textbox', { name: 'Display name' })).toHaveValue('Draft Person');

        await act(async () => { void router.navigate('/elsewhere'); });
        await user.click(await screen.findByRole('button', { name: 'Discard changes' }));
        await waitFor(() => expect(router.state.location.pathname).toBe('/elsewhere'));
    });

    it('does not ask about a profile that just saved, even when re-reading it fails', async () => {
        const profile = profileFixture({ profile_kind: 'human' });
        const onClose = vi.fn();
        planningMock.readInitial.mockResolvedValueOnce({ resource: profile, expected_revisions: { 1: 7 }, complete: true });
        planningMock.readInitial.mockRejectedValueOnce(new Error('offline'));
        const { user } = renderDrawer(rowFor(profile), { onClose });
        await user.type(await screen.findByRole('textbox', { name: 'Headline' }), ' edited');
        await waitFor(() => expect(screen.getByRole('button', { name: 'Save' })).toBeEnabled());
        await user.click(screen.getByRole('button', { name: 'Save' }));
        await waitFor(() => expect(teamServiceMock.updateProfile).toHaveBeenCalledTimes(1));
        await waitFor(() => expect(planningMock.readInitial).toHaveBeenCalledTimes(2));

        await user.keyboard('{Escape}');
        expect(onClose).toHaveBeenCalledTimes(1);
        expect(screen.queryByRole('dialog', { name: 'Unsaved changes' })).not.toBeInTheDocument();
    });

    it('closes a clean form at once from Escape and Cancel', async () => {
        const onClose = vi.fn();
        const { user } = renderDrawer(null, { onClose });
        await user.keyboard('{Escape}');
        await user.click(screen.getByRole('button', { name: 'Cancel' }));
        expect(onClose).toHaveBeenCalledTimes(2);
        expect(screen.queryByRole('dialog', { name: 'Unsaved changes' })).not.toBeInTheDocument();
    });

    it('does not count a capability that saved on its own, and does count an open capability form with typed values', async () => {
        const profile = profileFixture({ profile_kind: 'human' });
        const onClose = vi.fn();
        planningMock.readInitial.mockResolvedValue({ resource: profile, expected_revisions: { 1: 7 }, complete: true });
        teamServiceMock.createProfileSkill.mockResolvedValue({});
        const { user } = renderDrawer(rowFor(profile), { onClose });

        await user.click(await screen.findByRole('button', { name: 'Add capability' }));
        await user.type(screen.getByRole('textbox', { name: /^Capability/ }), 'Cryptography');
        await user.keyboard('{Escape}');
        expect(await screen.findByRole('dialog', { name: 'Unsaved changes' })).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Keep editing' }));
        expect(screen.getByRole('textbox', { name: /^Capability/ })).toHaveValue('Cryptography');

        await user.click(within(screen.getByRole('form', { name: 'Capabilities' })).getByRole('button', { name: 'Add capability' }));
        expect(await screen.findByText('Capability saved.')).toBeVisible();
        await user.keyboard('{Escape}');
        expect(onClose).toHaveBeenCalledTimes(1);
        expect(screen.queryByRole('dialog', { name: 'Unsaved changes' })).not.toBeInTheDocument();
    });

    it('treats an edited profile as clean again once the values match what was observed', async () => {
        const onClose = vi.fn();
        const { user } = renderDrawer(rowFor(profileFixture({ profile_kind: 'human' })), { onClose });
        const headline = await screen.findByRole('textbox', { name: 'Headline' });
        await user.type(headline, 'x');
        await user.type(headline, '{Backspace}');
        await user.keyboard('{Escape}');
        expect(onClose).toHaveBeenCalledTimes(1);
    });
});

describe('agent without a profile', () => {
    const profilelessActor = (): AgentActorRosterItem => ({ ...actorFixture(), id: 11, name: 'review-bot', display_name: 'Review Bot', role: 'verifier', profile_id: null });
    const profilelessRow = () => buildDirectory([], [profilelessActor()], 'loaded', Date.parse('2026-07-28T10:05:00Z'))[0];

    beforeEach(() => {
        vi.clearAllMocks();
        grantTestAdmin();
        teamServiceMock.createProfile.mockImplementation(async (data: TeamMemberProfileCreate) => profileFixture({ id: 101, ...data }));
        agentServiceMock.linkActorProfile.mockResolvedValue(undefined);
        agentServiceMock.getActorRoster.mockImplementation(async () => [actorFixture(), profilelessActor()]);
    });
    afterEach(() => { revokeTestAdmin(); });

    it('says there is no profile and offers no way to create a person', () => {
        renderDrawer(profilelessRow());

        expect(screen.getByText(/has no profile yet/)).toBeVisible();
        expect(screen.getByRole('button', { name: 'Create and link profile' })).toBeEnabled();
        expect(screen.getByRole('list', { name: 'Model binding' })).toHaveTextContent('claude-sonnet-5-5');
        expect(screen.queryByRole('textbox', { name: 'Display name' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Create' })).not.toBeInTheDocument();
        expect(screen.queryByRole('heading', { name: 'Capabilities' })).not.toBeInTheDocument();
        expect(planningMock.readInitial).not.toHaveBeenCalled();
    });

    it('creates an agent profile for the agent and links it', async () => {
        const onCreated = vi.fn();
        const { user } = renderDrawer(profilelessRow(), { onCreated });

        await user.click(screen.getByRole('button', { name: 'Create and link profile' }));

        await waitFor(() => expect(onCreated).toHaveBeenCalledWith(101));
        expect(teamServiceMock.createProfile).toHaveBeenCalledWith(expect.objectContaining({
            display_name: 'Review Bot', profile_kind: 'agent', assignment_modes: ['verification'], seed_key: null,
        }));
        expect(agentServiceMock.linkActorProfile).toHaveBeenCalledWith(11, 101);
    });

    it('retries only the link when linking failed after the profile was created', async () => {
        agentServiceMock.linkActorProfile.mockRejectedValueOnce({ response: { status: 403, data: { detail: 'Admin key required.' } } });
        const onCreated = vi.fn();
        const { user } = renderDrawer(profilelessRow(), { onCreated });

        await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('could not be linked');
        expect(onCreated).not.toHaveBeenCalled();

        await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
        await waitFor(() => expect(onCreated).toHaveBeenCalledWith(101));
        expect(teamServiceMock.createProfile).toHaveBeenCalledTimes(1);
        expect(agentServiceMock.linkActorProfile).toHaveBeenCalledTimes(2);
    });

    it('cannot create the profile without the admin key and says why', () => {
        revokeTestAdmin();
        renderDrawer(profilelessRow());

        expect(screen.getByRole('button', { name: 'Create and link profile' })).toBeDisabled();
        expect(screen.getByRole('heading', { name: 'Hidden: Linking a profile' })).toBeVisible();
        expect(screen.getByRole('button', { name: 'Unlock admin view' })).toBeVisible();
    });

    it('shows the profile choice with no locked explanation once the admin view is on', () => {
        grantTestAdmin();
        renderDrawer(profilelessRow());

        expect(screen.getByRole('button', { name: 'Create and link profile' })).toBeEnabled();
        expect(screen.queryByTestId('admin-locked-surface')).not.toBeInTheDocument();
    });

    it('says before creating what the new profile is and that no existing link is removed', () => {
        renderDrawer(profilelessRow());

        const review = screen.getByRole('group', { name: 'What will be saved' });
        expect(review).toHaveTextContent('Review Bot (review-bot) · Reviewer');
        expect(review).toHaveTextContent('A new agent profile named Review Bot will be created and linked to Review Bot (review-bot) · Reviewer.');
        expect(review).toHaveTextContent('has no profile now, so no existing link is removed');
    });

    describe('for a PM agent', () => {
        // The backend routing policy test reads the same file, so the page and routing cannot change apart.
        const shared = JSON.parse(readFileSync(resolve(process.cwd(), '../config/role-profile-assignment-modes.json'), 'utf8')) as {
            roles: Record<string, TeamMemberProfile['assignment_modes']>;
        };
        const pmModes = shared.roles.pm;
        const pmActor = (): AgentActorRosterItem => ({ ...profilelessActor(), id: 13, name: 'planner-bot', display_name: 'Planner Bot', role: 'pm' });
        const renderPm = () => {
            const rows = buildDirectory([
                profileFixture({ id: 51, seed_key: null, display_name: 'Executor Desk', assignment_modes: ['execution'] }),
                profileFixture({ id: 52, seed_key: null, display_name: 'Planner Desk', assignment_modes: ['ownership'] }),
            ], [pmActor()], 'loaded', Date.parse('2026-07-28T10:05:00Z'));
            const row = rows.find(entry => entry.key === 'actor-13')!;
            return renderWithProviders(<TeamProfileManager row={row} directory={rows} onClose={vi.fn()} onCreated={vi.fn()} />);
        };

        it('uses the role to assignment mode mapping routing uses', () => {
            expect(Object.fromEntries(Object.entries(ASSIGNMENT_MODES_FOR_ROLE).map(([role, modes]) => [role, [...modes].sort()])))
                .toEqual(shared.roles);
        });

        it('offers only profiles with every mode routing needs for a PM, and gives a new PM profile those modes', async () => {
            agentServiceMock.getActorRoster.mockImplementation(async () => [pmActor()]);
            const { user } = renderPm();

            expect(screen.getByRole('radio', { name: /^Planner Desk/ })).toBeVisible();
            // Routing gives a PM no execution work, so a profile that can only execute is not offered for one.
            expect(screen.queryByRole('radio', { name: /^Executor Desk/ })).not.toBeInTheDocument();
            await user.click(screen.getByRole('radio', { name: /^Create a new profile/ }));
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));

            await waitFor(() => expect(agentServiceMock.linkActorProfile).toHaveBeenCalledWith(13, 101));
            const created = teamServiceMock.createProfile.mock.calls[0][0] as TeamMemberProfileCreate;
            expect([...created.assignment_modes].sort()).toEqual(pmModes);
        });
    });

    describe('with reusable profiles in the directory', () => {
        const now = Date.parse('2026-07-28T10:05:00Z');
        const routable = { seed_key: null, assignment_modes: ['verification'] as TeamMemberProfile['assignment_modes'] };
        const opsActor = (): AgentActorRosterItem => ({ ...actorFixture(), id: 12, name: 'ops-bot', display_name: 'Ops Bot', role: 'verifier', profile_id: 45 });
        const directory = () => buildDirectory([
            profileFixture({ assignment_modes: ['execution', 'verification'] }),
            profileFixture({ id: 43, display_name: 'Spare Agent', ...routable }),
            profileFixture({ id: 44, seed_key: null, display_name: 'Dana', profile_kind: 'human', assignment_modes: [] }),
            // A person's profile that another agent was linked to is still a person's profile: routing refuses it.
            profileFixture({ id: 45, display_name: 'Ops Desk', profile_kind: 'human', ...routable }),
            profileFixture({ id: 46, display_name: 'Pair Lead', profile_kind: 'hybrid', ...routable }),
            profileFixture({ id: 47, display_name: 'Muted Agent', automation_enabled: false, ...routable }),
            profileFixture({ id: 48, seed_key: null, display_name: 'Builder Only', assignment_modes: ['execution'] }),
        ], [actorFixture(), profilelessActor(), opsActor()], 'loaded', now);
        const renderWithDirectory = (onCreated = vi.fn(), onClose = vi.fn()) => {
            const rows = directory();
            const row = rows.find(entry => entry.key === 'actor-11')!;
            const view = renderWithProviders(<TeamProfileManager row={row} directory={rows} onClose={onClose} onCreated={onCreated} />);
            return { ...view, onCreated, onClose };
        };

        it('offers only profiles that can route work to the agent, never a person, and saves nothing until one is chosen', () => {
            renderWithDirectory();

            const choices = screen.getByRole('group', { name: 'Profile for Review Bot (review-bot) · Reviewer' });
            const radios = within(choices).getAllByRole('radio');
            expect(radios.map(radio => [radio.closest('label')?.textContent,
                document.getElementById(radio.getAttribute('aria-describedby')!)?.textContent])).toEqual([
                ['Frontend Worker', 'Already used by Frontend Worker (frontend-worker) · Worker'],
                ['Pair Lead', 'No agent uses this profile yet'],
                ['Spare Agent', 'No agent uses this profile yet'],
                ['Create a new profile', 'A new agent profile named Review Bot, used by this agent only'],
            ]);
            // Not offered: a person, a person's profile another agent uses, automation off, no mode for a reviewer.
            for (const name of ['Dana', 'Ops Desk', 'Muted Agent', 'Builder Only']) {
                expect(screen.queryByRole('radio', { name })).not.toBeInTheDocument();
            }
            expect(screen.getByRole('radio', { name: 'Frontend Worker' })).toHaveAccessibleDescription('Already used by Frontend Worker (frontend-worker) · Worker');
            expect(radios.every(radio => !(radio as HTMLInputElement).checked)).toBe(true);
            expect(screen.queryByRole('group', { name: 'What will be saved' })).not.toBeInTheDocument();
            expect(screen.getByRole('button', { name: 'Create and link profile' })).toBeDisabled();
        });

        it('names the agent, the shared profile and the agents already using it, then links that profile without creating one', async () => {
            const { user, onCreated } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Frontend Worker/ }));
            const review = screen.getByRole('group', { name: 'What will be saved' });
            expect(within(review).getByText('Review Bot (review-bot) · Reviewer')).toBeVisible();
            expect(within(review).getByText('Frontend Worker')).toBeVisible();
            expect(review).toHaveTextContent(
                'Review Bot (review-bot) · Reviewer will share Frontend Worker with Frontend Worker (frontend-worker) · Worker: its capabilities, capacity and working calendar then count for all of them. Their links stay as they are.',
            );
            expect(review).not.toHaveTextContent('hybrid');
            await user.click(screen.getByRole('button', { name: 'Link profile' }));

            await waitFor(() => expect(onCreated).toHaveBeenCalledWith(42));
            expect(agentServiceMock.linkActorProfile).toHaveBeenCalledTimes(1);
            expect(agentServiceMock.linkActorProfile).toHaveBeenCalledWith(11, 42);
            expect(teamServiceMock.createProfile).not.toHaveBeenCalled();
        });

        it('says when the chosen profile is used by no other agent', async () => {
            const { user } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Spare Agent/ }));
            const review = screen.getByRole('group', { name: 'What will be saved' });
            expect(review).toHaveTextContent('will use the capabilities, capacity and working calendar of Spare Agent. No other agent uses this profile.');
            expect(review).not.toHaveTextContent('nothing else changes');
        });

        it('says that a hybrid profile without an agent shares the capacity and calendar of its person', async () => {
            const { user } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Pair Lead/ }));
            const review = screen.getByRole('group', { name: 'What will be saved' });
            expect(review).toHaveTextContent('will use the capabilities, capacity and working calendar of Pair Lead.');
            expect(review).toHaveTextContent('Pair Lead is a hybrid profile, so Review Bot (review-bot) · Reviewer will share the capacity and working calendar of the person it covers.');
        });

        it('creates a new profile only when that is chosen', async () => {
            const { user, onCreated } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Create a new profile/ }));
            expect(screen.getByRole('group', { name: 'What will be saved' })).toHaveTextContent('Review Bot (new profile)');
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));

            await waitFor(() => expect(onCreated).toHaveBeenCalledWith(101));
            expect(teamServiceMock.createProfile).toHaveBeenCalledTimes(1);
            expect(agentServiceMock.linkActorProfile).toHaveBeenCalledWith(11, 101);
        });

        it('cancels a choice without changing anything', async () => {
            const { user, onCreated } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Frontend Worker/ }));
            await user.click(screen.getByRole('button', { name: 'Clear choice' }));

            expect(screen.queryByRole('group', { name: 'What will be saved' })).not.toBeInTheDocument();
            expect(screen.getByRole('radio', { name: /^Frontend Worker/ })).not.toBeChecked();
            expect(screen.getByRole('button', { name: 'Create and link profile' })).toBeDisabled();
            expect(agentServiceMock.getActorRoster).not.toHaveBeenCalled();
            expect(agentServiceMock.linkActorProfile).not.toHaveBeenCalled();
            expect(onCreated).not.toHaveBeenCalled();
        });

        it('leaves an agent that was linked meanwhile as it is, and creates nothing', async () => {
            agentServiceMock.getActorRoster.mockResolvedValue([actorFixture(), { ...profilelessActor(), profile_id: 77 }]);
            const { user, onCreated } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Create a new profile/ }));
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));

            expect(await screen.findByRole('alert')).toHaveTextContent(
                'Review Bot (review-bot) · Reviewer was linked to another profile in the meantime. Nothing was changed. Close this drawer to see its current profile.',
            );
            expect(teamServiceMock.createProfile).not.toHaveBeenCalled();
            expect(agentServiceMock.linkActorProfile).not.toHaveBeenCalled();
            expect(onCreated).not.toHaveBeenCalled();
        });

        it('links nothing when the agent is no longer in the roster', async () => {
            agentServiceMock.getActorRoster.mockResolvedValue([actorFixture()]);
            const { user } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Frontend Worker/ }));
            await user.click(screen.getByRole('button', { name: 'Link profile' }));

            expect(await screen.findByRole('alert')).toHaveTextContent('is no longer in the roster. Nothing was changed');
            expect(agentServiceMock.linkActorProfile).not.toHaveBeenCalled();
        });

        it('says nothing changed when linking an existing profile is refused, and lets the operator try again', async () => {
            agentServiceMock.linkActorProfile.mockRejectedValueOnce({ response: { status: 400, data: { detail: 'Team member profile not found' } } });
            const { user, onCreated } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Spare Agent/ }));
            await user.click(screen.getByRole('button', { name: 'Link profile' }));
            expect(await screen.findByRole('alert')).toHaveTextContent('The profile could not be linked. Nothing was changed. Team member profile not found');

            await user.click(screen.getByRole('radio', { name: /^Frontend Worker/ }));
            await user.click(screen.getByRole('button', { name: 'Link profile' }));
            await waitFor(() => expect(onCreated).toHaveBeenCalledWith(42));
            expect(teamServiceMock.createProfile).not.toHaveBeenCalled();
        });

        it('after a partial create, keeps the created profile chosen and retries only the link', async () => {
            agentServiceMock.linkActorProfile.mockRejectedValueOnce({ response: { status: 503, data: { detail: 'Try later.' } } });
            const { user, onCreated } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Create a new profile/ }));
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
            expect(await screen.findByRole('alert')).toHaveTextContent('could not be linked');
            expect(screen.getByRole('radio', { name: /^Frontend Worker/ })).toBeDisabled();
            expect(screen.queryByRole('button', { name: 'Clear choice' })).not.toBeInTheDocument();

            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
            await waitFor(() => expect(onCreated).toHaveBeenCalledWith(101));
            expect(teamServiceMock.createProfile).toHaveBeenCalledTimes(1);
            expect(agentServiceMock.linkActorProfile).toHaveBeenNthCalledWith(2, 11, 101);
        });

        it('treats a retry as done when the created profile was in fact linked', async () => {
            agentServiceMock.linkActorProfile.mockRejectedValueOnce({ response: { status: 504, data: { detail: 'Gateway timeout.' } } });
            const { user, onCreated } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Create a new profile/ }));
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
            expect(await screen.findByRole('alert')).toHaveTextContent('could not be linked');

            agentServiceMock.getActorRoster.mockResolvedValue([actorFixture(), { ...profilelessActor(), profile_id: 101 }]);
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
            await waitFor(() => expect(onCreated).toHaveBeenCalledWith(101));
            expect(teamServiceMock.createProfile).toHaveBeenCalledTimes(1);
            expect(agentServiceMock.linkActorProfile).toHaveBeenCalledTimes(1);
        });

        it('after a partial create, says the created profile still exists unlinked when the agent was linked elsewhere or could not be checked', async () => {
            agentServiceMock.linkActorProfile.mockRejectedValueOnce({ response: { status: 503, data: { detail: 'Try later.' } } });
            const { user, onCreated } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Create a new profile/ }));
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
            expect(await screen.findByRole('alert')).toHaveTextContent('could not be linked');

            agentServiceMock.getActorRoster.mockResolvedValueOnce([actorFixture(), { ...profilelessActor(), profile_id: 77 }]);
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
            await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent(
                'was linked to another profile in the meantime. The profile Review Bot created by the earlier attempt still exists and is not linked to this agent. Close this drawer',
            ));
            expect(screen.getByRole('alert')).not.toHaveTextContent('Nothing was changed');

            agentServiceMock.getActorRoster.mockRejectedValueOnce({ response: { status: 503, data: { detail: 'Roster unavailable.' } } });
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
            await waitFor(() => expect(screen.getByRole('alert')).toHaveTextContent(
                'Could not check the agent before linking. The profile Review Bot created by the earlier attempt still exists and is not linked to this agent. Roster unavailable.',
            ));
            expect(teamServiceMock.createProfile).toHaveBeenCalledTimes(1);
            expect(agentServiceMock.linkActorProfile).toHaveBeenCalledTimes(1);
            expect(onCreated).not.toHaveBeenCalled();
        });

        it('asks before Escape or Close drops a picked profile, and closes at once when nothing is picked', async () => {
            const { user, onClose } = renderWithDirectory();

            await user.keyboard('{Escape}');
            expect(onClose).toHaveBeenCalledTimes(1);

            await user.click(screen.getByRole('radio', { name: /^Spare Agent/ }));
            await user.keyboard('{Escape}');
            expect(await screen.findByRole('dialog', { name: 'Unsaved changes' })).toBeVisible();
            await user.click(screen.getByRole('button', { name: 'Keep editing' }));
            expect(screen.getByRole('radio', { name: /^Spare Agent/ })).toBeChecked();

            // The footer Close, after the drawer's own close button.
            await user.click(screen.getAllByRole('button', { name: 'Close' }).at(-1)!);
            expect(await screen.findByRole('dialog', { name: 'Unsaved changes' })).toBeVisible();
            expect(onClose).toHaveBeenCalledTimes(1);
            await user.click(screen.getByRole('button', { name: 'Discard changes' }));
            expect(onClose).toHaveBeenCalledTimes(2);
            expect(agentServiceMock.linkActorProfile).not.toHaveBeenCalled();
        });

        it('asks before closing a drawer whose created profile is not linked yet', async () => {
            agentServiceMock.linkActorProfile.mockRejectedValueOnce({ response: { status: 503, data: { detail: 'Try later.' } } });
            const { user, onClose } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Create a new profile/ }));
            await user.click(screen.getByRole('button', { name: 'Create and link profile' }));
            expect(await screen.findByRole('alert')).toHaveTextContent('could not be linked');

            await user.keyboard('{Escape}');
            expect(await screen.findByRole('dialog', { name: 'Unsaved changes' })).toBeVisible();
            expect(onClose).not.toHaveBeenCalled();
        });

        it('raises no prompt after a successful link', async () => {
            const { user, onCreated, onClose } = renderWithDirectory();

            await user.click(screen.getByRole('radio', { name: /^Spare Agent/ }));
            await user.click(screen.getByRole('button', { name: 'Link profile' }));
            await waitFor(() => expect(onCreated).toHaveBeenCalledWith(43));

            await user.keyboard('{Escape}');
            expect(onClose).toHaveBeenCalledTimes(1);
            expect(screen.queryByRole('dialog', { name: 'Unsaved changes' })).not.toBeInTheDocument();
        });
    });

    describe('an agent that waits for its runtime', () => {
        const waitingSpec: AgentTeamMemberSpec = {
            actor_key: 'codex-worker-1', actor_name: 'workchord-codex-worker-1', display_name: 'Codex Worker 1', role: 'worker',
            scope_preset: 'worker-v1', profile_key: 'worker-profile',
            skill_package: { name: 'workchord-worker', version: '1.8.0', sha256: 'a'.repeat(64) },
            assignment_modes: ['execution'], model_binding_keys: ['sonnet'], default_model_binding_key: 'sonnet',
            runtime_ref: 'runtime://codex/codex-worker-1', credential_ref: 'private-sink/codex-worker-1',
        };
        const waitingStatus = (): AgentTeamMemberStatus => ({
            actor_key: 'codex-worker-1', actor_id: 9, actor_name: waitingSpec.actor_name, display_name: waitingSpec.display_name, role: 'worker',
            desired: true, configured: true, lifecycle_state: 'onboarding', enabled: true, profile_key: 'worker-profile', profile_revision: null,
            binding_revisions: {}, skill_package: waitingSpec.skill_package, package_acknowledged: false, acknowledgement_state: 'missing',
            credential_delivery_state: 'delivered', connection_state: 'unobserved', last_seen_at: null, queued_assignments: 0,
            accepted_assignments: 0, running_runs: 0, runtime_ready: false, availability: 'availability_unknown', blocker_codes: [],
            handoff: {
                schema_version: 'agent-team-runtime-handoff-v1', topology_key: 'team', topology_revision: 8, actor_key: 'codex-worker-1', actor_id: 9,
                role: 'worker', server_url: 'https://workchord.example', required_server_features: [], skill_package: waitingSpec.skill_package,
                profile_key: 'worker-profile', profile_revision: 'r1', model_binding_revisions: {}, supported_assignment_modes: ['execution'],
                startup_instructions: [], credential_ref: 'private-sink/codex-worker-1', runtime_instance_id: 'rti-00000000000000000000000000000002',
            },
        });
        const topology: AgentTeamMaster = {
            schema_version: 'agent-team-master-v1', topology_key: 'team', server_url: 'https://workchord.example', credential_sink_ref: 'private-sink',
            required_server_features: [], controller: { ...waitingSpec, actor_key: 'pm-1', role: 'pm', scope_preset: 'pm-v1' },
            workers: [waitingSpec], verifiers: [], readiness_policy: { minimum_execution_workers: 1, require_independent_verifier_when_assessed: false, maximum_runtime_staleness_seconds: 300 },
        };
        const teamStatus = (members: AgentTeamMemberStatus[]): AgentTeamStatus => ({
            schema_version: 'agent-team-status-v1', topology_key: 'team', topology_revision: 8, manifest_digest: 'a'.repeat(64), topology_state: 'onboarding',
            runtime_ready: false, availability: 'availability_unknown', blocker_codes: [], steps: [], members, pending_action_ids: [], can_mutate: true, next_action: null,
        });

        beforeEach(() => {
            grantTestAdmin();
            agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([waitingStatus()]));
            agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: topology, template: topology });
        });
        afterEach(() => { revokeTestAdmin(); });

        it('shows its credential file, package, snippet and handoff in the drawer after Connect was left', async () => {
            const actor: AgentActorRosterItem = { ...actorFixture(), name: 'workchord-codex-worker-1', display_name: 'Codex Worker 1', profile_id: 77 };
            renderDrawer(rowFor(profileFixture({ id: 77, display_name: 'Codex Worker 1' }), [actor]));

            expect(await screen.findByRole('heading', { name: 'Resume connection: Codex Worker 1 (workchord-codex-worker-1)' })).toBeVisible();
            const filename = `${createHash('sha256').update('private-sink/codex-worker-1').digest('hex').slice(0, 24)}-codex-worker-1.json`;
            await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filename));
            expect(screen.getByText('Skill package to install').nextElementSibling).toHaveTextContent('workchord-worker 1.8.0');
            expect(screen.getByLabelText('Codex configuration')).toHaveTextContent(`"$WORKCHORD_CREDENTIAL_DIR/${filename}"`);
            expect(screen.getByText('Runtime handoff')).toBeVisible();
            expect(screen.getByText('Waiting for the runtime acknowledgement', { selector: '[role="status"]' })).toBeVisible();
            expect(screen.getByRole('button', { name: 'Check connection' })).toBeVisible();
            expect(screen.getByText(/does not start the runtime or any queued work/)).toBeVisible();
        });

        it('names the actor, not its shared profile, in the resume heading', async () => {
            const actor: AgentActorRosterItem = { ...actorFixture(), name: 'workchord-codex-worker-1', display_name: 'Codex Worker 2', profile_id: 77 };
            renderDrawer(rowFor(profileFixture({ id: 77, display_name: 'Backend Implementation Agent' }), [actor]));

            expect(await screen.findByRole('heading', { name: 'Resume connection: Codex Worker 2 (workchord-codex-worker-1)' })).toBeVisible();
        });

        it.each([
            ['stale', 'Acknowledged, runtime not seen recently', "within the team's freshness limit"],
            ['unobserved', 'Acknowledged, runtime not seen yet', 'has not seen the runtime yet'],
        ] as const)('keeps the steps for a current acknowledgement with %s runtime evidence, and names what remains', async (evidence, label, next) => {
            agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([{
                ...waitingStatus(), package_acknowledged: true, acknowledgement_state: 'current', connection_state: evidence,
            }]));
            const actor: AgentActorRosterItem = { ...actorFixture(), name: 'workchord-codex-worker-1', profile_id: 77 };
            renderDrawer(rowFor(profileFixture({ id: 77, display_name: 'Codex Worker 1' }), [actor]));

            expect(await screen.findByRole('heading', { name: /^Resume connection: .*\(workchord-codex-worker-1\)/ })).toBeVisible();
            const state = screen.getByText(label, { selector: '[role="status"]' });
            expect(state.closest('[data-connection-state]')).toHaveTextContent(next);
            expect(screen.queryByText(/Waiting for the runtime acknowledgement/)).not.toBeInTheDocument();
            expect(screen.getByRole('button', { name: 'Check connection' })).toBeVisible();
        });

        it('keeps the check result visible and focused when a check finds the agent connected', async () => {
            const actor: AgentActorRosterItem = { ...actorFixture(), name: 'workchord-codex-worker-1', display_name: 'Codex Worker 1', profile_id: 77 };
            const { user } = renderDrawer(rowFor(profileFixture({ id: 77, display_name: 'Codex Worker 1' }), [actor]));

            expect(await screen.findByRole('heading', { name: 'Resume connection: Codex Worker 1 (workchord-codex-worker-1)' })).toBeVisible();
            agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([{
                ...waitingStatus(), package_acknowledged: true, acknowledgement_state: 'current', connection_state: 'observed',
            }]));
            await user.click(screen.getByRole('button', { name: 'Check connection' }));

            const result = await screen.findByText(/^Checked at .*: connected\.$/, { selector: '[role="status"]' });
            expect(result).toHaveFocus();
            expect(screen.getByRole('heading', { name: 'Resume connection: Codex Worker 1 (workchord-codex-worker-1)' })).toBeVisible();
            expect(screen.queryByRole('button', { name: 'Check connection' })).not.toBeInTheDocument();
        });

        describe('whose runtime identity changed', () => {
            const previous = 'rti-00000000000000000000000000000001';
            const current = 'rti-00000000000000000000000000000002';
            const changedStatus = (): AgentTeamMemberStatus => ({
                ...waitingStatus(), lifecycle_state: 'runtime_ready', package_acknowledged: true, acknowledgement_state: 'current',
                connection_state: 'observed', runtime_ready: true,
                runtime_identity: {
                    state: 'changed', expected_instance_id: current, acknowledged_instance_id: current, previous_instance_id: previous,
                    changed_at: '2026-12-01T10:00:00Z', refused_instance_id: null, refused_at: null,
                },
            });
            const actor = (): AgentActorRosterItem => ({ ...actorFixture(), name: 'workchord-codex-worker-1', display_name: 'Codex Worker 1', profile_id: 77 });
            afterEach(async () => { await i18n.changeLanguage('en'); });

            it('names both identities and settles the change with exactly those', async () => {
                agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([changedStatus()]));
                agentServiceMock.acknowledgeRuntimeIdentityChange.mockImplementation(async () => {
                    agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([{
                        ...changedStatus(), runtime_identity: { ...changedStatus().runtime_identity!, state: 'current', previous_instance_id: null, changed_at: null },
                    }]));
                    return {};
                });
                const { user } = renderDrawer(rowFor(profileFixture({ id: 77, display_name: 'Codex Worker 1' }), [actor()]));

                const remedy = (await screen.findByRole('heading', { name: 'Runtime identity changed' })).closest('section')!;
                expect(remedy).toHaveTextContent(`Earlier instance: ${previous}`);
                expect(remedy).toHaveTextContent(`Instance now: ${current}`);
                expect(remedy).toHaveTextContent('stop that instance before you acknowledge anything');
                await user.click(within(remedy as HTMLElement).getByRole('button', { name: 'Acknowledge the change' }));

                expect(agentServiceMock.acknowledgeRuntimeIdentityChange).toHaveBeenCalledWith(
                    'codex-worker-1', { topologyKey: 'team', previousInstanceId: previous, acknowledgedInstanceId: current },
                    expect.objectContaining({ idempotencyKey: expect.stringMatching(/^identity-change-/) }),
                );
                expect(await screen.findByText(/^Change acknowledged\./, { selector: '[role="status"]' })).toBeVisible();
                await waitFor(() => expect(screen.queryByRole('heading', { name: 'Runtime identity changed' })).not.toBeInTheDocument());
            });

            it('names a new runtime that sent no identity, and says a refusal leaves the change shown', async () => {
                agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([{
                    ...changedStatus(), runtime_identity: { ...changedStatus().runtime_identity!, acknowledged_instance_id: null },
                }]));
                agentServiceMock.acknowledgeRuntimeIdentityChange.mockRejectedValue({
                    response: { status: 409, data: { detail: { code: 'agent_team_runtime_identity_change_mismatch', message: 'The named identities are not the change on record.' } } },
                });
                const { user } = renderDrawer(rowFor(profileFixture({ id: 77, display_name: 'Codex Worker 1' }), [actor()]));

                const remedy = (await screen.findByRole('heading', { name: 'Runtime identity changed' })).closest('section') as HTMLElement;
                expect(remedy).toHaveTextContent('Instance now: a runtime that sent no identity');
                await user.click(within(remedy).getByRole('button', { name: 'Acknowledge the change' }));
                expect(agentServiceMock.acknowledgeRuntimeIdentityChange).toHaveBeenCalledWith(
                    'codex-worker-1', { topologyKey: 'team', previousInstanceId: previous, acknowledgedInstanceId: null }, expect.anything(),
                );
                expect(await within(remedy).findByRole('alert')).toHaveTextContent('The change was not acknowledged');
                expect(screen.getByRole('heading', { name: 'Runtime identity changed' })).toBeVisible();
            });

            it('offers no acknowledgement to a reader who cannot change the team', async () => {
                agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...teamStatus([changedStatus()]), can_mutate: false });
                renderDrawer(rowFor(profileFixture({ id: 77, display_name: 'Codex Worker 1' }), [actor()]));

                const remedy = (await screen.findByRole('heading', { name: 'Runtime identity changed' })).closest('section') as HTMLElement;
                expect(remedy).toHaveTextContent('Only an operator can acknowledge the change.');
                expect(within(remedy).queryByRole('button')).not.toBeInTheDocument();
            });

            it('shows the remedy in Russian', async () => {
                await ensureLanguageResources('ru');
                await i18n.changeLanguage('ru');
                agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([changedStatus()]));
                renderDrawer(rowFor(profileFixture({ id: 77, display_name: 'Codex Worker 1' }), [actor()]));

                const remedy = (await screen.findByRole('heading', { name: 'Идентификатор рантайма изменился' })).closest('section') as HTMLElement;
                expect(remedy).toHaveTextContent(`Прежний экземпляр: ${previous}`);
                expect(remedy).toHaveTextContent(`Текущий экземпляр: ${current}`);
                expect(within(remedy).getByRole('button', { name: 'Подтвердить изменение' })).toBeVisible();
            });
        });

        it('shows an agent whose key delivery was not confirmed with its cause and recovery, without connection steps or a check', async () => {
            // The persisted state the server keeps after an unconfirmed delivery: disabled, delivery uncertain, never acknowledged.
            const blocked = teamStatus([{
                ...waitingStatus(), lifecycle_state: 'disabled', enabled: false, credential_delivery_state: 'uncertain',
                blocker_codes: ['credential_delivery_uncertain', 'role_package_not_acknowledged', 'actor_not_active'],
            }]);
            agentServiceMock.getAgentTeamStatus.mockResolvedValue(blocked);
            const actor: AgentActorRosterItem = { ...actorFixture(), id: 9, name: 'workchord-codex-worker-1', profile_id: 77, enabled: false, lifecycle_state: 'disabled' };
            const row = buildDirectory([profileFixture({ id: 77, display_name: 'Codex Worker 1' })], [actor], 'loaded', Date.parse('2026-07-28T10:05:00Z'), indexTeamStatus(blocked))[0];
            renderDrawer(row);

            const state = await screen.findByText('Key delivery not confirmed');
            expect(state.closest('[data-connection-state]')).toHaveAttribute('data-connection-state', 'delivery_unconfirmed');
            expect(state.closest('[data-connection-state]')).toHaveTextContent('Retrying, waiting or checking the connection again will not change that.');
            expect(state.closest('[data-connection-state]')).toHaveTextContent('In Team → Connect, open Advanced setup');
            await waitFor(() => expect(agentServiceMock.getAgentTeamStatus).toHaveBeenCalled());
            expect(screen.queryByRole('heading', { name: 'Connection steps' })).not.toBeInTheDocument();
            expect(screen.queryByRole('button', { name: 'Check connection' })).not.toBeInTheDocument();
        });

        describe('with several waiting actors on one profile', () => {
            const sibling = (key: string, id: number): { spec: AgentTeamMemberSpec; status: AgentTeamMemberStatus } => ({
                spec: { ...waitingSpec, actor_key: key, actor_name: `workchord-${key}`, display_name: key, credential_ref: `private-sink/${key}` },
                status: {
                    ...waitingStatus(), actor_key: key, actor_id: id, actor_name: `workchord-${key}`, display_name: key,
                    handoff: { ...waitingStatus().handoff!, actor_key: key, actor_id: id, credential_ref: `private-sink/${key}` },
                } as AgentTeamMemberStatus,
            });
            const filenameOf = (key: string) => `${createHash('sha256').update(`private-sink/${key}`).digest('hex').slice(0, 24)}-${key}.json`;
            const actorOf = (key: string, id: number): AgentActorRosterItem => ({ ...actorFixture(), id, name: `workchord-${key}`, display_name: key, profile_id: 77 });
            const setup = (ids: [number, number, number] = [21, 22, 23]) => {
                const members = [sibling('codex-worker-1', ids[0]), sibling('codex-worker-2', ids[1]), sibling('codex-worker-3', ids[2])];
                agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus(members.map(item => item.status)));
                agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: { ...topology, workers: members.map(item => item.spec) }, template: topology });
                return members;
            };
            const rowOfThree = () => rowFor(profileFixture({ id: 77, display_name: 'Workers' }), [actorOf('codex-worker-1', 21), actorOf('codex-worker-2', 22), actorOf('codex-worker-3', 23)]);

            it('offers every waiting actor and opens only the one chosen, with its own credential file', async () => {
                setup();
                const { user } = renderDrawer(rowOfThree());

                const group = await screen.findByRole('group', { name: 'Agents waiting to be connected' });
                const buttons = within(group).getAllByRole('button');
                expect(buttons).toHaveLength(3);
                expect(screen.queryByText('Credential file')).not.toBeInTheDocument();

                await user.click(within(group).getByRole('button', { name: /codex-worker-2/ }));
                await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filenameOf('codex-worker-2')));
                expect(within(group).getByRole('button', { name: /codex-worker-2/ })).toHaveAttribute('aria-pressed', 'true');

                await user.click(within(group).getByRole('button', { name: /codex-worker-3/ }));
                await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filenameOf('codex-worker-3')));
            });

            it('names the chosen actor in the resume heading, and no actor before one is chosen', async () => {
                setup();
                const { user } = renderDrawer(rowOfThree());
                const group = await screen.findByRole('group', { name: 'Agents waiting to be connected' });
                expect(screen.getByRole('heading', { name: 'Resume connection' })).toBeVisible();

                await user.click(within(group).getByRole('button', { name: /codex-worker-2/ }));
                expect(await screen.findByRole('heading', { name: 'Resume connection: codex-worker-2 (workchord-codex-worker-2)' })).toBeVisible();
                await user.click(within(group).getByRole('button', { name: /codex-worker-3/ }));
                expect(await screen.findByRole('heading', { name: 'Resume connection: codex-worker-3 (workchord-codex-worker-3)' })).toBeVisible();
            });

            it('keeps the chosen actor open when a status read reorders or removes its siblings', async () => {
                const members = setup();
                const { user } = renderDrawer(rowOfThree());
                const group = await screen.findByRole('group', { name: 'Agents waiting to be connected' });
                await user.click(within(group).getByRole('button', { name: /codex-worker-3/ }));
                await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filenameOf('codex-worker-3')));

                agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([members[2].status, members[0].status]));
                await user.click(screen.getByRole('button', { name: 'Check connection' }));

                await waitFor(() => expect(within(screen.getByRole('group', { name: 'Agents waiting to be connected' })).getAllByRole('button')).toHaveLength(2));
                expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filenameOf('codex-worker-3'));
            });

            it('matches a waiting actor by its id, not by its name', async () => {
                setup([31, 22, 33]);
                // The first roster actor carries the name of a waiting member but another id; the second matches by id.
                renderDrawer(rowFor(profileFixture({ id: 77 }), [actorOf('codex-worker-1', 21), actorOf('codex-worker-2', 22)]));

                // The positive control: the id match opens its own steps, so the status has been read and applied.
                await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filenameOf('codex-worker-2')));
                expect(screen.queryByRole('group', { name: 'Agents waiting to be connected' })).not.toBeInTheDocument();
                expect(screen.queryByText(filenameOf('codex-worker-1'))).not.toBeInTheDocument();
            });

            it('still offers the other waiting actor after the open one is found connected', async () => {
                const members = setup();
                const { user } = renderDrawer(rowFor(profileFixture({ id: 77 }), [actorOf('codex-worker-1', 21), actorOf('codex-worker-2', 22)]));
                const group = await screen.findByRole('group', { name: 'Agents waiting to be connected' });
                await user.click(within(group).getByRole('button', { name: /codex-worker-1/ }));
                await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filenameOf('codex-worker-1')));

                agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([
                    { ...members[0].status, package_acknowledged: true, acknowledgement_state: 'current', connection_state: 'observed' }, members[1].status,
                ]));
                await user.click(screen.getByRole('button', { name: 'Check connection' }));
                expect(await screen.findByText(/^Checked at .*: connected\.$/, { selector: '[role="status"]' })).toBeVisible();

                const after = screen.getByRole('group', { name: 'Agents waiting to be connected' });
                expect(within(after).getAllByRole('button')).toHaveLength(2);
                await user.click(within(after).getByRole('button', { name: /codex-worker-2/ }));
                await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filenameOf('codex-worker-2')));
            });
        });

        it('shows no connection steps for an agent that is not waiting', async () => {
            agentServiceMock.getAgentTeamStatus.mockResolvedValue(teamStatus([{ ...waitingStatus(), package_acknowledged: true, acknowledgement_state: 'current', connection_state: 'observed' }]));
            const actor: AgentActorRosterItem = { ...actorFixture(), name: 'workchord-codex-worker-1' };
            renderDrawer(rowFor(profileFixture(), [actor]));

            await screen.findByRole('list', { name: 'Model binding' });
            await waitFor(() => expect(agentServiceMock.getAgentTeamStatus).toHaveBeenCalled());
            expect(screen.queryByRole('heading', { name: /^Resume connection/ })).not.toBeInTheDocument();
        });
    });
});

describe('merging a duplicate profile from the drawer', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        planningMock.readInitial.mockImplementation(async (_kind: string, id: number) => ({
            resource_id: id, resource: profileFixture({ id }), expected_revisions: { 1: 7 }, complete: true,
        }));
        teamServiceMock.getProfiles.mockResolvedValue([profileFixture(), profileFixture({ id: 43, display_name: 'Frontend Worker (Sonnet)', seed_key: null })]);
    });
    afterEach(() => { revokeTestAdmin(); });

    it('opens the merge for this profile and reports the merge once applied', async () => {
        grantTestAdmin();
        const preview = {
            survivor_profile_id: 42, survivor_name: 'Frontend Worker', source_profile_id: 43, source_name: 'Frontend Worker (Sonnet)',
            can_apply: true, conflicts: [], rows: [], actors: [], tasks: [], tasks_total: 0, tasks_truncated: false,
            owned_project_ids: [], owned_initiative_ids: [], absences: 0, skills_added: [], skills_kept_on_merged_profile: [],
            assignment_modes_added: [], models_after: [], models_added: [], seed_key_moves: null, merged_profiles_repointed: [],
            expected_revisions: {}, preview_digest: 'b'.repeat(64),
        };
        teamServiceMock.getProfileMergePreview.mockResolvedValue(preview);
        teamServiceMock.mergeProfile.mockResolvedValue({ survivor: profileFixture(), merged_profile_id: 43, audit_id: 1, preview });
        const { user } = renderDrawer(rowFor(profileFixture()));

        await user.click(await screen.findByRole('button', { name: 'Merge a duplicate into this profile' }));
        const dialog = await screen.findByRole('dialog', { name: 'Merge a duplicate into Frontend Worker' });
        await user.selectOptions(within(dialog).getByLabelText('Duplicate profile'), '43');
        await within(dialog).findByRole('region', { name: 'Merge preview' });
        expect(teamServiceMock.getProfileMergePreview).toHaveBeenCalledWith(42, 43);
        await user.type(within(dialog).getByLabelText(/Reason/), 'Same agent');
        await user.click(within(dialog).getByRole('button', { name: 'Merge profiles' }));

        expect(await screen.findByText('Frontend Worker (Sonnet) was merged into this profile.')).toBeVisible();
        expect(screen.queryByRole('dialog', { name: 'Merge a duplicate into Frontend Worker' })).not.toBeInTheDocument();
        expect(teamServiceMock.mergeProfile).toHaveBeenCalledWith(42, preview, 'Same agent');
    });

    it('says only an operator can merge when the admin view is off', async () => {
        revokeTestAdmin();
        renderDrawer(rowFor(profileFixture()));

        expect(await screen.findByText('Only a workspace operator can merge profiles.')).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Merge a duplicate into this profile' })).not.toBeInTheDocument();
        expect(teamServiceMock.getProfiles).not.toHaveBeenCalled();
    });
});

import { act, screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { AgentActorRosterItem, AgentModelBinding, AgentTeamMemberStatus, AgentTeamStatus } from '../types/agent';
import type { TeamMemberProfile, TeamMemberProfileSkill } from '../types/team';
import { grantTestAdmin, revokeTestAdmin, testAdminIdentity } from '../test/adminSession';
import { localIdentity, memberIdentity } from '../test/identityFixtures';
import { identityService } from '../features/identity/identityService';
import { clearAgentApiKey, setAgentApiKey } from '../utils/agentAccess';
import { CONTACT_WINDOW_MS } from '../components/team/directoryModel';
import { expectPageChrome } from '../test/pageChrome';
import { renderWithProviders } from '../test/renderWithProviders';
import TeamPage from './TeamPage';
import i18n, { ensureLanguageResources } from '../i18n/i18n';

const services = vi.hoisted(() => ({
    team: { previewCleanup: vi.fn(), cleanDirectory: vi.fn(), getProfiles: vi.fn(), previewAgentDeletion: vi.fn() },
    agent: { getActorRoster: vi.fn(), getAgentTeamStatus: vi.fn(), getAgentTeamStartingPoints: vi.fn(), getAgentTeamSetupTargets: vi.fn(),
        getModelCatalog: vi.fn(), getModelBindings: vi.fn(), getModelCards: vi.fn(), getProfilePresets: vi.fn(),
        previewWaitingAgentRemoval: vi.fn(), removeWaitingAgent: vi.fn(), renameAgentTeam: vi.fn() },
    planning: { readInitial: vi.fn() },
}));
vi.mock('../services/teamService', () => ({ teamService: services.team }));
vi.mock('../services/agentService', () => ({ agentService: services.agent }));
vi.mock('../services/planningInputService', () => ({ planningInputService: services.planning }));

const skill = (id: number, name: string, level = 3, weak = false): TeamMemberProfileSkill => ({
    id, profile_id: 1, skill_key: name.toLowerCase(), skill_name: name, category: null, level, interest: 3,
    is_weakness: weak, keywords_json: [], notes: null, created_at: '', updated_at: '',
});

const profile = (overrides: Partial<TeamMemberProfile>): TeamMemberProfile => ({
    id: 1, seed_key: null, display_name: 'Ada Lovelace', email: null, headline: null, summary: null, notes: null,
    automation_enabled: true, profile_kind: 'human', assignment_modes: [], skills: [], created_at: '', updated_at: '',
    ...overrides,
});

const binding: AgentModelBinding = {
    id: 5, actor_id: 9, model_catalog_id: 3, is_default: true, enabled: true, tool_tags: [], data_policy_tags: [],
    revision: 1, model_catalog_key: 'sonnet', selectable: true, live_assignment_count: 0, historical_assignment_count: 0,
    run_reference_count: 0, created_at: '', updated_at: '',
    model_catalog: {
        id: 3, key: 'sonnet', provider: 'anthropic', configured_model_alias: 'claude-sonnet-5-5', reasoning_tier: 3,
        context_tier: 'large', modality_tags: [], cost_tier: 'medium', latency_tier: 'balanced', local_first: false, effort: 'unknown', enabled: true, revision: 1,
        last_verified_at: null, created_at: '', updated_at: '',
    },
};

const recently = () => new Date(Date.now() - 60_000).toISOString();

const actor = (overrides: Partial<AgentActorRosterItem>): AgentActorRosterItem => ({
    id: 9, name: 'builder', display_name: 'Builder', scopes: [], enabled: true, role: 'worker', profile_id: 2,
    work_policy: 'default', max_parallel_work: 1, queue_revision: 1, created_at: '', last_seen_at: recently(),
    actor_revision: 1, profile_revision: null, profile: null, eligible_model_bindings: [binding],
    queued_assignments: 0, accepted_assignments: 0, running_runs: 0,
    ...overrides,
});

const PEOPLE = [
    profile({ id: 1, display_name: 'Ada Lovelace', assignment_modes: ['verification'], skills: [skill(1, 'Cryptography', 5), skill(2, 'Frontend', 4), skill(3, 'Design', 3), skill(4, 'Testing', 2), skill(5, 'Docs', 1, true)] }),
    profile({ id: 2, display_name: 'Builder', profile_kind: 'agent', assignment_modes: ['execution'], skills: [skill(6, 'React', 4)] }),
    profile({ id: 3, display_name: 'Idle Agent', profile_kind: 'agent' }),
];

// Where the team status cannot be read, an agent shows its last contact, never Connected.
const RECENT = 'Seen in the last 15 min';
const NOT_RECENT = 'Not seen in the last 15 min';
const NEVER = 'Never seen';

const memberStatus = (overrides: Partial<AgentTeamMemberStatus>): AgentTeamMemberStatus => ({
    actor_key: 'builder', actor_id: 9, actor_name: 'builder', display_name: 'Builder', role: 'worker',
    desired: true, configured: true, lifecycle_state: 'runtime_ready', enabled: true, profile_key: 'worker-profile', profile_revision: null,
    binding_revisions: {}, skill_package: { name: 'workchord-worker', version: '1.8.0', sha256: 'a'.repeat(64) },
    package_acknowledged: true, acknowledgement_state: 'current', credential_delivery_state: 'delivered', connection_state: 'observed',
    last_seen_at: null, queued_assignments: 0, accepted_assignments: 0, running_runs: 0, runtime_ready: true,
    availability: 'availability_unknown', blocker_codes: [], handoff: null,
    ...overrides,
});
const teamStatus = (members: AgentTeamMemberStatus[]): AgentTeamStatus => ({
    schema_version: 'agent-team-status-v1', topology_key: 'team', topology_revision: 3, manifest_digest: 'a'.repeat(64), topology_state: 'onboarding',
    runtime_ready: false, availability: 'availability_unknown', blocker_codes: [], steps: [], members, pending_action_ids: [], can_mutate: false, next_action: null,
});

const rowFor = (name: string) => screen.getByRole('button', { name: `Open ${name}` }).closest('tr') as HTMLElement;

/** Locked is a trusted-local browser not yet confirmed with a server code; a granted test admin is the confirmed one. */
const renderTeam = (entry = '/team', refreshIdentity?: () => void) => renderWithProviders(<TeamPage />, {
    initialEntries: [entry], identity: () => testAdminIdentity() ?? localIdentity(), refreshIdentity,
});

describe('Team page', () => {
    beforeEach(() => {
        vi.clearAllMocks();
        services.team.getProfiles.mockResolvedValue(PEOPLE);
        services.agent.getActorRoster.mockResolvedValue([actor({}), actor({ id: 10, name: 'idle', display_name: 'Idle Agent', profile_id: 3, last_seen_at: null, eligible_model_bindings: [] })]);
        services.agent.getAgentTeamStatus.mockRejectedValue({ response: { status: 409, data: { detail: 'No topology' } } });
        services.agent.getAgentTeamSetupTargets.mockResolvedValue([]);
        services.planning.readInitial.mockImplementation(async (_kind: string, id: number) => ({
            resource_id: id, resource: PEOPLE.find(item => item.id === id), expected_revisions: { 1: 1 }, complete: true,
        }));
    });
    afterEach(() => { revokeTestAdmin(); clearAgentApiKey(); vi.useRealTimers(); });

    it('offers card management alongside comparison from Models and directly on the Model cards tab', async () => {
        grantTestAdmin();
        services.agent.getModelCatalog.mockResolvedValue([]);
        services.agent.getModelBindings.mockResolvedValue([binding]);
        services.agent.getModelCards.mockResolvedValue([{
            key: 'example', name: 'Example', provider: 'Test', state: 'active', revision: 1,
            catalog_keys: ['sonnet'], benchmarks: [], modalities: [], domain_strengths: [], pricing: null, context_window: null,
        }]);
        const { user } = renderTeam('/team?tab=models&fromTask=41');
        await user.click(screen.getByRole('button', { name: 'Manage model cards' }));
        expect(screen.getByRole('tab', { name: 'Model cards' })).toHaveAttribute('aria-selected', 'true');
        expect(await screen.findByRole('button', { name: 'Retire Example' })).toBeVisible();
        expect(await screen.findByRole('link', { name: 'Builder' })).toHaveAttribute('href', '/team?fromTask=41&actorId=9');
        expect(screen.getAllByRole('listitem', { name: 'Example' })).toHaveLength(1);
        await user.click(screen.getByRole('link', { name: 'Example' }));
        expect(screen.getByRole('button', { name: 'Retire Example' })).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Import model cards' }));
        expect(screen.getByRole('dialog', { name: 'Import model cards' })).toBeVisible();
    });

    it('resolves a copied actor link within a shared profile and preserves the task origin', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([actor({ id: 8, eligible_model_bindings: [] }), actor({})]);
        renderTeam('/team?actorId=9&project=3&iteration=7&fromTask=41');
        const link = await screen.findByRole('link', { name: /claude-sonnet/ });
        expect(link).toHaveAttribute('href', '/team?project=3&iteration=7&fromTask=41&tab=models&bindingId=5');
        expect(screen.getByText('Return to task').closest('a')).toHaveAttribute('href', '/tasks?task=41&project=3&iteration=7');
    });

    it('keeps an unresolved actor selection out of the editor', async () => {
        grantTestAdmin();
        renderTeam('/team?actorId=900');
        expect(await screen.findByText('This record is unavailable.')).toBeVisible();
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    });

    it('opens a historical actor link while the directory hides disabled agents', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([actor({ id: 20, display_name: 'Old worker', profile_id: null, enabled: false, lifecycle_state: 'disabled' })]);
        renderTeam('/team?actorId=20');
        expect(await screen.findByRole('dialog', { name: /Old worker/ })).toBeVisible();
        expect(screen.queryByRole('button', { name: /^Open Old worker/ })).not.toBeInTheDocument();
    });

    it('refreshes the directory when a deletion preview is missing', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([actor({
            id: 20, name: 'Retired worker', display_name: 'Retired worker', profile_id: null,
            enabled: false, lifecycle_state: 'disabled',
        })]);
        services.team.previewAgentDeletion.mockRejectedValueOnce({ response: { status: 404 } });
        const { user } = renderTeam();
        await screen.findByRole('button', { name: 'Clean up team' });
        await user.click(screen.getByRole('checkbox', { name: /Show disabled agents/ }));
        await user.click(await screen.findByRole('button', { name: 'Clean up agent Retired worker' }));
        const dialog = await screen.findByRole('dialog');
        expect(await within(dialog).findByText(/This agent is no longer available/)).toBeVisible();
        services.agent.getActorRoster.mockResolvedValue([]);
        await user.click(within(dialog).getByRole('button', { name: 'Refresh directory' }));
        await waitFor(() => expect(screen.queryByRole('button', { name: 'Clean up agent Retired worker' })).not.toBeInTheDocument());
        expect(services.team.previewAgentDeletion).toHaveBeenCalledTimes(1);
    });

    it('reviews cleanup before applying it and keeps disabled identities available in history', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([actor({ id: 20, display_name: 'Old worker', profile_id: null, enabled: false, lifecycle_state: 'disabled' })]);
        const plan = { revision: 'a'.repeat(64), people: 1, profiles: 2, agents: 0, assignments: 0, runs: 0 };
        services.team.previewCleanup.mockResolvedValue(plan);
        services.team.cleanDirectory.mockResolvedValue(plan);
        const { user } = renderTeam();
        const open = await screen.findByRole('button', { name: 'Clean up team' });
        expect(screen.queryByRole('button', { name: /^Open Old worker/ })).toBeNull();
        await user.click(screen.getByRole('checkbox', { name: /Show disabled agents/ }));
        expect(screen.getByRole('button', { name: /^Open Old worker/ })).toBeInTheDocument();
        await user.click(open);
        const dialog = await screen.findByRole('dialog');
        await within(dialog).findByText(/profiles to remove: 2/);
        await user.click(within(dialog).getByRole('button', { name: 'Cancel' }));
        expect(services.team.cleanDirectory).not.toHaveBeenCalled();
        await user.click(open);
        await user.click(await screen.findByRole('button', { name: 'Remove members' }));
        expect(services.team.cleanDirectory.mock.calls[0][0]).toBe(plan.revision);
    });

    it('lists people and agents in one table with the model and connection state of each agent', async () => {
        grantTestAdmin();
        renderTeam();

        await screen.findByRole('button', { name: 'Open Ada Lovelace' });
        expect(screen.getAllByRole('table')).toHaveLength(1);
        expect(screen.getAllByTestId('team-row')).toHaveLength(3);
        expect(screen.getAllByRole('columnheader').map(header => header.textContent))
            .toEqual(['Name', 'Kind', 'Role', 'Capabilities', 'Model', 'Connection']);

        const person = within(rowFor('Ada Lovelace'));
        expect(person.getByText('Person')).toBeVisible();
        // A person holds no configured role; the profile only allows review work.
        expect(person.queryByTestId('configured-roles')).not.toBeInTheDocument();
        expect(person.getByTestId('allowed-roles')).toHaveTextContent('Allowed by profile: Can review work');
        expect(person.queryByText(RECENT)).not.toBeInTheDocument();

        await waitFor(() => expect(within(rowFor('Builder')).getByText(RECENT)).toBeVisible());
        const builder = within(rowFor('Builder'));
        expect(builder.getByText('Agent')).toBeVisible();
        expect(builder.getByText('Worker')).toBeVisible();
        expect(builder.getByText('claude-sonnet-5-5')).toBeVisible();

        const idle = within(rowFor('Idle Agent'));
        expect(idle.getByText(NEVER)).toBeVisible();
        expect(idle.getByText('No model')).toBeVisible();
    });

    it('counts the agents that have no project role and names the Settings, Access step', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([
            actor({ project_access: false }),
            actor({ id: 10, name: 'idle', display_name: 'Idle Agent', profile_id: 3, project_access: false }),
            actor({ id: 11, name: 'member', display_name: 'Member Agent', profile_id: null, project_access: true }),
            actor({ id: 12, name: 'old', display_name: 'Old Agent', profile_id: null, enabled: false, lifecycle_state: 'disabled', project_access: false }),
        ]);
        const { user } = renderTeam('/team?project=7&iteration=2');
        const banner = await screen.findByTestId('no-project-role-banner');
        expect(screen.getByRole('heading', { name: 'Workspace members' })).toBeVisible();
        expect(screen.getByText('This directory covers all projects and iterations.')).toBeVisible();
        expect(banner).toHaveTextContent('2 agents have no project access');
        expect(banner).not.toHaveTextContent('PUT /api/');
        const toggle = within(banner).getByRole('button', { name: 'View agents', expanded: false });
        expect(within(banner).queryByRole('list')).toBeNull();
        toggle.focus();
        await user.keyboard('{Enter}');
        expect(toggle).toHaveAttribute('aria-expanded', 'true');
        expect(within(banner).getAllByRole('listitem').map(item => item.textContent)).toEqual([
            'Builder (builder) · Worker', 'Idle Agent (idle) · Worker',
        ]);
        await user.keyboard(' ');
        expect(toggle).toHaveAttribute('aria-expanded', 'false');
        expect(within(banner).getByRole('link', { name: 'Open Settings → Access' })).toHaveAttribute('href', '/settings?tab=access');
    });

    it('shows no project role banner when every agent holds a role', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([actor({ project_access: true }), actor({ id: 10, name: 'idle', display_name: 'Idle Agent', profile_id: 3 })]);
        renderTeam();

        await waitFor(() => expect(within(rowFor('Builder')).getByText(RECENT)).toBeVisible());
        expect(screen.queryByTestId('no-project-role-banner')).not.toBeInTheDocument();
    });

    it('shows the bound default model of an agent waiting to be connected from the roster alone, in the row and the drawer', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([actor({
            id: 10, name: 'idle', display_name: 'Idle Agent', profile_id: 3, enabled: false, lifecycle_state: 'onboarding', last_seen_at: null,
            eligible_model_bindings: [{ ...binding, actor_id: 10 }],
        })]);
        const { user } = renderTeam();

        await screen.findByRole('button', { name: 'Open Idle Agent' });
        await waitFor(() => expect(within(rowFor('Idle Agent')).getByText('claude-sonnet-5-5')).toBeVisible());
        expect(within(rowFor('Idle Agent')).queryByText('No model')).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Open Idle Agent' }));
        const drawer = within(await screen.findByRole('dialog', { name: 'Idle Agent' }));
        expect(drawer.getAllByText('claude-sonnet-5-5').length).toBeGreaterThan(0);
        expect(drawer.queryByText('No model')).not.toBeInTheDocument();
        // Members reads the model from the roster; it does not read the bindings list the Models tab uses.
        expect(services.agent.getModelBindings).not.toHaveBeenCalled();
    });

    it('shows an agent waiting to be connected as waiting, not disabled, to a reader with only an agent key', async () => {
        setAgentApiKey('admin-scoped-agent-key');
        services.agent.getActorRoster.mockResolvedValue([
            actor({}),
            actor({
                id: 10, name: 'idle', display_name: 'Idle Agent', profile_id: 3, enabled: false, lifecycle_state: 'onboarding', last_seen_at: null,
                eligible_model_bindings: [{ ...binding, actor_id: 10 }],
            }),
        ]);
        renderTeam();

        await screen.findByRole('button', { name: 'Open Idle Agent' });
        const idle = within(rowFor('Idle Agent'));
        await waitFor(() => expect(idle.getByText('Waiting to be connected')).toBeVisible());
        expect(idle.queryByText('Disabled')).not.toBeInTheDocument();
        expect(idle.getByText('claude-sonnet-5-5')).toBeVisible();
        // Without the admin key the team status is not read; the roster alone tells waiting from disabled.
        expect(services.agent.getAgentTeamStatus).not.toHaveBeenCalled();
        expect(services.agent.getModelBindings).not.toHaveBeenCalled();
    });

    it('names a model by its recorded effort in the translated label, in the row and the drawer', async () => {
        grantTestAdmin();
        const xhighBinding: AgentModelBinding = {
            ...binding, model_catalog: { ...binding.model_catalog!, effort: 'xhigh' },
        };
        services.agent.getActorRoster.mockResolvedValue([actor({ eligible_model_bindings: [xhighBinding] })]);
        const { user } = renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        await waitFor(() => expect(within(rowFor('Builder')).getByText('claude-sonnet-5-5 (Extra high)')).toBeVisible());
        await user.click(screen.getByRole('button', { name: 'Open Builder' }));
        const drawer = within(await screen.findByRole('dialog', { name: 'Builder' }));
        expect(drawer.getAllByText('claude-sonnet-5-5 (Extra high)').length).toBeGreaterThan(0);
        expect(screen.queryByText(/\(xhigh\)/)).not.toBeInTheDocument();
    });

    it('keeps every agent of a shared profile on its row and shows each one in the drawer', async () => {
        grantTestAdmin();
        const opusBinding: AgentModelBinding = {
            ...binding, id: 6, actor_id: 12, model_catalog_key: 'opus',
            model_catalog: { ...binding.model_catalog!, id: 4, key: 'opus', configured_model_alias: 'claude-opus-5-5' },
        };
        services.agent.getActorRoster.mockResolvedValue([
            actor({}),
            actor({ id: 12, name: 'builder-review', display_name: 'Builder Review', role: 'verifier', profile_id: 2, last_seen_at: null, eligible_model_bindings: [opusBinding] }),
        ]);
        const { user } = renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        await waitFor(() => expect(within(rowFor('Builder')).getAllByTestId('actor-connection')).toHaveLength(2));
        expect(screen.getAllByTestId('team-row')).toHaveLength(3);
        const row = within(rowFor('Builder'));
        expect(row.getByTestId('configured-roles').textContent).toBe('WorkerReviewer');
        expect(row.getAllByTestId('actor-model').map(item => item.textContent)).toEqual(['Worker · claude-sonnet-5-5', 'Reviewer · claude-opus-5-5']);
        expect(row.getAllByTestId('actor-connection').map(item => item.textContent)).toEqual(['WorkerSeen in the last 15 min', 'ReviewerNever seen']);

        await user.click(screen.getByRole('button', { name: 'Open Builder' }));
        const drawer = within(await screen.findByRole('dialog', { name: 'Builder' }));
        const worker = within(drawer.getByRole('group', { name: 'Builder (builder) · Worker' }));
        expect(worker.getByText(RECENT)).toBeVisible();
        expect(worker.getByRole('list', { name: 'Model binding' })).toHaveTextContent('claude-sonnet-5-5');
        const reviewer = within(drawer.getByRole('group', { name: 'Builder Review (builder-review) · Reviewer' }));
        expect(reviewer.getByText(NEVER)).toBeVisible();
        expect(reviewer.getByRole('list', { name: 'Model binding' })).toHaveTextContent('claude-opus-5-5');
    });

    it('shows at most three capability chips and counts the rest', async () => {
        renderTeam();
        await screen.findByRole('button', { name: 'Open Ada Lovelace' });

        const row = within(rowFor('Ada Lovelace'));
        expect(row.getAllByTestId('capability-chip').map(chip => chip.textContent)).toEqual(['Cryptography', 'Frontend', 'Design']);
        expect(row.getByText('+2 more')).toBeVisible();
    });

    it('explains the partial roster while locked, unlocks in place and then drops the note', async () => {
        const confirm = vi.spyOn(identityService, 'confirmLocalAdmin').mockResolvedValue({ local_admin_confirmed: true, elevated_until: null, csrf_token: 'fresh' });
        // The server's answer is read again after the code is accepted; the view follows it.
        const refresh = () => { grantTestAdmin(); view.rerender(<TeamPage />); };
        const view = renderTeam('/team', refresh);
        const { user } = view;

        await screen.findByRole('button', { name: 'Open Builder' });
        const note = screen.getByRole('heading', { name: 'Hidden: Agent models and connection states' });
        expect(note).toBeVisible();
        expect(screen.getByText(/Those columns show Unknown until then/)).toBeVisible();
        const unlock = screen.getByRole('button', { name: 'Unlock admin view' });
        await user.click(unlock);
        expect(unlock).toHaveAttribute('aria-expanded', 'true');
        expect(screen.queryByLabelText(/Admin key/i)).not.toBeInTheDocument();
        expect(screen.getByRole('tab', { name: 'Members' })).toHaveAttribute('aria-selected', 'true');

        await user.type(screen.getByLabelText('Admin code'), 'GOODCODE1');
        await user.click(screen.getByRole('button', { name: 'Confirm' }));
        expect(confirm).toHaveBeenCalledWith('GOODCODE1');
        // The note that held focus goes away, so focus returns to the tab and the result is announced.
        expect(await screen.findByText('Admin view is on.')).toBeVisible();
        expect(screen.getByRole('tab', { name: 'Members' })).toHaveFocus();
        await waitFor(() => expect(services.agent.getActorRoster).toHaveBeenCalled());
        await waitFor(() => expect(screen.queryByRole('heading', { name: 'Hidden: Agent models and connection states' })).not.toBeInTheDocument());
        await waitFor(() => expect(within(rowFor('Idle Agent')).queryByText('Unknown')).not.toBeInTheDocument());
    });

    it('tells a reader whose agent key is refused to remove it instead of offering a dead-end unlock', async () => {
        setAgentApiKey('reader-key');
        services.agent.getActorRoster.mockRejectedValue({ response: { status: 403, data: { detail: 'Forbidden' } } });
        renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        expect(await screen.findByText(/uses an agent key that cannot read them/)).toBeVisible();
        expect(screen.getByRole('link', { name: 'Open Settings → Access' })).toHaveAttribute('href', '/settings?tab=access');
        expect(screen.queryByRole('button', { name: 'Unlock admin view' })).not.toBeInTheDocument();
        clearAgentApiKey();
    });

    it('reveals the hidden capability names from the counter by keyboard and touch, not only on hover', async () => {
        const { user } = renderTeam();
        await screen.findByRole('button', { name: 'Open Ada Lovelace' });

        const row = within(rowFor('Ada Lovelace'));
        const summary = row.getByText('+2 more');
        expect(summary.tagName).toBe('SUMMARY');
        expect(summary).toHaveTextContent('+2 more Hidden capabilities: Testing, Docs');
        expect(summary.className).toContain('min-h-6');
        expect(summary.closest('details')).not.toHaveAttribute('open');
        summary.focus();
        expect(summary).toHaveFocus();
        await user.click(summary);

        expect(summary.closest('details')).toHaveAttribute('open');
        expect(row.getByTestId('capability-overflow')).toHaveTextContent('Testing');
        expect(row.getByTestId('capability-overflow')).toHaveTextContent('Docs');
    });

    it('stays readable without the admin key and shows Unknown, never 0 or an error', async () => {
        renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        expect(services.agent.getActorRoster).not.toHaveBeenCalled();
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
        for (const name of ['Builder', 'Idle Agent']) {
            const row = within(rowFor(name));
            expect(row.getAllByText('Unknown')).toHaveLength(3);
            expect(row.queryByText(/^0$/)).not.toBeInTheDocument();
            expect(row.queryByText(NEVER)).not.toBeInTheDocument();
        }
        expect(screen.getByText(/actors without a profile/)).toBeVisible();
        // People are still listed and readable.
        expect(within(rowFor('Ada Lovelace')).getByText('Person')).toBeVisible();
    });

    it('shows Unknown rather than an error when the roster refuses the request', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockRejectedValue({ response: { status: 401, data: { detail: 'Invalid' } } });
        renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        await waitFor(() => expect(services.agent.getActorRoster).toHaveBeenCalled());
        await waitFor(() => expect(within(rowFor('Builder')).getAllByText('Unknown')).toHaveLength(3));
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    });

    it('shows Unknown for every agent, row and drawer, when a refresh fails after the roster was read', async () => {
        grantTestAdmin();
        const opusBinding: AgentModelBinding = {
            ...binding, id: 6, actor_id: 12, model_catalog_key: 'opus',
            model_catalog: { ...binding.model_catalog!, id: 4, key: 'opus', configured_model_alias: 'claude-opus-5-5' },
        };
        services.agent.getActorRoster.mockResolvedValue([
            actor({}),
            actor({ id: 12, name: 'builder-review', display_name: 'Builder Review', role: 'verifier', profile_id: 2, last_seen_at: null, eligible_model_bindings: [opusBinding] }),
            actor({ id: 10, name: 'idle', display_name: 'Idle Agent', profile_id: 3, eligible_model_bindings: [] }),
        ]);
        const { user, queryClient } = renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        await waitFor(() => expect(within(rowFor('Builder')).getAllByTestId('actor-connection')).toHaveLength(2));
        expect(within(rowFor('Idle Agent')).getByText(RECENT)).toBeVisible();

        // The roster stays cached; only the refresh fails.
        services.agent.getActorRoster.mockRejectedValue({ response: { status: 503, data: { detail: 'Unavailable' } } });
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['agent-actor-roster'] }); });
        expect(queryClient.getQueryState(['agent-actor-roster', true, 'directory'])?.status).toBe('error');
        expect(queryClient.getQueryData(['agent-actor-roster', true, 'directory'])).toHaveLength(3);

        await waitFor(() => expect(within(rowFor('Builder')).queryByText(RECENT)).not.toBeInTheDocument());
        // Both agents now read Unknown, so each cell says it once for the two of them.
        const shared = within(rowFor('Builder'));
        expect(shared.queryByTestId('actor-model')).not.toBeInTheDocument();
        expect(shared.getByTestId('shared-model')).toHaveTextContent(/^Unknown ×2/);
        expect(shared.getByTestId('shared-connection')).toHaveTextContent(/^Unknown ×2/);
        const single = within(rowFor('Idle Agent'));
        expect(single.getAllByText('Unknown')).toHaveLength(3);
        expect(single.queryByText(RECENT)).not.toBeInTheDocument();
        expect(single.queryByText('No model')).not.toBeInTheDocument();
        for (const text of [RECENT, NEVER, 'claude-sonnet-5-5', 'claude-opus-5-5']) {
            expect(screen.queryByText(text)).not.toBeInTheDocument();
        }
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
        expect(screen.getByText(/actors without a profile/)).toBeVisible();

        await user.click(screen.getByRole('button', { name: 'Open Builder' }));
        const drawer = within(await screen.findByRole('dialog', { name: 'Builder' }));
        const agent = within(drawer.getByRole('region', { name: 'Model binding' }));
        expect(agent.getAllByText('Unknown')).toHaveLength(2);
        for (const text of [RECENT, NEVER, 'claude-sonnet-5-5', 'claude-opus-5-5', 'Last seen']) {
            expect(agent.queryByText(text)).not.toBeInTheDocument();
        }
        expect(agent.queryByRole('list', { name: 'Model binding' })).not.toBeInTheDocument();
    });

    it('passes the page chrome check, holds no iteration capacity table, and says where capacity is set', async () => {
        const { container } = renderTeam();
        await screen.findByRole('button', { name: 'Open Ada Lovelace' });

        expectPageChrome(container, { status: 'migrated' });
        expect(screen.getByRole('heading', { level: 1, name: 'Team' })).toBeVisible();
        expect(screen.getByText('Capacity is set per iteration in Plan.')).toBeVisible();
        expect(screen.queryByRole('table', { name: 'Iteration capacity' })).not.toBeInTheDocument();
        expect(screen.queryByText('Iteration capacity')).not.toBeInTheDocument();
        expect(screen.queryByText('Capability profiles')).not.toBeInTheDocument();
        expect(screen.queryByRole('note')).not.toBeInTheDocument();
        const header = within(screen.getByTestId('page-header'));
        expect(header.getByRole('button', { name: 'Add person or agent' })).toHaveClass('btn-primary');
        expect(header.getByRole('button', { name: 'Connect an agent' })).not.toHaveClass('btn-primary');
    });

    it('opens the agent connection steps from the header and the model catalog from its tab', async () => {
        const { user } = renderTeam();
        await screen.findByRole('button', { name: 'Open Ada Lovelace' });
        expect(screen.getAllByRole('tab').map(tab => tab.textContent)).toEqual(['Members', 'Teams', 'Models', 'Model cards', 'Quotas', 'Connect']);
        expect(screen.getByRole('tab', { name: 'Members' })).toHaveAttribute('aria-selected', 'true');

        await user.click(screen.getByRole('button', { name: 'Connect an agent' }));
        expect(screen.getByRole('tab', { name: 'Connect' })).toHaveAttribute('aria-selected', 'true');
        const connect = within(screen.getByRole('tabpanel'));
        expect(connect.getByRole('heading', { level: 2, name: 'Connect an agent' })).toBeVisible();
        expect(connect.getByRole('heading', { name: 'Hidden: Connecting an agent' })).toBeVisible();
        expect(connect.getByText(/The steps for connecting an agent and editing its runtime/)).toBeVisible();
        expect(connect.getByText('Manage team manifest')).toBeVisible();
        expect(screen.getByRole('tabpanel')).not.toHaveTextContent('not on this page yet');
        expect(screen.queryByRole('table')).not.toBeInTheDocument();
        // The steps carry their own next action, so the header offers no competing actions here.
        expect(within(screen.getByTestId('page-header')).queryByRole('button', { name: 'Add person or agent' })).not.toBeInTheDocument();
        expect(within(screen.getByTestId('page-header')).queryByRole('button', { name: 'Connect an agent' })).not.toBeInTheDocument();

        // The one-time code is asked for in place by the shared unlock control.
        const unlock = connect.getByRole('button', { name: 'Unlock admin view' });
        await user.click(unlock);
        expect(unlock).toHaveAttribute('aria-expanded', 'true');
        expect(connect.getByLabelText('Admin code')).toBeVisible();
        expect(connect.queryByLabelText(/Admin key/i)).not.toBeInTheDocument();

        await user.click(screen.getByRole('tab', { name: 'Models' }));
        expect(screen.getByRole('tab', { name: 'Models' })).toHaveAttribute('aria-selected', 'true');
        expect(within(screen.getByRole('tabpanel')).getByRole('heading', { name: 'Hidden: The model catalog and bindings' })).toBeVisible();
        expect(screen.getByRole('tabpanel')).not.toHaveTextContent('not on this page yet');
    });

    it('opens the Connect tab straight from the address', async () => {
        renderTeam('/team?tab=connect');
        expect(await screen.findByRole('tab', { name: 'Connect' })).toHaveAttribute('aria-selected', 'true');
    });

    it('chooses a team before showing waiting agents and removes the agent from that team only', async () => {
        grantTestAdmin();
        const worker = {
            actor_key: 'shared-worker', actor_name: 'service-worker', display_name: 'Service worker', role: 'worker',
            scope_preset: 'worker-v1', profile_key: 'worker-profile', skill_package: { name: 'workchord-worker', version: '1.8.0', sha256: 'a'.repeat(64) },
            assignment_modes: ['execution'], model_binding_keys: ['sonnet'], default_model_binding_key: 'sonnet',
            runtime_ref: 'runtime://codex/service-worker', credential_ref: 'private-sink/service-worker',
        };
        let removed = false;
        const directory = [
            { topology_key: 'delivery', topology_revision: 7, display_name: 'Delivery', members: [{ actor_id: 9, actor_key: worker.actor_key }] },
            { topology_key: 'service', topology_revision: 7, display_name: 'Service Desk', members: [{ actor_id: 10, actor_key: worker.actor_key }] },
        ];
        services.agent.getAgentTeamSetupTargets.mockResolvedValue(directory);
        services.agent.getAgentTeamStatus.mockImplementation(async (key: string) => ({
            ...teamStatus(removed && key === 'service' ? [] : [memberStatus({
                actor_id: key === 'service' ? 10 : 9, actor_key: worker.actor_key, actor_name: worker.actor_name,
                lifecycle_state: 'credential_delivered', acknowledgement_state: 'missing', package_acknowledged: false,
                connection_state: 'unobserved', runtime_ready: false,
            })]), topology_key: key, can_mutate: true,
        }));
        services.agent.getAgentTeamStartingPoints.mockImplementation(async (key: string) => {
            const manifest = { topology_key: key, server_url: 'https://workchord.example', credential_sink_ref: 'private-sink',
                schema_version: 'agent-team-master-v1', controller: { ...worker, role: 'pm', actor_key: 'pm' },
                workers: removed && key === 'service' ? [] : [worker], verifiers: [] };
            return { current: manifest, template: manifest, topology_revision: 7 };
        });
        services.agent.getModelCatalog.mockResolvedValue([]);
        services.agent.getProfilePresets.mockResolvedValue([]);
        services.agent.previewWaitingAgentRemoval.mockResolvedValue({
            revision: 'reviewed', blocker: null, agent: { actor_id: 10, actor_name: worker.actor_name, display_name: worker.display_name },
        });
        services.agent.removeWaitingAgent.mockImplementation(async () => { removed = true; });
        const { user } = renderTeam('/team?tab=connect');
        const picker = await screen.findByRole('combobox', { name: 'Team' });
        expect(picker).toHaveValue('');
        expect(services.agent.getAgentTeamStatus).not.toHaveBeenCalled();
        await user.selectOptions(picker, 'service');
        await user.click(await screen.findByRole('button', { name: /Remove Service worker.*from team/ }));
        const dialog = await screen.findByRole('dialog', { name: 'Remove Service worker from Service Desk?' });
        const confirm = within(dialog).getByRole('button', { name: 'Remove from team' });
        await waitFor(() => expect(confirm).toBeEnabled());
        await user.click(confirm);
        await waitFor(() => expect(services.agent.removeWaitingAgent).toHaveBeenCalledWith('service', worker.actor_key, 'reviewed'));
        await waitFor(() => expect(screen.queryByRole('button', { name: /Resume Service worker/ })).not.toBeInTheDocument());
        await user.selectOptions(picker, 'delivery');
        expect(await screen.findByRole('button', { name: /Resume Service worker/ })).toBeVisible();
        expect(services.agent.getAgentTeamStartingPoints).toHaveBeenCalledWith('delivery');
    });

    it('keeps the waiting actor in the address, restores it on reload and drops it when the tab changes', async () => {
        grantTestAdmin();
        const spec = (key: string) => ({
            actor_key: key, actor_name: `workchord-${key}`, display_name: 'Builder', role: 'worker' as const, scope_preset: 'worker-v1', profile_key: 'worker-profile',
            skill_package: { name: 'workchord-worker', version: '1.8.0', sha256: 'a'.repeat(64) }, assignment_modes: ['execution' as const],
            model_binding_keys: ['sonnet'], default_model_binding_key: 'sonnet', runtime_ref: `runtime://codex/${key}`, credential_ref: `private-sink/${key}`,
        });
        const first = spec('builder-a');
        const second = spec('builder-b');
        const waiting = (key: string) => memberStatus({ actor_key: key, actor_name: `workchord-${key}`, lifecycle_state: 'credential_delivered', package_acknowledged: false, acknowledgement_state: 'missing', connection_state: 'unobserved', runtime_ready: false });
        services.agent.getAgentTeamStatus.mockResolvedValue({ ...teamStatus([waiting('builder-a'), waiting('builder-b')]), can_mutate: true });
        services.agent.getAgentTeamSetupTargets.mockResolvedValue([{ topology_key: 'team', topology_revision: 7, display_name: 'Delivery' }]);
        const manifest = { schema_version: 'agent-team-master-v1', topology_key: 'team', server_url: 'https://workchord.example', credential_sink_ref: 'private-sink', required_server_features: [],
            controller: { ...first, role: 'pm', actor_key: 'pm' }, workers: [first, second], verifiers: [],
            readiness_policy: { minimum_execution_workers: 1, require_independent_verifier_when_assessed: true, maximum_runtime_staleness_seconds: 300 } };
        services.agent.getAgentTeamStartingPoints.mockResolvedValue({ current: manifest, template: manifest });
        services.agent.getModelCatalog.mockResolvedValue([]);
        services.agent.getProfilePresets.mockResolvedValue([]);
        const { user } = renderTeam('/team?tab=connect&actor=builder-b');
        expect(await screen.findByText('Credential file')).toBeVisible();
        await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('builder-b'));

        await user.click(screen.getByRole('button', { name: 'Back to waiting agents' }));
        expect(screen.getByRole('button', { name: /^Resume .*builder-b/ })).toHaveFocus();
        await user.click(screen.getByRole('button', { name: /^Resume .*builder-a/ }));
        await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('builder-a'));

        await user.click(screen.getByRole('tab', { name: 'Members' }));
        await user.click(screen.getByRole('tab', { name: 'Connect' }));
        expect(await screen.findByRole('button', { name: /^Resume .*builder-a/ })).toBeVisible();
        expect(screen.queryByText('Credential file')).not.toBeInTheDocument();
    });

    it('opens the drawer for a row, and for Add person or agent', async () => {
        grantTestAdmin();
        const { user } = renderTeam();
        await screen.findByRole('button', { name: 'Open Builder' });

        await user.click(screen.getByRole('button', { name: 'Open Builder' }));
        const drawer = await screen.findByRole('dialog', { name: 'Builder' });
        expect(within(drawer).getByRole('list', { name: 'Model binding' })).toHaveTextContent('claude-sonnet-5-5');
        expect(within(drawer).getByRole('heading', { name: 'Capabilities' })).toBeVisible();
        expect(within(drawer).getByText('Default availability')).toBeVisible();
        await user.click(within(drawer).getByRole('button', { name: 'Close' }));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());

        await user.click(screen.getByRole('button', { name: 'Add person or agent' }));
        expect(await screen.findByRole('dialog', { name: 'Add person' })).toBeVisible();
    });

    it.each([['observe', true], ['full', false]] as const)('in a session with %s access, adding a person and changing a profile are off with the reason: %s', async (access, off) => {
        const READ_ONLY = 'This session is read-only.';
        const { user } = renderWithProviders(<TeamPage />, { initialEntries: ['/team'], identity: memberIdentity({ access }) });
        await screen.findByRole('button', { name: 'Open Ada Lovelace' });
        const add = within(screen.getByTestId('page-header')).getByRole('button', { name: 'Add person or agent' });
        await user.click(screen.getByRole('button', { name: 'Open Ada Lovelace' }));
        const drawer = await screen.findByRole('dialog', { name: 'Ada Lovelace' });
        await waitFor(() => expect(within(drawer).getByLabelText('Display name')).toHaveValue('Ada Lovelace'));
        const save = within(drawer).getByRole('button', { name: 'Save' });
        const remove = within(drawer).getByRole('button', { name: 'Delete' });
        const addSkill = within(drawer).getByRole('button', { name: 'Add capability' });
        if (off) {
            for (const button of [add, save, remove, addSkill]) {
                expect(button).toBeDisabled();
                expect(button).toHaveAccessibleDescription(READ_ONLY);
            }
            expect(within(drawer).getByLabelText('Display name')).toBeDisabled();
            expect(within(drawer).getByRole('button', { name: 'Edit Cryptography' })).toBeDisabled();
            expect(within(drawer).getAllByText(READ_ONLY).some(element => element.tagName === 'P')).toBe(true);
            await user.click(save);
            expect(screen.getByRole('dialog', { name: 'Ada Lovelace' })).toBeInTheDocument();
        } else {
            for (const button of [add, save, remove, addSkill]) expect(button).toBeEnabled();
            expect(within(drawer).getByLabelText('Display name')).toBeEnabled();
            expect(within(drawer).queryByText(READ_ONLY)).not.toBeInTheDocument();
        }
    });

    it('lists an agent that has no profile yet', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([actor({ id: 11, display_name: 'Loose Agent', name: 'loose', profile_id: null, role: 'verifier' })]);
        renderTeam();

        const row = await screen.findByRole('button', { name: 'Open Loose Agent (loose)' });
        expect(within(row.closest('tr') as HTMLElement).getByText('Reviewer')).toBeVisible();
    });

    it('shows a hybrid profile as Hybrid in the Kind column whether the page is locked or unlocked', async () => {
        const hybrid = profile({ id: 4, display_name: 'Pair Lead', profile_kind: 'hybrid', assignment_modes: ['execution'] });
        services.team.getProfiles.mockResolvedValue([...PEOPLE, hybrid]);

        grantTestAdmin();
        const unlocked = renderTeam();
        await screen.findByRole('button', { name: 'Open Pair Lead' });
        expect(within(rowFor('Pair Lead')).getByText('Hybrid')).toBeVisible();
        unlocked.unmount();

        revokeTestAdmin();
        renderTeam();
        await screen.findByRole('button', { name: 'Open Pair Lead' });
        expect(within(rowFor('Pair Lead')).getByText('Hybrid')).toBeVisible();
        expect(within(rowFor('Pair Lead')).queryByText('Agent')).not.toBeInTheDocument();
    });

    it('keeps an actor linked to a person on the person row, with a note that routing gives it no work through the person', async () => {
        services.agent.getActorRoster.mockResolvedValue([actor({ id: 13, name: 'ada-bot', display_name: 'Ada Bot', profile_id: 1 })]);
        grantTestAdmin();
        renderTeam();

        await screen.findByRole('button', { name: 'Open Ada Lovelace' });
        const ada = within(rowFor('Ada Lovelace'));
        expect(ada.getByText('Person')).toBeVisible();
        expect(await ada.findByTestId('person-actor-note')).toHaveTextContent('Routing gives no work to this agent through a person’s profile. Link the agent to an agent or hybrid profile.');
        expect(screen.getAllByTestId('team-row')).toHaveLength(3);
    });

    it('shows a profile shared by two Workers with its role once and a count, and its model once while the agents agree', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([
            actor({}),
            actor({ id: 14, name: 'builder-two', display_name: 'Builder Two', profile_id: 2 }),
        ]);
        renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        await waitFor(() => expect(within(rowFor('Builder')).getByTestId('shared-model')).toBeInTheDocument());
        const row = within(rowFor('Builder'));
        const roles = row.getByTestId('configured-roles');
        expect(within(roles).getAllByRole('listitem')).toHaveLength(1);
        expect(within(roles).getByRole('listitem')).toHaveTextContent(/^Worker ×2/);
        // The count names both agents in full for a hover title and a screen reader; the visible line stays short.
        const count = within(roles).getByTestId('actor-count');
        expect(count).toHaveAttribute('title', 'Agents: Builder (builder) · Worker, Builder Two (builder-two) · Worker');
        expect(roles).toHaveTextContent('(Agents: Builder (builder) · Worker, Builder Two (builder-two) · Worker)');
        expect(row.getByTestId('shared-model')).toHaveTextContent(/^claude-sonnet-5-5 ×2/);
        expect(row.getByTestId('shared-connection')).toHaveTextContent(new RegExp(`^${RECENT} ×2`));
        expect(row.queryByTestId('actor-model')).not.toBeInTheDocument();
        expect(row.queryByTestId('actor-connection')).not.toBeInTheDocument();
        expect(row.getAllByText('claude-sonnet-5-5')).toHaveLength(1);

        await ensureLanguageResources('ru');
        await act(async () => { await i18n.changeLanguage('ru'); });
        try {
            expect(within(roles).getByRole('listitem')).toHaveTextContent(/^Исполнитель ×2/);
            expect(within(roles).getByTestId('actor-count')).toHaveAttribute('title', 'Агенты: Builder (builder) · Исполнитель, Builder Two (builder-two) · Исполнитель');
        } finally {
            await act(async () => { await i18n.changeLanguage('en'); });
        }
    });

    it('lists different models of two Workers per agent by a short label, with the full identity as its title', async () => {
        grantTestAdmin();
        const opusBinding: AgentModelBinding = {
            ...binding, id: 6, actor_id: 14, model_catalog_key: 'opus',
            model_catalog: { ...binding.model_catalog!, id: 4, key: 'opus', configured_model_alias: 'claude-opus-5-5' },
        };
        services.agent.getActorRoster.mockResolvedValue([
            actor({}),
            actor({ id: 14, name: 'builder-two', display_name: 'Builder Two', profile_id: 2, eligible_model_bindings: [opusBinding] }),
        ]);
        renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        await waitFor(() => expect(within(rowFor('Builder')).getAllByTestId('actor-model')).toHaveLength(2));
        const row = within(rowFor('Builder'));
        expect(within(row.getByTestId('configured-roles')).getByRole('listitem')).toHaveTextContent(/^Worker ×2/);
        const models = row.getAllByTestId('actor-model');
        expect(models.map(item => item.textContent)).toEqual(['Builder · claude-sonnet-5-5', 'Builder Two · claude-opus-5-5']);
        expect(within(models[1]).getByTitle('Builder Two (builder-two) · Worker')).toHaveTextContent('Builder Two');
        // Both are seen recently, so the connection is still said once.
        expect(row.getByTestId('shared-connection')).toHaveTextContent(new RegExp(`^${RECENT} ×2`));

        await ensureLanguageResources('ru');
        await act(async () => { await i18n.changeLanguage('ru'); });
        try {
            expect(row.getAllByTestId('actor-model').map(item => item.textContent)).toEqual(['Builder · claude-sonnet-5-5', 'Builder Two · claude-opus-5-5']);
            expect(within(row.getAllByTestId('actor-model')[1]).getByTitle('Builder Two (builder-two) · Исполнитель')).toBeInTheDocument();
        } finally {
            await act(async () => { await i18n.changeLanguage('en'); });
        }
    });

    it('keeps actors with the same display name and role apart in the directory and the drawer', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([
            actor({ id: 21, name: 'pm-one', display_name: 'Project Manager', role: 'pm', profile_id: 2 }),
            actor({ id: 22, name: 'pm-two', display_name: 'Project Manager', role: 'pm', profile_id: 2 }),
            actor({ id: 23, name: 'solo-pm', display_name: 'Solo PM', role: 'pm', profile_id: null }),
            actor({ id: 24, name: 'solo-pm-2', display_name: 'Solo PM', role: 'pm', profile_id: null }),
        ]);
        const { user } = renderTeam();

        // Actor-only rows with one display name are told apart by the stable actor name.
        expect(await screen.findByRole('button', { name: 'Open Solo PM (solo-pm)' })).toBeVisible();
        expect(screen.getByRole('button', { name: 'Open Solo PM (solo-pm-2)' })).toBeVisible();

        // The two PMs share their model and connection, so the row says each once; the drawer still tells them apart.
        await waitFor(() => expect(within(rowFor('Builder')).getByTestId('shared-connection')).toHaveTextContent(RECENT));
        const row = within(rowFor('Builder'));
        expect(row.getAllByTestId('actor-count').map(count => count.textContent)).toEqual(['×2', '×2', '×2']);
        expect(row.queryByTestId('actor-connection')).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: 'Open Builder' }));
        const drawer = within(await screen.findByRole('dialog', { name: 'Builder' }));
        expect(drawer.getByRole('group', { name: 'Project Manager (pm-one) · PM' })).toBeVisible();
        expect(drawer.getByRole('group', { name: 'Project Manager (pm-two) · PM' })).toBeVisible();
    });

    it('says an agent was not seen recently, by the stated window, where the team status cannot be read', async () => {
        grantTestAdmin();
        services.agent.getActorRoster.mockResolvedValue([actor({ last_seen_at: new Date(Date.now() - 3_600_000).toISOString() })]);
        renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        await waitFor(() => expect(within(rowFor('Builder')).getByText(NOT_RECENT)).toBeVisible());
        expect(screen.getByTestId('last-contact-note')).toHaveTextContent('Recent contact does not show that an agent is connected or can take work.');
    });

    describe('with the team status readable', () => {
        beforeEach(() => {
            grantTestAdmin();
            services.agent.getAgentTeamSetupTargets.mockResolvedValue([{
                topology_key: 'team', topology_revision: 3, members: [{ actor_id: 9, actor_key: 'builder' }],
            }]);
            const profiles = [
                ...PEOPLE, profile({ id: 4, display_name: 'Planner', profile_kind: 'agent', assignment_modes: ['ownership'] }),
            ];
            services.team.getProfiles.mockResolvedValue(profiles);
            services.planning.readInitial.mockImplementation(async (_kind: string, id: number) => ({
                resource_id: id, resource: profiles.find(item => item.id === id), expected_revisions: {}, complete: true,
            }));
        });

        it('lists primaries by team before other members, shares reads and updates a transfer in place', async () => {
            const lead = (id: number, name: string) => actor({ id, name, display_name: name, role: 'pm', profile_id: null });
            services.agent.getActorRoster.mockResolvedValue([
                lead(11, 'Additional'), lead(12, 'Zoe'), lead(13, 'Jo'),
                actor({ display_name: 'Dev', name: 'dev-1' }),
            ]);
            services.agent.getAgentTeamSetupTargets.mockResolvedValue([
                { topology_key: 'b', display_name: 'Studio', members: [{ actor_id: 13 }] },
                { topology_key: 'a', display_name: 'Studio', members: [{ actor_id: 11 }, { actor_id: 12 }, { actor_id: 9 }] },
            ]);
            const pm = (id: number, primary: boolean) => memberStatus({ actor_id: id, role: 'pm', primary_pm: primary });
            let transferred = false;
            services.agent.getAgentTeamStatus.mockImplementation(async (key: string) => ({
                ...teamStatus(key === 'a'
                    ? [pm(11, transferred), pm(12, !transferred), memberStatus({})] : [pm(13, true)]),
                topology_key: key, can_mutate: true,
            }));
            const { queryClient } = renderTeam();
            await waitFor(() => expect(screen.getAllByText('Primary PM')).toHaveLength(2));
            const rows = () => screen.getAllByTestId('team-row');
            expect(rows()[0]).toHaveTextContent('Zoe');
            expect(rows()[0]).toHaveTextContent('Studio (a)');
            expect(rows()[1]).toHaveTextContent('Jo');
            expect(rows()[1]).toHaveTextContent('Studio (b)');
            expect(rows()[2]).toHaveTextContent('Ada Lovelace');
            expect(rowFor('Dev (dev-1)')).toHaveTextContent('Profile: Builder');
            expect(services.agent.getAgentTeamStatus).toHaveBeenCalledTimes(2);
            expect(services.agent.getAgentTeamStartingPoints).not.toHaveBeenCalled();
            const opener = within(rows()[0]).getByRole('button');
            opener.focus();
            transferred = true;
            await act(async () => { await queryClient.refetchQueries({ queryKey: ['agent-team-setup', 'status', 'a'] }); });
            await waitFor(() => expect(rows()[0]).toHaveTextContent('Additional'));
            expect(opener).toHaveFocus();
            expect(rowFor('Zoe')).toHaveTextContent('not primary');
            services.agent.getAgentTeamStatus.mockRejectedValue({ response: { status: 403 } });
            await act(async () => { await queryClient.refetchQueries({ queryKey: ['agent-team-setup', 'status', 'a'] }); });
            await waitFor(() => expect(rows()[0]).toHaveTextContent('Jo'));
            expect(rowFor('Additional')).toHaveTextContent('primary status unknown');
            expect(screen.getAllByText('Primary PM')).toHaveLength(1);
        });

        it('removes cached access and primary claims when the roster becomes restricted', async () => {
            services.agent.getActorRoster.mockResolvedValue([actor({ role: 'pm', display_name: 'Lead', project_access: false })]);
            services.agent.getAgentTeamStatus.mockResolvedValue(teamStatus([memberStatus({ role: 'pm', primary_pm: true })]));
            const { queryClient } = renderTeam();
            expect(await screen.findByText('1 agent has no project access.')).toBeVisible();
            expect(screen.getByText('Primary PM')).toBeVisible();
            services.agent.getActorRoster.mockRejectedValue({ response: { status: 403 } });
            await act(async () => { await queryClient.refetchQueries({ queryKey: ['agent-actor-roster'] }); });
            await waitFor(() => expect(screen.queryByTestId('no-project-role-banner')).not.toBeInTheDocument());
            expect(screen.queryByText('Primary PM')).toBeNull();
            expect(screen.queryByText('Lead')).toBeNull();
        });

        it('keeps the team and drawer in sync after a rename and drops claims after a failed list refresh', async () => {
            services.agent.getActorRoster.mockResolvedValue([actor({ role: 'pm', display_name: 'Planner' })]);
            services.agent.getAgentTeamStatus.mockResolvedValue(teamStatus([memberStatus({
                role: 'pm', primary_pm: true, package_acknowledged: false, acknowledgement_state: 'missing',
            })]));
            const { user, queryClient } = renderTeam();
            const opener = await screen.findByRole('button', { name: 'Open Planner (builder)' });
            expect(rowFor('Planner (builder)')).toHaveTextContent('Awaiting acknowledgement');
            await user.click(opener);
            const drawer = await screen.findByRole('dialog', { name: 'Planner (builder)' });
            expect(within(drawer).getByText('Waiting for the runtime acknowledgement')).toBeVisible();
            expect(services.agent.getAgentTeamStatus).toHaveBeenCalledTimes(1);
            await user.keyboard('{Escape}');
            await waitFor(() => expect(opener).toHaveFocus());
            const queryKey = ['agent-team-setup', 'setup-targets'];
            services.agent.getAgentTeamSetupTargets.mockResolvedValue([{ topology_key: 'team', display_name: 'Delivery' }]);
            await act(async () => { await queryClient.refetchQueries({ queryKey }); });
            await waitFor(() => expect(rowFor('Planner (builder)')).toHaveTextContent('Delivery'));
            services.agent.getAgentTeamSetupTargets.mockRejectedValue({ response: { status: 403 } });
            await act(async () => { await queryClient.refetchQueries({ queryKey }); });
            await waitFor(() => expect(rowFor('Planner (builder)')).toHaveTextContent('primary status unknown'));
            expect(screen.queryByText('Delivery')).toBeNull();
            expect(services.agent.getAgentTeamStatus).toHaveBeenCalledTimes(1);
        });

        it('tells a waiting agent, a profile with no agent and an agent outside the team apart', async () => {
            services.agent.getActorRoster.mockResolvedValue([
                actor({ enabled: false, lifecycle_state: 'onboarding', last_seen_at: null }),
                actor({ id: 10, name: 'idle', display_name: 'Idle Agent', profile_id: 3, eligible_model_bindings: [] }),
            ]);
            services.agent.getAgentTeamStatus.mockResolvedValue(teamStatus([memberStatus({
                lifecycle_state: 'credential_delivered', enabled: false, package_acknowledged: false, acknowledgement_state: 'missing', connection_state: 'unobserved',
            })]));
            renderTeam();

            await waitFor(() => expect(within(rowFor('Builder')).getByText('Awaiting acknowledgement')).toBeVisible());
            expect(within(rowFor('Builder')).queryByText(NEVER)).not.toBeInTheDocument();
            expect(within(rowFor('Planner')).getByText('No agent linked')).toBeVisible();
            // Idle Agent is outside the topology, so its last contact is shown with its time basis.
            expect(within(rowFor('Idle Agent')).getByText(RECENT)).toBeVisible();
            expect(screen.getByTestId('last-contact-note')).toBeVisible();
            expect(screen.queryByText('Connected')).not.toBeInTheDocument();
        });

        it('lists a profile by its own name in the choice for an unlinked actor, even when its current PM is named by the actor', async () => {
            services.agent.getActorRoster.mockResolvedValue([
                actor({ id: 31, name: 'lead', display_name: 'Lead', role: 'pm', profile_id: 4 }),
                actor({ id: 32, name: 'spare-pm', display_name: 'Spare PM', role: 'pm', profile_id: null }),
            ]);
            services.agent.getAgentTeamStatus.mockResolvedValue(teamStatus([
                memberStatus({ actor_key: 'lead', actor_id: 31, actor_name: 'lead', display_name: 'Lead', role: 'pm' }),
            ]));
            services.team.getProfiles.mockResolvedValue([
                ...PEOPLE, profile({ id: 4, display_name: 'Planner', profile_kind: 'agent', assignment_modes: ['ownership', 'execution'] }),
            ]);
            const { user } = renderTeam();

            await waitFor(() => expect(rowFor('Lead (lead)')).toBeVisible());
            await user.click(screen.getByRole('button', { name: 'Open Spare PM (spare-pm)' }));
            const drawer = within(await screen.findByRole('dialog', { name: 'Spare PM (spare-pm)' }));
            // The profile is listed by its own name, as the review line and the effect text name it, not by the PM actor.
            expect(drawer.getByRole('radio', { name: 'Planner' })).toBeVisible();
            expect(drawer.queryByRole('radio', { name: 'Lead (lead)' })).not.toBeInTheDocument();
        });

        it('tells the current PM, an inactive PM actor and a profile that may own work apart', async () => {
            services.agent.getActorRoster.mockResolvedValue([
                actor({ id: 31, name: 'lead', display_name: 'Lead', role: 'pm', profile_id: 4 }),
                actor({ id: 32, name: 'spare-pm', display_name: 'Spare PM', role: 'pm', profile_id: null }),
            ]);
            services.agent.getAgentTeamStatus.mockResolvedValue(teamStatus([
                memberStatus({ actor_key: 'lead', actor_id: 31, actor_name: 'lead', display_name: 'Lead', role: 'pm' }),
            ]));
            services.team.getProfiles.mockResolvedValue([
                ...PEOPLE, profile({ id: 4, display_name: 'Planner', profile_kind: 'agent', assignment_modes: ['ownership'] }),
                profile({ id: 5, display_name: 'Operator Person', assignment_modes: ['ownership'] }),
            ]);
            services.planning.readInitial.mockImplementation(async (_kind: string, id: number) => ({
                resource_id: id, resource: profile({ id, display_name: 'Planner', profile_kind: 'agent', assignment_modes: ['ownership'] }), expected_revisions: { [id]: 1 }, complete: true,
            }));
            const { user } = renderTeam();

            // The current PM is named by its actor, the way the role step names it; its profile stays beneath.
            await waitFor(() => expect(within(rowFor('Lead (lead)')).getByTestId('configured-roles')).toHaveTextContent('Primary PM'));
            expect(within(rowFor('Lead (lead)')).getByText('Profile: Planner')).toBeVisible();
            expect(within(rowFor('Lead (lead)')).getByTestId('allowed-roles')).toHaveTextContent('Plans and owns work');
            // The drawer it opens carries the same name, with the profile beneath as its subtitle.
            await user.click(screen.getByRole('button', { name: 'Open Lead (lead)' }));
            const drawer = await screen.findByRole('dialog', { name: 'Lead (lead)' });
            expect(within(drawer).getByText(/Profile: Planner/)).toBeVisible();
            expect(within(drawer).queryByRole('heading', { name: 'Planner' })).not.toBeInTheDocument();
            expect(within(rowFor('Spare PM (spare-pm)')).getByTestId('configured-roles')).toHaveTextContent('PM · not primary');
            // Allowing ownership work does not make a person the PM.
            const person = within(rowFor('Operator Person'));
            expect(person.queryByTestId('configured-roles')).not.toBeInTheDocument();
            expect(person.getByTestId('allowed-roles')).toHaveTextContent('Can own work');
            expect(screen.queryByText(/^PM$/)).not.toBeInTheDocument();
        });

        it('states the PM execution rule and names a PM agent that still holds work:execute, in English and Russian', async () => {
            services.agent.getActorRoster.mockResolvedValue([
                actor({ id: 31, name: 'lead', display_name: 'Lead', role: 'pm', profile_id: 4, warnings: [
                    { code: 'pm_holds_work_execute', message: 'This PM agent holds the work:execute scope.' },
                ] }),
                actor({ id: 32, name: 'spare-pm', display_name: 'Spare PM', role: 'pm', profile_id: null, warnings: [] }),
            ]);
            services.agent.getAgentTeamStatus.mockResolvedValue(teamStatus([
                memberStatus({ actor_key: 'lead', actor_id: 31, actor_name: 'lead', display_name: 'Lead', role: 'pm' }),
            ]));
            services.team.getProfiles.mockResolvedValue([
                ...PEOPLE, profile({ id: 4, display_name: 'Planner', profile_kind: 'agent', assignment_modes: ['ownership'] }),
            ]);
            const { user } = renderTeam();

            const opener = await screen.findByRole('button', { name: 'Open Lead (lead)' });
            const lead = within(rowFor('Lead (lead)'));
            expect(lead.getByText('Plans and owns work')).toBeVisible();
            expect(lead.queryByTestId('pm-execution-rule')).toBeNull();
            const warning = lead.getByTestId('pm-work-execute-warning');
            expect(warning).toHaveAttribute('role', 'status');
            expect(warning).toHaveTextContent('Lead (lead) still holds work:execute, which a PM agent may no longer hold.');
            expect(warning).toHaveTextContent('confirm its revoke extra scopes action in Advanced setup, or update the agent without it.');
            // Only the PM holding the forbidden scope gets an inline warning.
            const spare = within(rowFor('Spare PM (spare-pm)'));
            await user.click(opener);
            const drawer = within(await screen.findByRole('dialog', { name: 'Lead (lead)' }));
            expect(drawer.getByTestId('pm-execution-rule')).toHaveTextContent('Routing never gives it execution, rework or recovery work');
            expect(spare.queryByTestId('pm-work-execute-warning')).not.toBeInTheDocument();
            expect(within(rowFor('Ada Lovelace')).queryByTestId('pm-execution-rule')).not.toBeInTheDocument();

            await ensureLanguageResources('ru');
            await act(async () => { await i18n.changeLanguage('ru'); });
            try {
                expect(drawer.getByTestId('pm-execution-rule')).toHaveTextContent('Маршрутизация никогда не даёт ему работу на выполнение, доработку или восстановление');
                expect(lead.getByTestId('pm-work-execute-warning')).toHaveTextContent('У «Lead (lead)» всё ещё есть область доступа work:execute');
            } finally {
                await act(async () => { await i18n.changeLanguage('en'); });
            }
        });

        it('says an agent\'s current role is unknown while the roster cannot be read', async () => {
            revokeTestAdmin();
            renderTeam();

            await screen.findByRole('button', { name: 'Open Builder' });
            const builder = within(rowFor('Builder'));
            expect(builder.getByTestId('current-role-unknown')).toHaveTextContent('Unknown');
            expect(builder.getByTestId('allowed-roles')).toHaveTextContent('Can execute work');
            expect(within(rowFor('Ada Lovelace')).queryByTestId('current-role-unknown')).not.toBeInTheDocument();
        });

        it('calls a PM actor unknown when the team status cannot be read', async () => {
            services.agent.getActorRoster.mockResolvedValue([actor({ id: 32, name: 'spare-pm', display_name: 'Spare PM', role: 'pm', profile_id: null })]);
            services.agent.getAgentTeamStatus.mockRejectedValue({ response: { status: 500 } });
            renderTeam();

            await waitFor(() => expect(within(rowFor('Spare PM (spare-pm)')).getByTestId('configured-roles')).toHaveTextContent('PM · primary status unknown'));
        });

        it('follows the topology freshness limit the server applies, not recent contact', async () => {
            // Seen a minute ago, inside the fifteen-minute window, but the server judges the observation stale.
            services.agent.getActorRoster.mockResolvedValue([actor({})]);
            services.agent.getAgentTeamStatus.mockResolvedValue(teamStatus([memberStatus({ connection_state: 'stale' })]));
            const { user } = renderTeam();

            await waitFor(() => expect(within(rowFor('Builder')).getByText('Acknowledged, runtime not seen recently')).toBeVisible());
            expect(within(rowFor('Builder')).queryByText(RECENT)).not.toBeInTheDocument();
            expect(screen.queryByTestId('last-contact-note')).not.toBeInTheDocument();

            await user.click(screen.getByRole('button', { name: 'Open Builder' }));
            const drawer = within(await screen.findByRole('dialog', { name: 'Builder' }));
            expect(drawer.getByText('Acknowledged, runtime not seen recently')).toBeVisible();
        });

        it('reads the team status again after a passing failure, but not after a refused key', async () => {
            vi.useFakeTimers({ toFake: ['Date', 'setInterval', 'clearInterval'] });
            services.agent.getActorRoster.mockResolvedValue([actor({})]);
            services.agent.getAgentTeamStatus
                .mockRejectedValueOnce({ response: { status: 503, data: { detail: 'Unavailable' } } })
                .mockResolvedValue(teamStatus([memberStatus({ connection_state: 'stale' })]));
            renderTeam();

            await waitFor(() => expect(within(rowFor('Builder')).getByText(RECENT)).toBeVisible());
            await act(async () => { await vi.advanceTimersByTimeAsync(30_000); });
            await waitFor(() => expect(within(rowFor('Builder')).getByText('Acknowledged, runtime not seen recently')).toBeVisible());
        });

        it('keeps the rows on last contact when a second observer mounts on a failed team status read', async () => {
            services.agent.getActorRoster.mockResolvedValue([actor({})]);
            services.agent.getAgentTeamStatus.mockRejectedValueOnce({ response: { status: 503, data: { detail: 'Unavailable' } } });
            // A read that never settles: a second observer that starts one must not put the directory back to waiting.
            services.agent.getAgentTeamStatus.mockReturnValue(new Promise(() => {}));
            const { user } = renderTeam();

            await waitFor(() => expect(within(rowFor('Builder')).getByText(RECENT)).toBeVisible());
            await user.click(screen.getByRole('button', { name: 'Open Builder' }));
            const drawer = within(await screen.findByRole('dialog', { name: 'Builder' }));

            expect(within(rowFor('Builder')).getByText(RECENT)).toBeVisible();
            expect(within(rowFor('Builder')).queryByText('Unknown')).not.toBeInTheDocument();
            expect(drawer.getAllByText(RECENT).length).toBeGreaterThan(0);
        });

        it('stops reading the team status once the key is refused', async () => {
            vi.useFakeTimers({ toFake: ['Date', 'setInterval', 'clearInterval'] });
            services.agent.getActorRoster.mockResolvedValue([actor({})]);
            services.agent.getAgentTeamStatus.mockRejectedValue({ response: { status: 403, data: { detail: 'Forbidden' } } });
            renderTeam();

            await waitFor(() => expect(within(rowFor('Builder')).getByText(RECENT)).toBeVisible());
            const reads = services.agent.getAgentTeamStatus.mock.calls.length;
            await act(async () => { await vi.advanceTimersByTimeAsync(90_000); });
            expect(services.agent.getAgentTeamStatus.mock.calls.length).toBe(reads);
        });

        it('shows a changed runtime identity in the row and, with its recovery, in the drawer', async () => {
            services.agent.getActorRoster.mockResolvedValue([actor({})]);
            services.agent.getAgentTeamStatus.mockResolvedValue(teamStatus([memberStatus({
                runtime_identity: {
                    state: 'changed', expected_instance_id: 'rti-2', acknowledged_instance_id: 'rti-2', previous_instance_id: 'rti-1',
                    changed_at: '2026-12-01T10:00:00Z', refused_instance_id: null, refused_at: null,
                },
            })]));
            const { user } = renderTeam();

            await waitFor(() => expect(within(rowFor('Builder')).getByText('Connected')).toBeVisible());
            expect(within(rowFor('Builder')).getByText('Runtime identity changed')).toBeVisible();

            await user.click(screen.getByRole('button', { name: 'Open Builder' }));
            const drawer = within(await screen.findByRole('dialog', { name: 'Builder' }));
            expect(drawer.getByText(/^Runtime identity changed: another runtime instance acknowledged this member/)).toBeVisible();
            expect(drawer.getByText(/does not show that it can take work now/)).toBeVisible();
        });
    });

    it('lets a connection age while the page stays open, in the row and the drawer', async () => {
        // Date and intervals are faked; timeouts stay real so the page can render and settle.
        vi.useFakeTimers({ toFake: ['Date', 'setInterval', 'clearInterval'] });
        vi.setSystemTime(new Date('2026-11-16T10:00:00Z'));
        grantTestAdmin();
        // The agent was seen a minute before the page opened and then stopped: every later read returns the same time.
        services.agent.getActorRoster.mockResolvedValue([actor({ last_seen_at: '2026-11-16T09:59:00Z' })]);
        const { queryClient } = renderTeam();

        await screen.findByRole('button', { name: 'Open Builder' });
        await waitFor(() => expect(within(rowFor('Builder')).getByText(RECENT)).toBeVisible());
        act(() => { screen.getByRole('button', { name: 'Open Builder' }).click(); });
        // The drawer re-renders once the profile is read, so it is looked up afresh on every check.
        const binding = () => within(within(screen.getByRole('dialog', { name: 'Builder' })).getByRole('region', { name: 'Model binding' }));
        await waitFor(() => expect(services.planning.readInitial).toHaveBeenCalled());
        await waitFor(() => expect(binding().getByText('Last seen')).toBeVisible());
        expect(binding().getByText(RECENT)).toBeVisible();

        // Halfway through the window a refresh succeeds; the agent is still within it.
        await act(async () => { await vi.advanceTimersByTimeAsync(CONTACT_WINDOW_MS / 2); });
        const readsBefore = services.agent.getActorRoster.mock.calls.length;
        // The open page reads the roster again on its own.
        expect(readsBefore).toBeGreaterThan(1);
        await act(async () => { await queryClient.refetchQueries({ queryKey: ['agent-actor-roster'] }); });
        expect(services.agent.getActorRoster.mock.calls.length).toBeGreaterThan(readsBefore);
        expect(queryClient.getQueryState(['agent-actor-roster', true, 'directory'])?.status).toBe('success');
        expect(within(rowFor('Builder')).getByText(RECENT)).toBeVisible();
        expect(binding().getByText(RECENT)).toBeVisible();

        // Past the window, without leaving the page, the same agent is no longer connected.
        await act(async () => { await vi.advanceTimersByTimeAsync(CONTACT_WINDOW_MS / 2 + 60_000); });
        await waitFor(() => expect(within(rowFor('Builder')).getByText(NOT_RECENT)).toBeVisible());
        expect(within(rowFor('Builder')).queryByText(RECENT)).not.toBeInTheDocument();
        expect(binding().getByText(NOT_RECENT)).toBeVisible();
        expect(binding().queryByText(RECENT)).not.toBeInTheDocument();
    });

    it('shows an empty directory with a way to start', async () => {
        services.team.getProfiles.mockResolvedValue([]);
        renderTeam();
        expect(await screen.findByText('No one on the team yet')).toBeVisible();
        await act(async () => {});
        expect(screen.queryByRole('table')).not.toBeInTheDocument();
    });

    it('returns focus to the empty state Add person or agent when its drawer closes', async () => {
        services.team.getProfiles.mockResolvedValue([]);
        const { user } = renderTeam();
        await screen.findByText('No one on the team yet');
        expect(within(screen.getByTestId('page-header')).queryByRole('button', { name: 'Add person or agent' })).not.toBeInTheDocument();

        const opener = within(screen.getByRole('tabpanel')).getByRole('button', { name: 'Add person or agent' });
        await user.click(opener);
        await screen.findByRole('dialog', { name: 'Add person' });
        await user.keyboard('{Escape}');

        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expect(opener).toHaveFocus();
    });

});

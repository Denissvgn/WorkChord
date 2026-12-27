import { createHash } from 'node:crypto';
import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import { useLocation, useNavigate, useSearchParams } from 'react-router-dom';
import { AxiosError } from 'axios';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { adminAccess, keylessReader } from '../../test/adminAccessMock';
import { renderWithProviders } from '../../test/renderWithProviders';
import { agentService } from '../../services/agentService';
import { teamService } from '../../services/teamService';
import type { TeamMemberProfile } from '../../types/team';
import type { AgentActorRosterItem } from '../../types/agent';
import { SlideOverDrawer } from '../ui/SlideOverDrawer';
import type {
    AgentModelCatalogEntry, AgentTeamApplyResponse, AgentTeamConnectRequest, AgentTeamMaster, AgentTeamMemberSpec, AgentTeamMemberStatus, AgentTeamPlan, AgentTeamStatus,
} from '../../types/agent';
import { ConnectAgentSteps } from './ConnectAgentSteps';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { IdentityContext } from '../../features/identity/identityContext';
import { AGENT_TEAM_STEP_DEFINITIONS } from '../../features/agentTeamSetup/masters';
import { currentPM, hasPM, runtimeSnippet } from '../../features/agentTeamSetup/connectAgent';

vi.mock('../../services/agentService', () => ({ agentService: {
    getActorRoster: vi.fn(), getAgentTeamStatus: vi.fn(), getAgentTeamSetupTargets: vi.fn(), getAgentTeamStartingPoints: vi.fn(), getModelCatalog: vi.fn(), createModelCatalogEntry: vi.fn(),
    getProfilePresets: vi.fn(), validateAgentTeamMaster: vi.fn(), planAgentTeamMaster: vi.fn(), applyAgentTeamAction: vi.fn(), applyAgentTeamActions: vi.fn(),
    planAgentTeamConnection: vi.fn(), applyAgentTeamConnection: vi.fn(),
} }));
vi.mock('../../services/teamService', () => ({ teamService: { getProfiles: vi.fn(), bindProfileKey: vi.fn() } }));
vi.mock('../../hooks/useAdminAccess', () => ({ useAdminAccess: () => adminAccess({ hasAdminAccess: true }), useKeylessReader: () => keylessReader({ settings: false }) }));
const service = vi.mocked(agentService);
const teams = vi.mocked(teamService);

const member = (role: AgentTeamMemberSpec['role'], key: string): AgentTeamMemberSpec => ({
    actor_key: key, actor_name: `workchord-${key}`, display_name: key, role,
    scope_preset: `${role}-v1`, profile_key: `${role}-profile`,
    skill_package: { name: `workchord-${role === 'verifier' ? 'reviewer' : role}`, version: '1.8.0', sha256: 'a'.repeat(64) },
    assignment_modes: [role === 'pm' ? 'ownership' : role === 'worker' ? 'execution' : 'verification'],
    model_binding_keys: ['catalog-model'], default_model_binding_key: 'catalog-model', runtime_ref: `runtime://${key}`, credential_ref: `private-sink/${key}`,
});
const memberStatus = (spec: AgentTeamMemberSpec, overrides: Partial<AgentTeamMemberStatus> = {}): AgentTeamMemberStatus => ({
    actor_key: spec.actor_key, actor_id: 9, actor_name: spec.actor_name, display_name: spec.display_name, role: spec.role,
    desired: true, configured: true, lifecycle_state: 'connected', enabled: true, profile_key: spec.profile_key, profile_revision: null,
    binding_revisions: {}, skill_package: spec.skill_package, package_acknowledged: false, acknowledgement_state: 'missing',
    credential_delivery_state: 'delivered', connection_state: 'unobserved', last_seen_at: null, queued_assignments: 0,
    accepted_assignments: 0, running_runs: 0, runtime_ready: false, availability: 'availability_unknown', blocker_codes: [], handoff: null,
    ...overrides,
});
const current: AgentTeamMaster = {
    schema_version: 'agent-team-master-v1', topology_key: 'team', server_url: 'https://workchord.example', credential_sink_ref: 'private-sink',
    required_server_features: ['agent-team-master-v1'],
    controller: member('pm', 'primary-pm'), workers: [member('worker', 'existing-worker')], verifiers: [member('verifier', 'existing-reviewer')],
    readiness_policy: { minimum_execution_workers: 1, require_independent_verifier_when_assessed: true, maximum_runtime_staleness_seconds: 300 },
};
const status: AgentTeamStatus = {
    schema_version: 'agent-team-status-v1', topology_key: 'team', topology_revision: 7, manifest_digest: 'a'.repeat(64), topology_state: 'configured',
    runtime_ready: false, availability: 'availability_unknown', blocker_codes: [], steps: [], members: [], pending_action_ids: [], can_mutate: true, next_action: null,
};
const model: AgentModelCatalogEntry = {
    id: 1, key: 'catalog-model', provider: 'OpenAI', configured_model_alias: 'Catalog model', reasoning_tier: 2, context_tier: 'large', cost_tier: 'medium',
    latency_tier: 'balanced', local_first: false, effort: 'unknown', modality_tags: ['text'], enabled: true, revision: 1, last_verified_at: null, created_at: '', updated_at: '',
};
const planFor = (manifest: AgentTeamMaster, actorKey = manifest.workers.at(-1)!.actor_key): AgentTeamPlan => ({
    schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'team', expected_topology_revision: 7, manifest_digest: 'a'.repeat(64),
    plan_digest: 'b'.repeat(64), blocker_codes: [],
    actions: [{
        action_id: 'create-new', action_digest: 'c'.repeat(64), reconciliation_class: 'create', operation: 'create_member',
        actor_key: actorKey, target_actor_id: null, expected_object_revision: null, expected_actor_revision: null,
        before: null, after: null, preconditions: {}, blocker_code: null, requires_explicit_confirmation: false, authority_change: true,
    }],
});
const planForConnection = (request: AgentTeamConnectRequest): AgentTeamPlan => ({
    ...planFor(current, request.member.actor_key),
    topology_key: request.topology_key,
    expected_topology_revision: request.expected_topology_revision,
});
const setupConflict = (code: string, detail: Record<string, string> = {}) => new AxiosError('Conflict', '409', undefined, undefined, {
    status: 409, data: { detail: { code, ...detail } },
} as never);

async function toReview(modelKey = 'catalog-model', profileId?: number, role: 'Worker' | 'Reviewer' = 'Worker') {
    const view = renderWithProviders(<ConnectAgentSteps profileId={profileId} />);
    await screen.findByRole('radio', { name: 'Worker' });
    expect(screen.getByRole('radio', { name: 'Reviewer' })).toBeVisible();
    expect(screen.queryByRole('radio', { name: 'PM' })).not.toBeInTheDocument();
    if (role === 'Reviewer') await view.user.click(screen.getByRole('radio', { name: role }));
    await view.user.click(screen.getByRole('button', { name: 'Continue' }));
    await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
    await view.user.click(screen.getByRole('button', { name: 'Continue' }));
    await view.user.selectOptions(screen.getByRole('combobox', { name: 'Which model will it use?' }), modelKey);
    await view.user.click(screen.getByRole('button', { name: 'Review change' }));
    return view;
}
const blockedReceipt = (code: string) => ({
    schema_version: 'agent-team-apply-receipt-v1' as const, apply_id: 'apply', topology_key: 'team', manifest_digest: 'a'.repeat(64), plan_digest: 'b'.repeat(64),
    expected_topology_revision: 7, resulting_topology_revision: 7, status: 'blocked' as const, replayed: false,
    receipts: [{
        action_id: 'create-new', action_digest: 'c'.repeat(64), reconciliation_class: 'create' as const, operation: 'create_member', actor_key: 'codex-worker-1',
        status: 'blocked' as const, target_actor_id: null, before_revision: null, after_revision: null, blocker_code: code, next_action: 'Server guidance',
    }],
    pending_action_ids: [], blocker_codes: [code],
});
async function toConnect() {
    const view = await toReview();
    await view.user.click(await screen.findByRole('button', { name: 'Continue to connect' }));
    await view.user.click(screen.getByRole('button', { name: 'Connect agent' }));
    return view;
}
async function connect() {
    const view = await toReview();
    await view.user.click(await screen.findByRole('button', { name: 'Continue to connect' }));
    await view.user.click(screen.getByRole('button', { name: 'Connect agent' }));
    await screen.findByText('Skill package to install');
    return view;
}

beforeEach(() => {
    vi.clearAllMocks(); localStorage.clear(); sessionStorage.clear();
    service.getAgentTeamStatus.mockResolvedValue(structuredClone(status));
    service.getAgentTeamSetupTargets.mockResolvedValue([{ topology_key: 'team', topology_revision: 7 }]);
    service.getAgentTeamStartingPoints.mockResolvedValue({ current: structuredClone(current), template: structuredClone(current) });
    service.getModelCatalog.mockResolvedValue([model]);
    service.getProfilePresets.mockResolvedValue([]);
    teams.getProfiles.mockResolvedValue([]);
    service.validateAgentTeamMaster.mockImplementation(async manifest => ({
        schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'a'.repeat(64), normalized_manifest: manifest, blocker_codes: [],
    }));
    service.planAgentTeamMaster.mockImplementation(async manifest => planFor(manifest));
    service.planAgentTeamConnection.mockImplementation(async request => planForConnection(request));
    const receipt: AgentTeamApplyResponse = {
        schema_version: 'agent-team-apply-receipt-v1', apply_id: 'apply', topology_key: 'team', manifest_digest: 'a'.repeat(64), plan_digest: 'b'.repeat(64),
        expected_topology_revision: 7, resulting_topology_revision: 8, status: 'completed', replayed: false,
        receipts: [{
            action_id: 'create-new', action_digest: 'c'.repeat(64), reconciliation_class: 'create', operation: 'create_member', actor_key: 'codex-worker-1',
            status: 'applied', target_actor_id: 9, before_revision: null, after_revision: 1, blocker_code: null, next_action: null,
        }],
        pending_action_ids: [], blocker_codes: [],
    };
    service.applyAgentTeamAction.mockResolvedValue(receipt);
    service.applyAgentTeamConnection.mockResolvedValue(receipt);
});
afterEach(() => { vi.restoreAllMocks(); });

describe('Connect agent steps', () => {
    it('binds the reviewed registered actor and only its existing models', async () => {
        service.getAgentTeamStartingPoints.mockResolvedValue({ template: current, current, existing_actors_only: true });
        service.getActorRoster.mockResolvedValue([{ id: 501, enabled: true, role: 'worker', name: 'registered-worker',
            display_name: 'Registered worker', profile_id: 17,
            eligible_model_bindings: [{ selectable: true, model_catalog_key: 'catalog-model' }] } as AgentActorRosterItem]);
        teams.getProfiles.mockResolvedValue([{ id: 17, seed_key: 'registered-profile', display_name: 'Engineer',
            automation_enabled: true, profile_kind: 'agent', assignment_modes: ['execution'] } as TeamMemberProfile]);
        service.planAgentTeamConnection.mockImplementationOnce(async (request: AgentTeamConnectRequest) => {
            const plan = planForConnection(request);
            Object.assign(plan.actions[0], { operation: 'adopt_member', target_actor_id: 501,
                preconditions: { registered_actor_id: 501 } });
            return plan;
        });
        const view = renderWithProviders(<ConnectAgentSteps />);
        await view.user.selectOptions(await screen.findByRole('combobox', { name: 'Registered agent' }), '501');
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.selectOptions(screen.getByRole('combobox', { name: 'Which model will it use?' }), 'catalog-model');
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        expect(await screen.findByRole('button', { name: 'Continue to connect' })).toBeVisible();
        expect(service.planAgentTeamConnection.mock.calls[0][0]).toMatchObject({ existing_actor_id: 501,
            member: { actor_name: 'registered-worker', profile_key: 'registered-profile', model_binding_keys: ['catalog-model'] } });
    });

    it('names the team and its scope at entry, apart from where Connect was opened, and again before the final confirmation', async () => {
        const view = renderWithProviders(<ConnectAgentSteps origin={{ project: 'Interface review', iteration: 'Sprint 4' }} />);
        const header = await screen.findByRole('region', { name: 'Team this change applies to' });
        expect(header).toHaveTextContent('Team team · revision 7');
        expect(header).toHaveTextContent('The team this page acts on, with its full roster. Members now: 0.');
        expect(screen.getByText('Opened from Interface review · Sprint 4')).toBeVisible();
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.selectOptions(screen.getByRole('combobox', { name: 'Which model will it use?' }), 'catalog-model');
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        await view.user.click(await screen.findByRole('button', { name: 'Continue to connect' }));
        const confirm = await screen.findByRole('region', { name: 'Team this change applies to' });
        expect(confirm).toHaveTextContent('Team team · revision 7');
        expect(screen.getByRole('button', { name: 'Connect agent' })).toBeEnabled();
    });

    it('says no team is configured when the operator reads an empty topology', async () => {
        service.getAgentTeamStatus.mockResolvedValue({ ...status, topology_key: null, topology_revision: null, topology_state: 'absent', caller_binding: 'operator', roster_scope: 'workspace' });
        renderWithProviders(<ConnectAgentSteps />);
        expect(await screen.findByText(/No team is configured yet/)).toBeVisible();
    });

    it('keeps the code and the server reason of a failed read in a disclosure, with the retry in view', async () => {
        service.getAgentTeamStatus.mockRejectedValue(new AxiosError('Unavailable', '503', undefined, undefined, {
            status: 503, data: { detail: { code: 'team_status_busy', message: 'The team is being changed' } },
        } as never));
        const view = renderWithProviders(<ConnectAgentSteps />);
        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(i18n.t('agentTeamSetup.requestFailure.unknownCode'))).toBeVisible();
        expect(within(alert).getByText('Server reason: The team is being changed')).not.toBeVisible();
        expect(within(alert).getByText('team_status_busy (503)')).not.toBeVisible();
        expect(within(alert).getByRole('button', { name: i18n.t('agentTeamSetup.connect.retryLoading') })).toBeVisible();
        await view.user.click(within(alert).getByText('Server code'));
        expect(within(alert).getByText('team_status_busy (503)')).toBeVisible();
    });

    it('offers no code for a failed read that a server sent without one', async () => {
        service.getAgentTeamStatus.mockRejectedValue(new AxiosError('Unavailable', '503', undefined, undefined, {
            status: 503, data: { detail: 'The team is being changed' },
        } as never));
        renderWithProviders(<ConnectAgentSteps />);
        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(i18n.t('agentTeamSetup.requestFailure.unavailable'))).toBeVisible();
        expect(within(alert).getByText('Server reason: The team is being changed')).not.toBeVisible();
        expect(within(alert).queryByText('Server code')).not.toBeInTheDocument();
        expect(within(alert).getByRole('button', { name: i18n.t('agentTeamSetup.connect.retryLoading') })).toBeVisible();
    });

    it('shows the configuration failure and keeps manifest management reachable', async () => {
        service.getAgentTeamStatus.mockRejectedValue(new AxiosError('Conflict', '409', undefined, undefined, {
            status: 409, data: { detail: { code: 'agent_team_stored_manifest_invalid', message: 'Stored manifest is invalid' } },
        } as never));
        const view = renderWithProviders(<ConnectAgentSteps />);
        expect(await screen.findByText(i18n.t('agentTeamSetup.brokenConfig'))).toBeVisible();
        expect(screen.queryByText(i18n.t('agentTeamSetup.connect.loadFailed'))).not.toBeInTheDocument();
        await view.user.click(screen.getByText(i18n.t('agentTeamSetup.connect.advanced')));
        expect(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.removal.action') })).toBeVisible();
    });

    it('does not claim a missing team or a full roster for a key bound to a team or to none', async () => {
        service.getAgentTeamStatus.mockResolvedValue({ ...status, topology_key: null, topology_revision: null, caller_binding: 'unbound', roster_scope: 'none', can_mutate: false });
        const unbound = renderWithProviders(<ConnectAgentSteps origin={{ iteration: 'Sprint 4' }} />);
        expect(await screen.findByText('This key is not bound to a team, so no team is shown.')).toBeVisible();
        expect(screen.queryByText(/No team is configured yet/)).not.toBeInTheDocument();
        expect(screen.getByText('Opened from Sprint 4')).toBeVisible();
        unbound.unmount();
        service.getAgentTeamStatus.mockResolvedValue({ ...status, caller_binding: 'bound', roster_scope: 'team', can_mutate: false });
        renderWithProviders(<ConnectAgentSteps />);
        const header = await screen.findByRole('region', { name: 'Team this change applies to' });
        expect(header).toHaveTextContent('The team this key is bound to, with only its own members.');
        expect(header).not.toHaveTextContent('full roster');
    });

    it('shows no origin line when Connect is opened from Team', async () => {
        renderWithProviders(<ConnectAgentSteps />);
        const header = await screen.findByRole('region', { name: 'Team this change applies to' });
        expect(header).not.toHaveTextContent('Opened from');
    });

    it('offers to resume an agent that waits for its runtime after Connect was left and reopened, without creating it again', async () => {
        const waitingSpec: AgentTeamMemberSpec = { ...member('worker', 'codex-worker-1'), runtime_ref: 'runtime://codex/codex-worker-1' };
        service.getAgentTeamStartingPoints.mockResolvedValue({
            current: { ...structuredClone(current), workers: [...current.workers, waitingSpec] }, template: structuredClone(current),
        });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(waitingSpec, { configured: true })] });
        const first = renderWithProviders(<ConnectAgentSteps />);
        await first.user.click(await screen.findByRole('button', { name: 'Resume codex-worker-1 (workchord-codex-worker-1) · Worker · Codex' }));
        first.unmount();

        const reopened = renderWithProviders(<ConnectAgentSteps />);
        const resume = await reopened.findByRole('button', { name: 'Resume codex-worker-1 (workchord-codex-worker-1) · Worker · Codex' });
        await reopened.user.click(resume);
        expect(await screen.findByText('Waiting for the runtime acknowledgement', { selector: '[role="status"]' })).toBeVisible();
        const filename = `${createHash('sha256').update('private-sink/codex-worker-1').digest('hex').slice(0, 24)}-codex-worker-1.json`;
        await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filename));
        expect(screen.getByText('Skill package to install').nextElementSibling).toHaveTextContent('workchord-worker 1.8.0');
        expect(screen.getByLabelText('Codex configuration')).toHaveTextContent(`"$WORKCHORD_CREDENTIAL_DIR/${filename}"`);
        expect(screen.queryByRole('button', { name: 'Connect agent' })).not.toBeInTheDocument();
        expect(service.applyAgentTeamConnection).not.toHaveBeenCalled();
    });

    it('names a resumed member model by its stable key when the catalog does not list that key', async () => {
        const waitingSpec: AgentTeamMemberSpec = { ...member('worker', 'codex-worker-1'), runtime_ref: 'runtime://codex/codex-worker-1', model_binding_keys: ['retired-model'], default_model_binding_key: 'retired-model' };
        service.getAgentTeamStartingPoints.mockResolvedValue({
            current: { ...structuredClone(current), workers: [...current.workers, waitingSpec] }, template: structuredClone(current),
        });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(waitingSpec, { configured: true })] });
        const view = renderWithProviders(<ConnectAgentSteps />);
        await view.user.click(await screen.findByRole('button', { name: 'Resume codex-worker-1 (workchord-codex-worker-1) · Worker · Codex' }));
        // The resume summary and the intended-model block of the steps both name the key.
        (await screen.findAllByText('retired-model')).forEach(element => expect(element).toBeVisible());
        expect(screen.getByText('The current model catalog does not list this key, so only the stable key is shown.')).toBeVisible();
        expect(screen.queryByText(/Catalog model/)).not.toBeInTheDocument();
    });

    it('shows a stored model key the catalog no longer lists on Review and the final step, with the note and no alias', async () => {
        service.getModelCatalog.mockResolvedValueOnce([model]).mockResolvedValue([{ ...model, key: 'local-model', configured_model_alias: 'Local model' }]);
        service.createModelCatalogEntry.mockResolvedValue({ result: { ...model, key: 'catalog-model' } } as never);
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.selectOptions(screen.getByRole('combobox', { name: 'Which model will it use?' }), 'catalog-model');
        await view.user.click(screen.getByRole('button', { name: 'Add a model entry' }));
        const drawer = screen.getByRole('dialog', { name: 'Add a model entry' });
        fireEvent.change(within(drawer).getByLabelText(/Stable catalog key/), { target: { value: 'catalog-model' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured provider/), { target: { value: 'local' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured model alias/), { target: { value: 'Catalog model' } });
        await view.user.click(within(drawer).getByRole('button', { name: 'Save to workspace catalog' }));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        expect(await screen.findByText('catalog-model')).toBeVisible();
        expect(screen.getByText('The current model catalog does not list this key, so only the stable key is shown.')).toBeVisible();
        expect(screen.queryByText(/Catalog model/)).not.toBeInTheDocument();
        await view.user.click(screen.getByRole('button', { name: 'Continue to connect' }));
        expect(screen.getByText('It will use catalog-model.')).toBeVisible();
        expect(screen.getByText('The current model catalog does not list this key, so only the stable key is shown.')).toBeVisible();
    });

    it('shows the picked alias, effort and provider on Review and the final step when the stable key keeps an older alias', async () => {
        const renamed: AgentModelCatalogEntry = { ...model, key: 'openai.gpt-6.1-sol.medium', configured_model_alias: 'gpt-6.2-sol', provider: 'OpenAI', effort: 'medium' };
        service.getModelCatalog.mockResolvedValue([renamed]);
        const view = await toReview('openai.gpt-6.1-sol.medium');
        const review = await screen.findByText('gpt-6.2-sol (Medium) · OpenAI');
        expect(review).toBeVisible();
        expect(screen.getByText('Catalog key openai.gpt-6.1-sol.medium')).toBeVisible();
        await view.user.click(screen.getByRole('button', { name: 'Continue to connect' }));
        expect(screen.getByText('It will use gpt-6.2-sol (Medium) · OpenAI.')).toBeVisible();
    });

    it('tells two enabled entries that differ only by effort apart in the picker, on Review and at the final step', async () => {
        const medium: AgentModelCatalogEntry = { ...model, key: 'openai.gpt-6.2-sol.medium', configured_model_alias: 'gpt-6.2-sol', provider: 'OpenAI', effort: 'medium' };
        const high: AgentModelCatalogEntry = { ...medium, id: 2, key: 'openai.gpt-6.2-sol.high', effort: 'high' };
        service.getModelCatalog.mockResolvedValue([medium, high]);
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        const picker = screen.getByRole('combobox', { name: 'Which model will it use?' });
        expect(within(picker).getByRole('option', { name: 'gpt-6.2-sol (Medium) · OpenAI' })).toBeVisible();
        expect(within(picker).getByRole('option', { name: 'gpt-6.2-sol (High) · OpenAI' })).toBeVisible();
        await view.user.selectOptions(picker, 'openai.gpt-6.2-sol.high');
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        expect(await screen.findByText('gpt-6.2-sol (High) · OpenAI')).toBeVisible();
        expect(screen.getByText('Catalog key openai.gpt-6.2-sol.high')).toBeVisible();
        await view.user.click(screen.getByRole('button', { name: 'Continue to connect' }));
        expect(screen.getByText('It will use gpt-6.2-sol (High) · OpenAI.')).toBeVisible();
    });

    it('names the resumed actor, its role, runtime and model before the technical details, and says what reopening does', async () => {
        const waitingSpec = (key: string, runtime: string): AgentTeamMemberSpec => ({ ...member('worker', key), display_name: 'Backend Implementation Agent', profile_key: 'shared-profile', runtime_ref: `runtime://${runtime}/${key}` });
        const alpha = waitingSpec('backend-a', 'codex');
        const beta = waitingSpec('backend-b', 'claude-code');
        service.getAgentTeamStartingPoints.mockResolvedValue({
            current: { ...structuredClone(current), workers: [alpha, beta] }, template: structuredClone(current),
        });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(alpha), memberStatus(beta)] });
        const view = renderWithProviders(<ConnectAgentSteps />);
        await view.user.click(await screen.findByRole('button', { name: /^Resume Backend Implementation Agent \(workchord-backend-b\)/ }));

        // The heading appears once: the page title does not repeat it above the heading that names the agent.
        expect(await screen.findByRole('heading', { name: /^Resume connection/ })).toBeVisible();
        expect(screen.getAllByRole('heading', { name: /^Resume connection/ })).toHaveLength(1);
        expect(screen.getByRole('heading', { name: 'Resume connection: Backend Implementation Agent (workchord-backend-b)' })).toBeVisible();
        expect(screen.queryByRole('heading', { name: 'Connect an agent' })).not.toBeInTheDocument();
        expect(screen.queryByText(/Answer five questions/)).not.toBeInTheDocument();
        expect(screen.queryByRole('list', { name: 'Connection steps' })).not.toBeInTheDocument();
        expect(screen.getByText(/does not start the runtime or any queued work/)).toBeVisible();
        const summary = screen.getByLabelText('Agent being resumed');
        expect(within(summary).getByText('Agent').nextElementSibling).toHaveTextContent('Backend Implementation Agent (workchord-backend-b)');
        expect(within(summary).getByText('Role').nextElementSibling).toHaveTextContent('Worker');
        expect(within(summary).getByText('Runtime').nextElementSibling).toHaveTextContent('Claude Code');
        expect(within(summary).getByText('Model').nextElementSibling).toHaveTextContent('Catalog model · OpenAI');
        expect(within(summary).getByText('Reusable profile').nextElementSibling).toHaveTextContent('Profile key shared-profile');
        // The identity comes before the credential details.
        expect(summary.compareDocumentPosition(screen.getByText('Credential file')) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    });

    it('gives every waiting actor that shares a profile its own accessible resume choice and opens that actor', async () => {
        const waitingSpec = (key: string, runtime: string): AgentTeamMemberSpec => ({ ...member('worker', key), display_name: 'Backend Implementation Agent', profile_key: 'shared-profile', runtime_ref: `runtime://${runtime}/${key}` });
        const alpha = waitingSpec('backend-a', 'codex');
        const beta = waitingSpec('backend-b', 'claude-code');
        service.getAgentTeamStartingPoints.mockResolvedValue({
            current: { ...structuredClone(current), workers: [alpha, beta] }, template: structuredClone(current),
        });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(alpha), memberStatus(beta)] });
        const view = renderWithProviders(<ConnectAgentSteps />);
        const buttons = await screen.findAllByRole('button', { name: /^Resume / });
        const names = buttons.map(button => button.textContent);
        expect(new Set(names).size).toBe(2);
        expect(names).toEqual([
            'Resume Backend Implementation Agent (workchord-backend-a) · Worker · Codex',
            'Resume Backend Implementation Agent (workchord-backend-b) · Worker · Claude Code',
        ]);
        // A long label wraps, so the choice may grow past the fixed control height.
        buttons.forEach(button => expect(button).toHaveClass('resume-choice'));
        // Keyboard: the choices are native buttons in the tab order and activate with Enter.
        buttons[1].focus();
        await view.user.keyboard('{Enter}');
        expect(await screen.findByText('Waiting for the runtime acknowledgement', { selector: '[role="status"]' })).toBeVisible();
        // The credential details fill in after the waiting status appears, so wait for them under a loaded runner.
        await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('backend-b'));
    });

    it('names a waiting actor by its own name on the choice and the resumed heading, with the differing profile beneath', async () => {
        teams.getProfiles.mockResolvedValue([{ seed_key: 'shared-profile', display_name: 'Shared Backend Profile' } as never]);
        const waiting = { ...member('worker', 'backend-a'), display_name: 'Codex Worker 2', profile_key: 'shared-profile', runtime_ref: 'runtime://codex/backend-a' };
        service.getAgentTeamStartingPoints.mockResolvedValue({
            current: { ...structuredClone(current), workers: [waiting] }, template: structuredClone(current),
        });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(waiting)] });
        const view = renderWithProviders(<ConnectAgentSteps />);
        const choice = await screen.findByRole('button', { name: 'Resume Codex Worker 2 (workchord-backend-a) · Worker · Codex' });
        expect(choice).not.toHaveTextContent('Shared Backend Profile');
        expect(screen.getByText('Profile: Shared Backend Profile')).toBeVisible();
        await view.user.click(choice);
        expect(await screen.findByRole('heading', { name: 'Resume connection: Codex Worker 2 (workchord-backend-a)' })).toBeVisible();
        expect(within(screen.getByLabelText('Agent being resumed')).getByText('Agent').nextElementSibling).toHaveTextContent('Codex Worker 2 (workchord-backend-a)');
    });

    describe('a long waiting list', () => {
        const many = (count: number) => Array.from({ length: count }, (_, index) => ({ ...member('worker', `wait-${index}`), display_name: `Waiting ${index}`, profile_key: `profile-${index}` }));
        const prepare = (specs: AgentTeamMemberSpec[]) => {
            service.getAgentTeamStartingPoints.mockResolvedValue({ current: { ...structuredClone(current), workers: specs }, template: structuredClone(current) });
            service.getAgentTeamStatus.mockResolvedValue({ ...status, members: specs.map(spec => memberStatus(spec)) });
        };

        it('keeps the entry choices and the wizard ahead of ten waiting actors, with the list folded and bounded', async () => {
            prepare(many(10));
            const view = renderWithProviders(<ConnectAgentSteps />);
            const entry = await screen.findByTestId('connect-entry');
            const start = within(entry).getByRole('button', { name: 'Connect a new agent' });
            const toggle = within(entry).getByRole('button', { name: /^Existing agents waiting: resume one \(10\)$/ });
            // On a narrow screen both entry controls are at least 44px tall; the toggle also wraps its label.
            expect(start).toHaveClass('max-sm:min-h-11', 'max-sm:h-auto');
            expect(toggle).toHaveClass('max-sm:min-h-11', 'max-sm:h-auto', 'max-sm:whitespace-normal');
            const list = screen.getByTestId('connect-resume-list');
            const section = list.closest('section')!;
            const stepHeading = screen.getByRole('heading', { name: /^1\. / });
            // Structure: the entry choices come first, and the wizard is not pushed down by ten rows because they are folded away.
            const after = (a: Element, b: Element) => Boolean(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
            expect(after(entry, section)).toBe(true);
            expect(after(entry, stepHeading)).toBe(true);
            expect(section).toHaveAttribute('hidden');
            expect(toggle).toHaveAttribute('aria-expanded', 'false');
            expect(screen.queryByRole('button', { name: /^Resume Waiting 0/ })).not.toBeInTheDocument();
            // The entry row wraps instead of overflowing at 320 px, and an opened list scrolls inside its own bounded box.
            expect(entry).toHaveClass('flex', 'flex-wrap');
            expect(list).toHaveClass('max-h-64', 'overflow-y-auto', 'p-1');
            expect(toggle).toHaveAttribute('aria-controls', section.id);
            expect(section.id).not.toBe('');
            await view.user.click(toggle);
            expect(toggle).toHaveAttribute('aria-expanded', 'true');
            expect(section).not.toHaveAttribute('hidden');
            expect(screen.getAllByRole('button', { name: /^Resume Waiting / })).toHaveLength(10);
            // Starting a new connection folds the list again and moves focus to the wizard.
            await view.user.click(start);
            expect(section).toHaveAttribute('hidden');
            expect(stepHeading).toHaveFocus();
        });

        it('keeps a short list open', async () => {
            prepare(many(2));
            renderWithProviders(<ConnectAgentSteps />);
            expect(await screen.findByRole('button', { name: /^Resume Waiting 0/ })).toBeVisible();
            expect(screen.getByRole('button', { name: /^Existing agents waiting/ })).toHaveAttribute('aria-expanded', 'true');
        });

        it('asks before a waiting actor replaces answers already given, and keeps them on request', async () => {
            prepare(many(4));
            const view = renderWithProviders(<ConnectAgentSteps />);
            await view.user.click(await screen.findByRole('button', { name: 'Connect a new agent' }));
            await view.user.click(screen.getByRole('radio', { name: 'Reviewer' }));
            await view.user.click(screen.getByRole('button', { name: 'Continue' }));
            await view.user.click(screen.getByRole('button', { name: /^Existing agents waiting/ }));
            const choice = screen.getByRole('button', { name: /^Resume Waiting 1 / });
            await view.user.click(choice);
            expect(screen.getByText('Replace the connection you are setting up?')).toBeVisible();
            expect(screen.getByRole('group', { name: 'Replace the connection you are setting up?' })).toHaveFocus();
            expect(screen.queryByText('Credential file')).not.toBeInTheDocument();
            await view.user.click(screen.getByRole('button', { name: 'Keep my answers' }));
            expect(screen.queryByText('Replace the connection you are setting up?')).not.toBeInTheDocument();
            expect(choice).toHaveFocus();
            expect(screen.getByRole('heading', { name: /^2\. / })).toBeVisible();
            await view.user.click(choice);
            await view.user.click(screen.getByRole('button', { name: 'Discard answers and resume' }));
            expect(await screen.findByText('Credential file')).toBeVisible();
        });

        it('drops a pending choice when the list is folded and resets the runtime on discard', async () => {
            prepare(many(4));
            const view = renderWithProviders(<ConnectAgentSteps />);
            await view.user.click(await screen.findByRole('button', { name: 'Connect a new agent' }));
            await view.user.click(screen.getByRole('button', { name: 'Continue' }));
            await view.user.click(screen.getByRole('radio', { name: 'Claude Code' }));
            const toggle = screen.getByRole('button', { name: /^Existing agents waiting/ });
            await view.user.click(toggle);
            await view.user.click(screen.getByRole('button', { name: /^Resume Waiting 1 / }));
            expect(screen.getByText('Replace the connection you are setting up?')).toBeVisible();
            await view.user.click(toggle);
            await view.user.click(toggle);
            expect(screen.queryByText('Replace the connection you are setting up?')).not.toBeInTheDocument();
            await view.user.click(screen.getByRole('button', { name: /^Resume Waiting 1 / }));
            await view.user.click(screen.getByRole('button', { name: 'Discard answers and resume' }));
            expect(await screen.findByRole('button', { name: 'Back to waiting agents' })).toHaveClass('max-sm:min-h-11', 'max-sm:h-auto');
            await view.user.click(screen.getByRole('button', { name: 'Back to waiting agents' }));
            await view.user.click(screen.getByRole('button', { name: 'Connect a new agent' }));
            await view.user.click(screen.getByRole('button', { name: 'Continue' }));
            expect(screen.getByRole('radio', { name: 'Codex' })).toBeChecked();
        });

        it('does not treat answers of a connection already made as a draft', async () => {
            prepare(many(4));
            const view = await toConnect();
            await screen.findByText('Skill package to install');
            await view.user.click(screen.getByRole('button', { name: 'Back to waiting agents' }));
            await view.user.click(screen.getByRole('button', { name: /^Resume Waiting 1 / }));
            expect(screen.queryByText('Replace the connection you are setting up?')).not.toBeInTheDocument();
            expect(await screen.findByText('Credential file')).toBeVisible();
        });

        it('opens a waiting actor at once when no answers were given', async () => {
            prepare(many(4));
            const view = renderWithProviders(<ConnectAgentSteps />);
            await view.user.click(await screen.findByRole('button', { name: /^Existing agents waiting/ }));
            await view.user.click(screen.getByRole('button', { name: /^Resume Waiting 2 / }));
            expect(screen.queryByText('Replace the connection you are setting up?')).not.toBeInTheDocument();
            expect(await screen.findByText('Credential file')).toBeVisible();
        });
    });

    describe('returning to the waiting list', () => {
        const waitingSpec = (key: string): AgentTeamMemberSpec => ({ ...member('worker', key), display_name: 'Backend Agent', profile_key: 'shared-profile' });
        const alpha = waitingSpec('backend-a');
        const beta = waitingSpec('backend-b');
        const alphaChoice = 'Resume Backend Agent (workchord-backend-a) · Worker';
        const betaChoice = 'Resume Backend Agent (workchord-backend-b) · Worker';
        const Host = () => {
            const [params, setParams] = useSearchParams();
            const navigate = useNavigate();
            const location = useLocation();
            return <>
                <button type="button" onClick={() => navigate(-1)}>history back</button>
                <button type="button" onClick={() => navigate(1)}>history forward</button>
                <output data-testid="path">{location.pathname}</output>
                <output data-testid="address">{params.get('actor') ?? 'none'}</output>
                <ConnectAgentSteps selectedActor={params.get('actor')} onSelectActor={(key, options) => setParams(key ? { tab: 'connect', actor: key } : { tab: 'connect' }, { replace: options?.replace })} />
            </>;
        };
        const prepare = (waiting = [alpha, beta]) => {
            service.getAgentTeamStartingPoints.mockResolvedValue({ current: { ...structuredClone(current), workers: [alpha, beta] }, template: structuredClone(current) });
            service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [alpha, beta].map(spec => waiting.includes(spec) ? memberStatus(spec) : memberStatus(spec, {
                acknowledgement_state: 'current', package_acknowledged: true, connection_state: 'observed', runtime_ready: true,
            })) });
        };

        it('keeps a draft held while an actor was opened from the address', async () => {
            prepare();
            const Opener = () => {
                const [params, setParams] = useSearchParams();
                return <>
                    <button type="button" onClick={() => setParams({ tab: 'connect', actor: 'backend-b' })}>open from address</button>
                    <ConnectAgentSteps selectedActor={params.get('actor')} onSelectActor={key => setParams(key ? { tab: 'connect', actor: key } : { tab: 'connect' })} />
                </>;
            };
            const view = renderWithProviders(<Opener />, { initialEntries: ['/team?tab=connect'] });
            await view.user.click(await screen.findByRole('radio', { name: 'Reviewer' }));
            await view.user.click(screen.getByRole('button', { name: 'open from address' }));
            await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('backend-b'));
            await view.user.click(screen.getByRole('button', { name: 'Back to waiting agents' }));
            expect(await screen.findByRole('radio', { name: 'Reviewer' })).toBeChecked();
        });

        it('goes back to the list with focus on the actor just left, and opens the other actor from there', async () => {
            prepare();
            const view = renderWithProviders(<Host />, { initialEntries: ['/team?tab=connect'] });
            await view.user.click(await screen.findByRole('button', { name: betaChoice }));
            await waitFor(() => expect(screen.getByTestId('address')).toHaveTextContent('backend-b'));
            await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('backend-b'));

            await view.user.click(screen.getByRole('button', { name: 'Back to waiting agents' }));
            await waitFor(() => expect(screen.getByTestId('address')).toHaveTextContent('none'));
            expect(screen.getByRole('button', { name: betaChoice })).toHaveFocus();
            expect(screen.queryByText('Credential file')).not.toBeInTheDocument();

            await view.user.click(screen.getByRole('button', { name: alphaChoice }));
            await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('backend-a'));
        });

        it('opens the same actor again after a reload and follows Back and Forward between the list and each handoff', async () => {
            prepare();
            const reloaded = renderWithProviders(<Host />, { initialEntries: ['/team?tab=connect&actor=backend-b'] });
            expect(await screen.findByText('Credential file')).toBeVisible();
            await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('backend-b'));
            reloaded.unmount();

            const view = renderWithProviders(<Host />, { initialEntries: ['/team?tab=connect'] });
            await view.user.click(await screen.findByRole('button', { name: alphaChoice }));
            await view.user.click(screen.getByRole('button', { name: 'Back to waiting agents' }));
            await view.user.click(screen.getByRole('button', { name: betaChoice }));
            await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('backend-b'));

            await view.user.click(screen.getByRole('button', { name: 'history back' }));
            expect(await screen.findByRole('button', { name: betaChoice })).toBeVisible();
            expect(screen.queryByText('Credential file')).not.toBeInTheDocument();
            await view.user.click(screen.getByRole('button', { name: 'history back' }));
            expect(await screen.findByText('Credential file')).toBeVisible();
            await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('backend-a'));
            await view.user.click(screen.getByRole('button', { name: 'history forward' }));
            await view.user.click(screen.getByRole('button', { name: 'history forward' }));
            expect(await screen.findByText('Credential file')).toBeVisible();
            await waitFor(() => expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent('backend-b'));
        });

        it('never opens another actor when the saved one is no longer waiting or is unknown', async () => {
            prepare([alpha]);
            renderWithProviders(<Host />, { initialEntries: ['/team?tab=connect&actor=backend-b'] });
            expect(await screen.findByText('That agent is no longer waiting to be connected. Choose another agent from the list, or connect a new one.')).toBeVisible();
            expect(screen.queryByText('Credential file')).not.toBeInTheDocument();
            await waitFor(() => expect(screen.getByTestId('address')).toHaveTextContent('none'));
            expect(screen.getByRole('button', { name: alphaChoice })).toBeVisible();
        });

        it('does not trap Back when the address names an actor that no longer waits', async () => {
            prepare([alpha]);
            const view = renderWithProviders(<Host />, { initialEntries: ['/elsewhere', '/team?tab=connect&actor=backend-b'] });
            expect(await screen.findByText(/no longer waiting to be connected/)).toBeVisible();
            // The stale address is replaced by an effect after the note renders.
            await waitFor(() => expect(screen.getByTestId('address')).toHaveTextContent('none'));
            await view.user.click(screen.getByRole('button', { name: 'history back' }));
            await waitFor(() => expect(screen.getByTestId('path')).toHaveTextContent('/elsewhere'));
        });

        it('replaces only the stale entry when Forward lands on an actor that stopped waiting', async () => {
            prepare([alpha]);
            const view = renderWithProviders(<Host />, { initialEntries: ['/team?tab=connect', '/team?tab=connect&actor=backend-b', '/elsewhere'] });
            await view.user.click(screen.getByRole('button', { name: 'history back' }));
            expect(await screen.findByText(/no longer waiting to be connected/)).toBeVisible();
            await waitFor(() => expect(screen.getByTestId('address')).toHaveTextContent('none'));
            await view.user.click(screen.getByRole('button', { name: 'history forward' }));
            await waitFor(() => expect(screen.getByTestId('path')).toHaveTextContent('/elsewhere'));
        });

        it('keeps the selection in its own state when the host gives no address', async () => {
            prepare();
            const view = renderWithProviders(<ConnectAgentSteps />);
            await view.user.click(await screen.findByRole('button', { name: alphaChoice }));
            await view.user.click(screen.getByRole('button', { name: 'Back to waiting agents' }));
            expect(screen.getByRole('button', { name: alphaChoice })).toHaveFocus();
        });
    });

    it('leaves archived members out of the waiting count and drops a saved link to their handoff', async () => {
        const archived = member('worker', 'archived-worker');
        const waiting = current.workers[0];
        service.getAgentTeamStartingPoints.mockResolvedValue({
            current: { ...current, workers: [archived, waiting] }, template: current,
        });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [
            memberStatus(archived, { directory_archived: true, enabled: false }),
            memberStatus(waiting, { enabled: false, lifecycle_state: 'onboarding' }),
        ] });
        const onSelect = vi.fn();
        renderWithProviders(<ConnectAgentSteps selectedActor={archived.actor_key} onSelectActor={onSelect} />);
        expect(await screen.findByRole('button', { name: 'Existing agents waiting: resume one (1)' })).toBeVisible();
        expect(screen.getByRole('button', { name: /^Resume existing-worker/ })).toBeVisible();
        expect(screen.queryByRole('button', { name: /^Resume archived-worker/ })).not.toBeInTheDocument();
        expect(screen.queryByText('Credential file')).not.toBeInTheDocument();
        expect(onSelect).toHaveBeenCalledWith(null, { replace: true });
    });

    it('offers replacement of the archived worker that occupies a required slot', async () => {
        const archived = current.workers[0];
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [
            memberStatus(archived, { directory_archived: true, enabled: false }),
        ] });
        service.planAgentTeamConnection.mockImplementationOnce(async (request: AgentTeamConnectRequest) => {
            const plan = planFor(current, request.member.actor_key);
            return { ...plan, actions: [{
                ...plan.actions[0], action_id: 'replace-archived', reconciliation_class: 'requires_replacement',
                operation: 'replace_member', blocker_code: null,
                preconditions: { directory_archived: true },
                target_actor_id: 9, requires_explicit_confirmation: true,
            }] };
        });
        const view = await toReview();
        expect(await screen.findByText(/This replaces archived agent existing-worker/)).toBeVisible();
        const submitted = service.planAgentTeamConnection.mock.calls.at(-1)?.[0] as AgentTeamConnectRequest;
        expect(submitted.member).toMatchObject({ actor_key: archived.actor_key, actor_name: 'workchord-codex-worker-1-9' });
        await view.user.click(screen.getByRole('button', { name: 'Continue to connect' }));
        await view.user.click(screen.getByRole('button', { name: 'Connect agent' }));
        expect(service.applyAgentTeamConnection).toHaveBeenCalledWith(
            submitted, expect.anything(), 'replace-archived', expect.anything(),
        );
    });

    it('keeps a unique-name resume choice short of repeating the display name', async () => {
        const solo: AgentTeamMemberSpec = { ...member('worker', 'solo'), actor_name: 'solo', runtime_ref: 'runtime://codex/solo' };
        service.getAgentTeamStartingPoints.mockResolvedValue({ current: { ...structuredClone(current), workers: [solo] }, template: structuredClone(current) });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(solo)] });
        renderWithProviders(<ConnectAgentSteps />);
        expect(await screen.findByRole('button', { name: 'Resume solo · Worker · Codex' })).toBeVisible();
    });

    it('leaves the runtime out of the resume label when it cannot be recognised', async () => {
        const unknown: AgentTeamMemberSpec = { ...member('worker', 'mystery'), actor_name: 'mystery', runtime_ref: 'runtime://something-else/mystery' };
        service.getAgentTeamStartingPoints.mockResolvedValue({ current: { ...structuredClone(current), workers: [unknown] }, template: structuredClone(current) });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(unknown)] });
        renderWithProviders(<ConnectAgentSteps />);
        expect(await screen.findByRole('button', { name: 'Resume mystery · Worker' })).toBeVisible();
    });

    it('offers no resume when every configured member is already acknowledged', async () => {
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(current.workers[0], {
            configured: true, package_acknowledged: true, acknowledgement_state: 'current', connection_state: 'observed',
        })] });
        renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        expect(screen.queryByRole('button', { name: /^Resume / })).not.toBeInTheDocument();
    });

    it('says the team status is being read, not Unknown, while the new member is not in it yet', async () => {
        const view = await toReview();
        await view.user.click(await screen.findByRole('button', { name: 'Continue to connect' }));
        // The read after apply has not answered yet, and the cached status does not include the new member.
        service.getAgentTeamStatus.mockReturnValue(new Promise(() => {}));
        await view.user.click(screen.getByRole('button', { name: 'Connect agent' }));
        expect(await screen.findByText('Reading the team status…', { selector: '[role="status"]' })).toBeVisible();
        expect(screen.queryByText('Unknown')).not.toBeInTheDocument();
        expect(screen.queryByText(/does not include this agent/)).not.toBeInTheDocument();
    });

    it.each([
        ['stale', 'Acknowledged, runtime not seen recently'],
        ['unobserved', 'Acknowledged, runtime not seen yet'],
    ] as const)('offers to resume a current acknowledgement with %s runtime evidence and names what remains', async (evidence, label) => {
        const waitingSpec: AgentTeamMemberSpec = { ...member('worker', 'codex-worker-1'), runtime_ref: 'runtime://codex/codex-worker-1' };
        service.getAgentTeamStartingPoints.mockResolvedValue({
            current: { ...structuredClone(current), workers: [...current.workers, waitingSpec] }, template: structuredClone(current),
        });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(waitingSpec, {
            configured: true, package_acknowledged: true, acknowledgement_state: 'current', connection_state: evidence,
        })] });
        const { user } = renderWithProviders(<ConnectAgentSteps />);
        const resume = await screen.findByRole('button', { name: 'Resume codex-worker-1 (workchord-codex-worker-1) · Worker · Codex' });
        expect(resume.closest('li')).toHaveTextContent(label);

        await user.click(resume);
        const state = await screen.findByText(label, { selector: '[role="status"]' });
        expect(state.closest('[data-connection-state]')).toHaveTextContent('check the connection');
        expect(screen.queryByText(/Waiting for the runtime acknowledgement/)).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Check connection' })).toBeEnabled();
    });

    it('reports each check of a still-waiting member with its own result, and names the last server check', async () => {
        const waitingSpec: AgentTeamMemberSpec = { ...member('worker', 'codex-worker-1'), runtime_ref: 'runtime://codex/codex-worker-1' };
        service.getAgentTeamStartingPoints.mockResolvedValue({
            current: { ...structuredClone(current), workers: [...current.workers, waitingSpec] }, template: structuredClone(current),
        });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(waitingSpec, {
            configured: true, package_acknowledged: true, acknowledgement_state: 'current', connection_state: 'unobserved',
        })] });
        const { user } = renderWithProviders(<ConnectAgentSteps />);
        await user.click(await screen.findByRole('button', { name: 'Resume codex-worker-1 (workchord-codex-worker-1) · Worker · Codex' }));

        const result = () => screen.findByText(/^Checked at .*: still waiting\./, { selector: '[role="status"][data-check-seq]' });
        await user.click(await screen.findByRole('button', { name: 'Check connection' }));
        expect((await result()).getAttribute('data-check-seq')).toBe('1');
        expect(screen.getByText(/^Last server check: /)).toBeInTheDocument();
        expect(screen.getByText('Last runtime contact: none recorded')).toBeInTheDocument();

        const reads = service.getAgentTeamStatus.mock.calls.length;
        await user.click(screen.getByRole('button', { name: 'Check connection' }));
        await waitFor(() => expect(service.getAgentTeamStatus.mock.calls.length).toBeGreaterThan(reads));
        await waitFor(() => expect((screen.getByText(/^Checked at .*: still waiting\./, { selector: '[role="status"][data-check-seq]' })).getAttribute('data-check-seq')).toBe('2'));
    });

    it('words a known refusal of the team read and quotes its code', async () => {
        service.getAgentTeamStatus.mockRejectedValue(new AxiosError('Conflict', 'ERR_BAD_REQUEST', undefined, undefined, {
            status: 409, statusText: 'Conflict', headers: {}, config: {} as never,
            data: { detail: { code: 'agent_team_skill_catalog_unavailable', message: 'The skill catalog is not available' } },
        }));
        renderWithProviders(<ConnectAgentSteps />);
        const alert = await screen.findByRole('alert');
        expect(alert).toHaveTextContent('Could not load the team.');
        expect(alert).toHaveTextContent('The server cannot read its role packages');
        expect(alert).not.toHaveTextContent('The skill catalog is not available');
        expect(within(alert).getByText('agent_team_skill_catalog_unavailable (409)')).not.toBeVisible();
    });

    it('reports a refused read as a load failure, not a locked state, for an owner signed in as a person', async () => {
        service.getAgentTeamStatus.mockRejectedValue(new AxiosError('Unauthorized', 'ERR_BAD_REQUEST', undefined, undefined, {
            status: 401, statusText: 'Unauthorized', headers: {}, config: {} as never, data: { detail: 'Sign in to read runs.' },
        }));
        const identity = { mode: 'managed', authenticated: true, principal: { kind: 'human' }, workspace_role: 'owner' } as never;
        renderWithProviders(<IdentityContext.Provider value={{ identity, refresh: vi.fn(), signOut: vi.fn() }}><ConnectAgentSteps /></IdentityContext.Provider>);
        expect(await screen.findByText(/Could not load the team/)).toBeInTheDocument();
        expect(screen.queryByTestId('admin-locked-surface')).not.toBeInTheDocument();
    });

    it('names AGENT_TEAM_CREDENTIAL_SINK_DIR and links the setup guide when the credential folder is missing', async () => {
        service.planAgentTeamConnection.mockRejectedValueOnce(setupConflict('agent_team_credential_sink_unavailable'));
        await toReview();
        const alert = await screen.findByRole('alert');
        expect(alert).toHaveTextContent('AGENT_TEAM_CREDENTIAL_SINK_DIR');
        expect(within(alert).getByRole('link', { name: 'Agent team setup guide' }))
            .toHaveAttribute('href', expect.stringContaining('docs/agent-team-setup.md'));
        expect(within(alert).getByText('agent_team_credential_sink_unavailable')).toBeInTheDocument();
    });

    it('names the other agent\'s unconfirmed key delivery on Review instead of the credential folder', async () => {
        service.planAgentTeamConnection.mockRejectedValueOnce(setupConflict('credential_delivery_uncertain', {
            actor_key: 'existing-worker', actor_name: 'workchord-existing-worker', display_name: 'existing-worker',
        }));
        await toReview();
        const alert = await screen.findByRole('alert');
        expect(alert).toHaveTextContent('existing-worker');
        expect(alert).toHaveTextContent('unconfirmed');
        expect(alert).not.toHaveTextContent('AGENT_TEAM_CREDENTIAL_SINK_DIR');
        expect(within(alert).queryByRole('link', { name: 'Agent team setup guide' })).not.toBeInTheDocument();
        expect(alert).toHaveTextContent('This change touches existing-worker (workchord-existing-worker)');
        expect(alert).toHaveTextContent('give existing-worker (workchord-existing-worker) a new credential reference');
        expect(within(alert).getByRole('button', { name: 'Start recovery for existing-worker (workchord-existing-worker)' })).toBeInTheDocument();
        expect(within(alert).getByText('credential_delivery_uncertain')).toBeInTheDocument();
    });

    it('keeps only the current step label visible on narrow screens while every step keeps its full name', async () => {
        renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        const steps = within(screen.getByRole('list', { name: 'Connection steps' })).getAllByRole('listitem');
        expect(steps.map(item => within(item).getByRole('button').textContent?.trim())).toEqual(['1. Role', '2. Runtime', '3. Model', '4. Review', '5. Connect']);
        const hiddenOnNarrow = steps.map(item => item.querySelector('[data-testid="step-name"]')!.classList.contains('sr-only'));
        expect(hiddenOnNarrow).toEqual([false, true, true, true, true]);
        expect(screen.getByRole('button', { name: '3. Model' })).toBeInTheDocument();
        // The labels return from the small breakpoint up, so desktop is unchanged.
        expect(steps[1].querySelector('[data-testid="step-name"]')).toHaveClass('sm:not-sr-only');
        // The current step keeps a readable color on the hover surface of the dark theme.
        expect(within(steps[0]).getByRole('button')).toHaveClass('hover:text-action-hover');
    });

    it('pads the add-model drawer body like the Models edit drawers', async () => {
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Add a model entry' }));
        expect(within(screen.getByRole('dialog', { name: 'Add a model entry' })).getByTestId('add-model-body')).toHaveClass('p-5');
    });

    it('leaves the drawer title as the only Connect an agent heading when the title is hidden', async () => {
        renderWithProviders(<SlideOverDrawer open title="Connect an agent" onClose={() => undefined}><ConnectAgentSteps showTitle={false} /></SlideOverDrawer>);
        await screen.findByRole('radio', { name: 'Worker' });
        expect(screen.getAllByRole('heading', { name: 'Connect an agent' })).toHaveLength(1);
    });

    it('names the new actor apart from the reusable profile it shares at Review and at the final step', async () => {
        teams.getProfiles.mockResolvedValue([{ seed_key: 'worker-profile', display_name: 'Backend Implementation Agent' } as never]);
        const view = await toReview();
        expect(await screen.findByText('Agent to create')).toBeVisible();
        expect(screen.getByText('Agent to create').nextElementSibling).toHaveTextContent('Codex Worker 1 (workchord-codex-worker-1)');
        expect(screen.getByText('Reusable profile').nextElementSibling).toHaveTextContent('Backend Implementation Agent');
        expect(screen.getByText('Reusable profile').nextElementSibling).toHaveTextContent('Profile key worker-profile');
        expect(screen.getByText('Reusable profile').nextElementSibling).toHaveTextContent('Other agents may use the same profile.');
        await view.user.click(screen.getByRole('button', { name: 'Continue to connect' }));
        expect(screen.getByText(/Create Codex Worker 1 \(workchord-codex-worker-1\)\./)).toBeInTheDocument();
    });

    it('names the same profile name at Review without taking it for the new actor when the profile does not exist yet', async () => {
        const template = structuredClone(current);
        template.workers = [{ ...member('worker', 'backend-worker'), profile_key: 'backend-implementation-agent', display_name: 'Backend Implementation Runtime' }];
        service.getAgentTeamStartingPoints.mockResolvedValue({ current: structuredClone(current), template });
        service.getProfilePresets.mockResolvedValue([{ key: 'backend-implementation-agent', display_name: 'Server Backend Agent' }]);
        const view = await toReview();
        expect(await screen.findByText('Server Backend Agent')).toBeInTheDocument();
        expect(screen.getByText('Agent to create').nextElementSibling).toHaveTextContent('Codex Worker 1 (workchord-codex-worker-1)');
        await view.user.click(screen.getByRole('button', { name: 'Continue to connect' }));
        expect(screen.getByText(/Create Codex Worker 1 \(workchord-codex-worker-1\)\./)).toBeInTheDocument();
        expect(service.getProfilePresets).toHaveBeenCalledTimes(1);
    });

    it('binds a second worker to the exact selected profile in the connection plan', async () => {
        teams.getProfiles.mockResolvedValue([{ id: 42, seed_key: 'backend-engineering', display_name: 'Backend Engineering',
            automation_enabled: true, profile_kind: 'agent', assignment_modes: ['execution'], skills: [], created_at: '', updated_at: '' }]);
        const view = await toReview('catalog-model', 42);
        expect(await screen.findByText('Profile key backend-engineering')).toBeVisible();
        const request = service.planAgentTeamConnection.mock.calls[0][0];
        expect(request.member.profile_key).toBe('backend-engineering');
        await view.user.click(screen.getByRole('button', { name: 'Continue to connect' }));
        expect(screen.getByRole('button', { name: 'Connect agent' })).toBeEnabled();
    });

    it('requires an explicit permanent key before connecting from an existing unkeyed profile', async () => {
        const profile = { id: 42, seed_key: null, display_name: 'Backend Engineering', automation_enabled: true,
            profile_kind: 'agent' as const, assignment_modes: ['execution' as const], skills: [], created_at: '', updated_at: '' };
        teams.getProfiles.mockResolvedValue([profile]);
        const view = renderWithProviders(<ConnectAgentSteps profileId={profile.id} />);
        const bind = await screen.findByRole('button', { name: 'Bind permanent key' });
        expect(bind).toBeDisabled();
        expect(screen.queryByRole('radio', { name: 'Worker' })).toBeNull();
        await view.user.type(within(bind.closest('form')!).getByRole('textbox'), 'backend-engineering');
        teams.getProfiles.mockResolvedValue([{ ...profile, seed_key: 'backend-engineering' }]);
        await view.user.click(bind);
        expect(teams.bindProfileKey).toHaveBeenCalledWith(42, 'backend-engineering');
        expect(await screen.findByRole('radio', { name: 'Worker' })).toBeVisible();
    });

    it('reviews and applies only the new Codex worker', async () => {
        const view = await connect();
        expect(within(screen.getByRole('list', { name: 'Connection steps' })).getAllByRole('listitem').map(item => item.textContent))
            .toEqual(['1. Role', '2. Runtime', '3. Model', '4. Review', '5. Connect']);

        expect(service.validateAgentTeamMaster).not.toHaveBeenCalled();
        expect(service.planAgentTeamMaster).not.toHaveBeenCalled();
        expect(service.applyAgentTeamAction).not.toHaveBeenCalled();
        const [sent] = service.planAgentTeamConnection.mock.calls[0];
        expect(sent).toEqual({
            topology_key: 'team',
            expected_topology_revision: 7,
            member: expect.objectContaining({
                role: 'worker', actor_key: 'codex-worker-1', default_model_binding_key: 'catalog-model', model_binding_keys: ['catalog-model'],
                runtime_ref: 'runtime://codex/codex-worker-1', credential_ref: 'private-sink/codex-worker-1',
                skill_package: current.workers[0].skill_package,
            }),
        });
        expect(service.planAgentTeamConnection).toHaveBeenCalledTimes(1);
        expect(service.applyAgentTeamConnection).toHaveBeenCalledTimes(1);
        expect(service.applyAgentTeamConnection).toHaveBeenCalledWith(sent, expect.objectContaining({ expected_topology_revision: 7 }), 'create-new', expect.any(Object));

        const added = member('worker', 'codex-worker-1');
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(added, { package_acknowledged: true, acknowledgement_state: 'stale', connection_state: 'observed' })] });
        await view.user.click(screen.getByRole('button', { name: 'Check connection' }));
        await waitFor(() => expect(service.getAgentTeamStatus.mock.results.length).toBeGreaterThan(3));
        expect(screen.queryByText('Connected', { exact: true })).not.toBeInTheDocument();
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(added, { package_acknowledged: true, acknowledgement_state: 'current', connection_state: 'observed' })] });
        await view.user.click(screen.getByRole('button', { name: 'Check connection' }));
        expect(await screen.findByText('Connected', { exact: true })).toBeVisible();
    });

    async function changeToPi() {
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.selectOptions(screen.getByRole('combobox', { name: 'Which model will it use?' }), 'catalog-model');
        await view.user.click(screen.getByRole('button', { name: 'Back' }));
        await view.user.click(screen.getByRole('radio', { name: 'Pi with a local model' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        return view;
    }

    it('clears the model chosen for another runtime and keeps Review unavailable until a deliberate choice', async () => {
        await changeToPi();
        expect(screen.getByRole('combobox', { name: 'Which model will it use?' })).toHaveValue('');
        expect(screen.getByRole('button', { name: 'Review change' })).toBeDisabled();
        expect(screen.getByRole('status')).toHaveTextContent('Catalog model, was made for Codex and is not carried over');
        expect(screen.getByRole('status')).toHaveTextContent('does not mark this entry local-first');
    });

    it('states known local-first compatibility from the catalog and never claims more', async () => {
        service.getModelCatalog.mockResolvedValue([{ ...model, provider: 'Ollama', local_first: true }]);
        await changeToPi();
        expect(screen.getByRole('status')).toHaveTextContent('marks this entry as local-first');
        expect(screen.getByRole('status')).toHaveTextContent('does not confirm');
    });

    it('shows the chosen entry\'s last operator verification beside the picker, with a never-verified and an old entry distinct', async () => {
        const recent: AgentModelCatalogEntry = { ...model, key: 'recent', configured_model_alias: 'Recent model', last_verified_at: '2026-11-02T10:00:00Z' };
        const old: AgentModelCatalogEntry = { ...model, id: 2, key: 'old', configured_model_alias: 'Old model', last_verified_at: '2025-03-04T08:00:00Z' };
        const never: AgentModelCatalogEntry = { ...model, id: 3, key: 'never', configured_model_alias: 'Never model', last_verified_at: null };
        service.getModelCatalog.mockResolvedValue([recent, old, never]);
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        const picker = screen.getByRole('combobox', { name: 'Which model will it use?' });
        expect(screen.queryByText(/Last operator verification/)).not.toBeInTheDocument();
        await view.user.selectOptions(picker, 'recent');
        expect(screen.getByText(/Last operator verification/).closest('p')).toHaveTextContent('2026');
        await view.user.selectOptions(picker, 'old');
        expect(screen.getByText(/Last operator verification/).closest('p')).toHaveTextContent('2025');
        await view.user.selectOptions(picker, 'never');
        expect(screen.getByText(/Last operator verification/).closest('p')).toHaveTextContent('Never recorded');
        expect(screen.getByText(/does not show that the provider is available now/)).toBeVisible();
    });

    it('lets an intentional custom configuration be kept, labelled as custom, and reviewed', async () => {
        const view = await changeToPi();
        await view.user.click(screen.getByRole('button', { name: 'Keep Catalog model for Pi with a local model' }));
        expect(screen.getByRole('combobox', { name: 'Which model will it use?' })).toHaveValue('catalog-model');
        expect(screen.getByText(/Custom configuration: you kept Catalog model on purpose/)).toBeVisible();
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        expect(await screen.findByText('Custom: the model was kept after changing runtime')).toBeVisible();
    });

    it('restores the model without a notice when the runtime is changed back to the one it was chosen for', async () => {
        const view = await changeToPi();
        expect(screen.getByRole('status')).toBeVisible();
        await view.user.click(screen.getByRole('button', { name: 'Back' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        expect(screen.getByRole('combobox', { name: 'Which model will it use?' })).toHaveValue('catalog-model');
        expect(screen.queryByRole('status')).not.toBeInTheDocument();
        expect(screen.queryByText(/Custom configuration/)).not.toBeInTheDocument();
    });

    it('clears the custom label when a newly added model is selected', async () => {
        const view = await changeToPi();
        await view.user.click(screen.getByRole('button', { name: 'Keep Catalog model for Pi with a local model' }));
        await view.user.click(screen.getByRole('button', { name: 'Add a model entry' }));
        const drawer = screen.getByRole('dialog', { name: 'Add a model entry' });
        fireEvent.change(within(drawer).getByLabelText(/Stable catalog key/), { target: { value: 'local-model' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured provider/), { target: { value: 'local' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured model alias/), { target: { value: 'Local model' } });
        service.createModelCatalogEntry.mockResolvedValue({ result: { ...model, key: 'local-model' } } as never);
        service.getModelCatalog.mockResolvedValue([model, { ...model, key: 'local-model' }]);
        await view.user.click(within(drawer).getByRole('button', { name: 'Save to workspace catalog' }));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expect(screen.getByRole('combobox', { name: 'Which model will it use?' })).toHaveValue('local-model');
        expect(screen.queryByText(/Custom configuration/)).not.toBeInTheDocument();
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        await screen.findByText('Continue to connect');
        expect(screen.queryByText('Custom: the model was kept after changing runtime')).not.toBeInTheDocument();
    });

    it('names the dropped model with its effort level in the notice and the keep button', async () => {
        service.getModelCatalog.mockResolvedValue([{ ...model, effort: 'medium' }]);
        await changeToPi();
        expect(screen.getByRole('status')).toHaveTextContent('Your earlier choice, Catalog model (Medium), was made for Codex');
        expect(screen.getByRole('button', { name: 'Keep Catalog model (Medium) for Pi with a local model' })).toBeVisible();
    });

    it('restores a kept custom model as a plain choice when the runtime goes back to the one it was chosen for', async () => {
        const view = await changeToPi();
        await view.user.click(screen.getByRole('button', { name: 'Keep Catalog model for Pi with a local model' }));
        await view.user.click(screen.getByRole('button', { name: 'Back' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        expect(screen.getByRole('combobox', { name: 'Which model will it use?' })).toHaveValue('catalog-model');
        expect(screen.queryByRole('status')).not.toBeInTheDocument();
        expect(screen.queryByText(/Custom configuration/)).not.toBeInTheDocument();
    });

    it('shows guidance and the next step, and no code of its own, for a refusal that a server sent without one', async () => {
        service.planAgentTeamConnection.mockRejectedValueOnce(new AxiosError('Conflict', '409', undefined, undefined, {
            status: 409, data: { detail: 'The team is busy' },
        } as never));
        await toReview();
        const alert = await screen.findByRole('alert');
        expect(alert.textContent).not.toBe('');
        expect(within(alert).queryByText('Server code')).not.toBeInTheDocument();
        expect(screen.queryByText('request_failed')).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: 'Review change' })).toBeEnabled();
    });

    it('shows a plain validation error beside the model answer and reveals the server code on demand', async () => {
        service.planAgentTeamConnection.mockRejectedValueOnce(setupConflict('model_catalog_entry_missing', { message: 'Internal diagnostic' }));
        const view = await toReview();
        const alert = await screen.findByRole('alert');
        const stepSection = screen.getByRole('region', { name: '3. Model' });
        expect(stepSection).toContainElement(alert);
        expect(within(stepSection).getByRole('combobox', { name: 'Which model will it use?' })).toHaveValue('catalog-model');
        expect(alert).toHaveTextContent('This model cannot be used. Choose an enabled catalog model.');
        expect(alert).not.toHaveTextContent('Internal diagnostic');
        expect(within(alert).getByText('model_catalog_entry_missing')).not.toBeVisible();
        await view.user.click(within(alert).getByText('Server code'));
        expect(within(alert).getByText('model_catalog_entry_missing')).toBeVisible();
        expect(service.applyAgentTeamConnection).not.toHaveBeenCalled();
    });

    it.each([
        ['role_package_missing', 'needs workchord-reviewer 1.8.0'],
        ['role_package_checksum_mismatch', 'workchord-reviewer 1.8.0 failed verification for'],
    ])('shows the affected reviewer and pinned version when review returns %s', async (code, message) => {
        service.planAgentTeamConnection.mockRejectedValueOnce(setupConflict(code, {
            actor_key: 'codex-verifier-1',
            actor_name: 'workchord-codex-verifier-1',
            display_name: 'Codex Reviewer 1',
            package_name: 'workchord-reviewer',
            package_version: '1.8.0',
        }));
        const view = await toReview('catalog-model', undefined, 'Reviewer');
        const stepSection = await screen.findByRole('region', { name: '1. Role' });
        const alert = within(stepSection).getByRole('alert');
        expect(alert).toHaveTextContent(message);
        expect(alert).toHaveTextContent('Codex Reviewer 1 (workchord-codex-verifier-1)');
        expect(within(alert).getByText(code)).not.toBeVisible();
        await view.user.click(within(alert).getByText('Server code'));
        expect(within(alert).getByText(code)).toBeVisible();
        expect(within(stepSection).getByRole('radio', { name: 'Reviewer' })).toBeChecked();
        expect(service.applyAgentTeamConnection).not.toHaveBeenCalled();
    });

    it('keeps the server-only agent key out of browser storage, URL, console and page and names its exact sink file', async () => {
        const secret = 'pmag_server_only_credential_never_transmitted';
        const serverSink = new Map<string, string>();
        const originalApply = service.applyAgentTeamConnection.getMockImplementation()!;
        service.applyAgentTeamConnection.mockImplementation(async (...args) => {
            serverSink.set('private-sink/codex-worker-1', secret);
            return originalApply(...args);
        });
        const spies = (['log', 'info', 'warn', 'error', 'debug'] as const).map(method => vi.spyOn(console, method));
        const view = await connect();

        expect(serverSink.get('private-sink/codex-worker-1')).toBe(secret);
        const filename = `${createHash('sha256').update('private-sink/codex-worker-1').digest('hex').slice(0, 24)}-codex-worker-1.json`;
        const reference = screen.getByText('Credential folder reference').nextElementSibling;
        expect(reference).toHaveTextContent('private-sink');
        expect(screen.getByText('Credential file').nextElementSibling).toHaveTextContent(filename);
        const snippet = screen.getByLabelText('Codex configuration');
        expect(snippet).toHaveTextContent(`"$WORKCHORD_CREDENTIAL_DIR/${filename}"`);
        expect(snippet).toHaveTextContent("jq -er '.api_key'");
        expect(snippet).toHaveTextContent("WORKCHORD_BASE_URL='https://workchord.example'");
        expect(snippet).toHaveTextContent('https://workchord.example/api/mcp');
        expect(screen.getByText('Skill package to install').nextElementSibling).toHaveTextContent('workchord-worker 1.8.0');

        for (const call of service.applyAgentTeamConnection.mock.calls) expect(JSON.stringify(call)).not.toContain(secret);
        expect(JSON.stringify({ ...localStorage })).not.toContain(secret);
        expect(JSON.stringify({ ...sessionStorage })).not.toContain(secret);
        expect(window.location.href).not.toContain(secret);
        expect(document.documentElement.outerHTML).not.toContain(secret);
        expect(document.documentElement.outerHTML).not.toMatch(/pmag_/);
        expect(JSON.stringify(view.queryClient.getQueryCache().getAll().map(query => query.state.data))).not.toContain(secret);
        for (const spy of spies) expect(JSON.stringify(spy.mock.calls)).not.toContain(secret);
    });

    it('retries an interrupted apply with the same idempotency key and prevents changing the candidate', async () => {
        service.applyAgentTeamConnection.mockRejectedValueOnce(new Error('connection interrupted'));
        const view = await toReview();
        await view.user.click(await screen.findByRole('button', { name: 'Continue to connect' }));
        await view.user.click(screen.getByRole('button', { name: 'Connect agent' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('Retry this same request to get its receipt');
        await view.user.click(screen.getByRole('button', { name: 'Retry connection' }));
        await screen.findByText('Skill package to install');
        expect(service.applyAgentTeamConnection).toHaveBeenCalledTimes(2);
        expect(service.applyAgentTeamConnection.mock.calls[0]).toEqual(service.applyAgentTeamConnection.mock.calls[1]);
        expect(screen.queryByRole('button', { name: 'Back' })).not.toBeInTheDocument();
    });

    it('treats a rejected apply as settled and reviews again with a fresh topology, plan and request', async () => {
        service.applyAgentTeamConnection.mockRejectedValueOnce(new AxiosError('Conflict', '409', undefined, undefined, {
            status: 409, data: { detail: { code: 'agent_team_plan_digest_conflict', message: 'Plan digest is stale' } },
        } as never));
        const view = await toConnect();
        const reviewStep = await screen.findByRole('region', { name: '4. Review' });
        const alert = within(reviewStep).getByRole('alert');
        expect(alert).toHaveTextContent('The team changed while you were reviewing. Review again to get the current plan.');
        expect(alert).not.toHaveTextContent('Plan digest is stale');
        await view.user.click(within(alert).getByText('Server code'));
        expect(within(alert).getByText('agent_team_plan_digest_conflict')).toBeVisible();
        expect(screen.queryByRole('button', { name: 'Retry connection' })).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: '1. Role' })).toBeEnabled();
        expect(screen.getByRole('button', { name: 'Back' })).toBeEnabled();

        const reads = service.getAgentTeamStatus.mock.calls.length;
        service.getAgentTeamStatus.mockResolvedValue({ ...status, topology_revision: 8 });
        service.planAgentTeamConnection.mockImplementation(async request => ({ ...planForConnection(request), plan_digest: 'd'.repeat(64) }));
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        await view.user.click(await screen.findByRole('button', { name: 'Continue to connect' }));
        expect(service.getAgentTeamStatus.mock.calls.length).toBeGreaterThan(reads);
        expect(service.planAgentTeamConnection).toHaveBeenLastCalledWith(expect.objectContaining({ expected_topology_revision: 8 }));
        await view.user.click(screen.getByRole('button', { name: 'Connect agent' }));
        await screen.findByText('Skill package to install');
        expect(service.applyAgentTeamConnection).toHaveBeenCalledTimes(2);
        const [first, second] = service.applyAgentTeamConnection.mock.calls;
        expect(second[1]).toMatchObject({ expected_topology_revision: 8, plan_digest: 'd'.repeat(64) });
        expect(second[3].idempotencyKey).not.toBe(first[3].idempotencyKey);
    });

    it('reviews a fresh candidate without reusing an existing unconfigured declaration', async () => {
        service.applyAgentTeamConnection.mockResolvedValueOnce(blockedReceipt('action_blocked'));
        const view = await toConnect();
        const reviewStep = await screen.findByRole('region', { name: '4. Review' });
        expect(within(reviewStep).getByRole('alert')).toHaveTextContent('The server could not approve this change.');
        expect(within(reviewStep).getByText('action_blocked')).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Retry connection' })).not.toBeInTheDocument();

        // A saved declaration can have the same key even when no actor has been configured.
        const attempted = service.planAgentTeamConnection.mock.calls[0][0].member;
        service.getAgentTeamStartingPoints.mockResolvedValue({ current: { ...current, workers: [...current.workers, attempted] }, template: current });
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(attempted, { configured: false, actor_id: null })] });
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        await screen.findByRole('button', { name: 'Continue to connect' });
        const request = service.planAgentTeamConnection.mock.calls[1][0];
        expect(request).toEqual({
            topology_key: 'team',
            expected_topology_revision: 7,
            member: expect.objectContaining({ actor_key: 'codex-worker-2' }),
        });
    });

    it('stops at an unconfirmed key delivery with recovery guidance instead of an endless retry', async () => {
        service.applyAgentTeamConnection.mockResolvedValueOnce(blockedReceipt('credential_delivery_uncertain'));
        const view = await toConnect();
        const connectStep = await screen.findByRole('region', { name: '5. Connect' });
        const alert = within(connectStep).getByRole('alert');
        expect(alert).toHaveTextContent('Key delivery not confirmed');
        expect(alert).toHaveTextContent('its key file was not confirmed as written to the credential folder');
        expect(alert).toHaveTextContent('Retrying, waiting or checking the connection again will not change that.');
        expect(within(alert).getByText('credential_delivery_uncertain')).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Retry connection' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Connect agent' })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: 'Back' })).not.toBeInTheDocument();
        expect(screen.getByRole('button', { name: '1. Role' })).toBeDisabled();
        expect(service.applyAgentTeamConnection).toHaveBeenCalledTimes(1);

        await view.user.click(within(alert).getByRole('button', { name: 'Open advanced setup' }));
        expect(screen.queryByRole('list', { name: 'Connection steps' })).not.toBeInTheDocument();
        expect(await screen.findByRole('heading', { name: i18n.t('agentTeamSetup.title') })).toBeInTheDocument();
    });

    describe('a member whose key delivery the server could not confirm', () => {
        const blockedSpec: AgentTeamMemberSpec = { ...member('worker', 'codex-worker-1'), runtime_ref: 'runtime://codex/codex-worker-1' };
        const waitingSpec: AgentTeamMemberSpec = { ...member('worker', 'codex-worker-2'), runtime_ref: 'runtime://codex/codex-worker-2' };
        const blockedLabel = 'codex-worker-1 (workchord-codex-worker-1) · Worker · Codex';
        // The persisted state the server keeps after an unconfirmed delivery: disabled, delivery uncertain, never acknowledged.
        const blockedStatus = (overrides: Partial<AgentTeamMemberStatus> = {}) => memberStatus(blockedSpec, {
            lifecycle_state: 'disabled', enabled: false, credential_delivery_state: 'uncertain',
            blocker_codes: ['credential_delivery_uncertain', 'role_package_not_acknowledged', 'actor_not_active'], ...overrides,
        });
        const prepare = (overrides: Partial<AgentTeamMemberStatus> = {}) => {
            service.getAgentTeamStartingPoints.mockResolvedValue({
                current: { ...structuredClone(current), workers: [...current.workers, blockedSpec, waitingSpec] }, template: structuredClone(current),
            });
            service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [blockedStatus(overrides), memberStatus(waitingSpec, { lifecycle_state: 'onboarding', enabled: false })] });
        };
        const Host = () => {
            const [params, setParams] = useSearchParams();
            return <>
                <output data-testid="address">{params.get('actor') ?? 'none'}</output>
                <ConnectAgentSteps selectedActor={params.get('actor')} onSelectActor={(key, options) => setParams(key ? { tab: 'connect', actor: key } : { tab: 'connect' }, { replace: options?.replace })} />
            </>;
        };
        const HistoryBack = () => {
            const navigate = useNavigate();
            const location = useLocation();
            return <><button type="button" onClick={() => navigate(-1)}>history back</button><output data-testid="path">{location.pathname}</output></>;
        };

        const blockedName = 'codex-worker-1 (workchord-codex-worker-1)';

        it('lets a new agent be reviewed beside it and names it in a warning with its recovery', async () => {
            prepare();
            service.planAgentTeamConnection.mockImplementation(async request => ({
                ...planForConnection(request),
                warnings: [{ code: 'credential_delivery_uncertain', actor_key: blockedSpec.actor_key, actor_name: blockedSpec.actor_name, display_name: blockedSpec.display_name }],
            }));
            const view = await toReview();
            const warning = await screen.findByTestId('connect-delivery-warning');
            expect(warning).toHaveAttribute('role', 'status');
            expect(warning).toHaveTextContent(`The key delivery for ${blockedName} is still unconfirmed.`);
            expect(within(screen.getByRole('region', { name: '4. Review' })).queryByRole('alert')).not.toBeInTheDocument();
            expect(screen.getByRole('button', { name: 'Continue to connect' })).toBeEnabled();
            await view.user.click(within(warning).getByRole('button', { name: `Start recovery for ${blockedName}` }));
            expect(await screen.findByRole('heading', { name: i18n.t('agentTeamSetup.title') })).toBeInTheDocument();
            // Advanced setup opens with that member's plan prepared, its credential reference the only change.
            await waitFor(() => expect(service.planAgentTeamMaster.mock.calls.some(([manifest]) => (
                [manifest.controller, ...manifest.workers, ...manifest.verifiers].find(item => item.actor_key === blockedSpec.actor_key)?.credential_ref
                !== blockedSpec.credential_ref
            ))).toBe(true));
        });

        it('names it and its recovery, in English and Russian, when the new agent would take over its references', async () => {
            prepare();
            service.planAgentTeamConnection.mockRejectedValueOnce(setupConflict('credential_delivery_uncertain', {
                actor_key: blockedSpec.actor_key, actor_name: blockedSpec.actor_name, display_name: blockedSpec.display_name,
                package_name: blockedSpec.skill_package.name, package_version: blockedSpec.skill_package.version,
            }));
            await toReview();
            const alert = within(await screen.findByRole('region', { name: '4. Review' })).getByRole('alert');
            expect(alert).toHaveTextContent(`This change touches ${blockedName}, whose key delivery is unconfirmed`);
            expect(alert).toHaveTextContent(`give ${blockedName} a new credential reference`);
            expect(within(alert).getByRole('button', { name: `Start recovery for ${blockedName}` })).toBeInTheDocument();
            try {
                await ensureLanguageResources('ru');
                await act(async () => { await i18n.changeLanguage('ru'); });
                const translated = within(await screen.findByRole('region', { name: '4. Проверка' })).getByRole('alert');
                expect(translated).toHaveTextContent(`Это изменение затрагивает «${blockedName}»`);
                expect(translated).toHaveTextContent(`задайте для «${blockedName}» новую ссылку на учётные данные`);
                expect(within(translated).getByRole('button', { name: `Начать восстановление для «${blockedName}»` })).toBeInTheDocument();
            } finally {
                await act(async () => { await i18n.changeLanguage('en'); });
            }
        });

        it.each([
            ['a disabled member with an uncertain delivery', {}],
            ['a member that is not disabled yet', { lifecycle_state: 'onboarding' as const }],
            ['a member whose delivery never completed', { credential_delivery_state: 'pending' as const, lifecycle_state: 'configured' as const }],
        ])('offers %s the recovery in Advanced on return, not a handoff to resume', async (_name, overrides) => {
            prepare(overrides);
            const view = renderWithProviders(<ConnectAgentSteps />);
            const recovery = await screen.findByRole('region', { name: 'Agents that need recovery' });
            expect(within(recovery).getByText(blockedLabel)).toBeVisible();
            expect(within(recovery).getByText('Key delivery not confirmed')).toBeVisible();
            expect(recovery).toHaveTextContent('Retrying, waiting or checking the connection again will not change that.');
            expect(recovery).toHaveTextContent('run the dry run and confirm the credential replacement it offers for this member');
            expect(screen.queryByRole('button', { name: `Resume ${blockedLabel}` })).not.toBeInTheDocument();
            expect(screen.queryByRole('button', { name: 'Check connection' })).not.toBeInTheDocument();
            // An ordinary waiting actor keeps its normal flow beside it.
            await view.user.click(screen.getByRole('button', { name: 'Resume codex-worker-2 (workchord-codex-worker-2) · Worker · Codex' }));
            expect(await screen.findByText('Waiting for the runtime acknowledgement', { selector: '[role="status"]' })).toBeVisible();
            expect(screen.getByRole('button', { name: 'Check connection' })).toBeVisible();
            expect(screen.queryByRole('region', { name: 'Agents that need recovery' })).not.toBeInTheDocument();
        });

        it('keeps the new-connection entry above the recovery list, which scrolls in its own bounded box', async () => {
            prepare();
            renderWithProviders(<ConnectAgentSteps />);
            const recovery = await screen.findByRole('region', { name: 'Agents that need recovery' });
            const entry = screen.getByTestId('connect-entry');
            const after = (a: Element, b: Element) => Boolean(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
            expect(after(entry, recovery)).toBe(true);
            expect(within(entry).getByRole('button', { name: 'Connect a new agent' })).toBeVisible();
            expect(within(recovery).getByTestId('connect-recovery-list')).toHaveClass('max-h-64', 'overflow-y-auto', 'p-1');
        });

        it('opens Advanced from the recovery entry', async () => {
            prepare();
            const view = renderWithProviders(<ConnectAgentSteps />);
            const recovery = await screen.findByRole('region', { name: 'Agents that need recovery' });
            await view.user.click(within(recovery).getByRole('button', { name: 'Open advanced setup' }));
            expect(await screen.findByRole('heading', { name: i18n.t('agentTeamSetup.title') })).toBeInTheDocument();
        });

        it('shows the same cause and recovery as the immediate failure', async () => {
            service.applyAgentTeamConnection.mockResolvedValueOnce(blockedReceipt('credential_delivery_uncertain'));
            const first = await toConnect();
            const immediate = within(await screen.findByRole('region', { name: '5. Connect' })).getByRole('alert').querySelector('[data-connection-state]');
            expect(immediate).toHaveAttribute('data-connection-state', 'delivery_unconfirmed');
            const immediateText = immediate!.textContent;
            first.unmount();

            prepare();
            renderWithProviders(<ConnectAgentSteps />);
            const recovery = await screen.findByRole('region', { name: 'Agents that need recovery' });
            const resumed = recovery.querySelector('[data-connection-state]');
            expect(resumed).toHaveAttribute('data-connection-state', 'delivery_unconfirmed');
            expect(resumed!.textContent).toBe(immediateText);
            expect(within(recovery).getByRole('button', { name: 'Open advanced setup' })).toBeVisible();
        });

        it('does not list a member that is only disabled, and opens no handoff for an address that names it', async () => {
            const retiredSpec: AgentTeamMemberSpec = { ...member('worker', 'codex-worker-3'), runtime_ref: 'runtime://codex/codex-worker-3' };
            service.getAgentTeamStartingPoints.mockResolvedValue({
                current: { ...structuredClone(current), workers: [...current.workers, retiredSpec, waitingSpec] }, template: structuredClone(current),
            });
            service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [
                memberStatus(retiredSpec, { lifecycle_state: 'disabled', enabled: false, package_acknowledged: true, acknowledgement_state: 'current' }),
                memberStatus(waitingSpec, { lifecycle_state: 'onboarding', enabled: false }),
            ] });
            const view = renderWithProviders(<><Host /><HistoryBack /></>, { initialEntries: ['/elsewhere', '/team?tab=connect&actor=codex-worker-3'] });
            expect(await screen.findByText(/no longer waiting to be connected/)).toBeVisible();
            await waitFor(() => expect(screen.getByTestId('address')).toHaveTextContent('none'));
            expect(screen.queryByText('Credential file')).not.toBeInTheDocument();
            expect(screen.queryByRole('region', { name: 'Agents that need recovery' })).not.toBeInTheDocument();
            expect(screen.queryByRole('button', { name: /^Resume codex-worker-3/ })).not.toBeInTheDocument();
            expect(screen.getByRole('button', { name: 'Resume codex-worker-2 (workchord-codex-worker-2) · Worker · Codex' })).toBeVisible();
            // The address was replaced, so Back leaves Connect instead of returning to the disabled member.
            await view.user.click(screen.getByRole('button', { name: 'history back' }));
            await waitFor(() => expect(screen.getByTestId('path')).toHaveTextContent('/elsewhere'));
        });

        it('turns an address that names the member into its recovery entry instead of a handoff', async () => {
            prepare();
            renderWithProviders(<Host />, { initialEntries: ['/team?tab=connect&actor=codex-worker-1'] });
            const entry = await screen.findByText(blockedLabel);
            await waitFor(() => expect(entry).toHaveFocus());
            await waitFor(() => expect(screen.getByTestId('address')).toHaveTextContent('none'));
            expect(screen.queryByText('Credential file')).not.toBeInTheDocument();
            expect(screen.queryByText(/no longer waiting to be connected/)).not.toBeInTheDocument();
        });
    });

    it('lets the guided flow connect a PM that the team declares but never configured', async () => {
        const configured = memberStatus(current.workers[0]);
        service.getAgentTeamStatus.mockResolvedValue({
            ...status, members: [memberStatus(current.controller, { configured: false, actor_id: null }), configured, memberStatus(current.verifiers[0])],
        });
        const view = renderWithProviders(<ConnectAgentSteps />);
        await view.user.click(await screen.findByRole('radio', { name: 'PM' }));
        expect(screen.queryByTestId('pm-unavailable')).not.toBeInTheDocument();
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.selectOptions(screen.getByRole('combobox', { name: 'Which model will it use?' }), 'catalog-model');
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        expect(await screen.findByText('This connects primary-pm, the team’s declared PM.')).toBeVisible();
        const [sent] = service.planAgentTeamConnection.mock.calls[0];
        expect(sent.member).toMatchObject({
            role: 'pm', actor_key: current.controller.actor_key, actor_name: current.controller.actor_name,
            skill_package: { name: 'workchord-pm' },
        });
        await view.user.click(screen.getByRole('button', { name: 'Continue to connect' }));
        await view.user.click(screen.getByRole('button', { name: 'Connect agent' }));
        await screen.findByText('Skill package to install');
        expect(service.applyAgentTeamConnection).toHaveBeenCalledWith(sent, expect.anything(), 'create-new', expect.any(Object));
    });

    it('counts a PM as present only when it is configured or not reported as pending', () => {
        const pending = { ...status, members: [memberStatus(current.controller, { configured: false })] };
        expect(hasPM(current, pending)).toBe(false);
        expect(hasPM(current, { ...status, members: [memberStatus(current.controller)] })).toBe(true);
        expect(hasPM(current, status)).toBe(true);
        expect(hasPM(null, status)).toBe(false);
        expect(hasPM(null, { ...status, members: [memberStatus(current.controller)] })).toBe(true);
    });

    it('names the PM the team already has when PM is not offered', async () => {
        renderWithProviders(<ConnectAgentSteps />);
        expect(await screen.findByRole('radio', { name: 'Worker' })).toBeVisible();
        expect(screen.queryByRole('radio', { name: 'PM' })).not.toBeInTheDocument();
        expect(screen.getByTestId('pm-unavailable')).toHaveTextContent(`This team already has a PM: ${current.controller.display_name} (${current.controller.actor_name})`);
    });

    it('can review a new PM when the team already has a configured primary', async () => {
        service.getAgentTeamStatus.mockResolvedValue({ ...status, members: [memberStatus(current.controller, { primary_pm: true })] });
        const view = renderWithProviders(<ConnectAgentSteps />);
        await view.user.click(await screen.findByRole('radio', { name: 'Add another PM' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.selectOptions(screen.getByRole('combobox', { name: 'Which model will it use?' }), 'catalog-model');
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));

        expect(await screen.findByRole('button', { name: 'Continue to connect' })).toBeEnabled();
        const [request] = service.planAgentTeamConnection.mock.calls[0];
        expect(request).toMatchObject({ additional_pm: true, member: { role: 'pm' } });
        expect(request.member.actor_key).not.toBe(current.controller.actor_key);
    });

    it('reads the current PM from the status first, then from a manifest controller that is not pending', () => {
        expect(currentPM(null, status)).toBeNull();
        expect(currentPM(current, { ...status, members: [memberStatus(current.controller, { configured: false })] })).toBeNull();
        expect(currentPM(current, status)).toEqual({ displayName: current.controller.display_name, actorName: current.controller.actor_name });
        expect(currentPM(null, { ...status, members: [memberStatus(current.controller, { display_name: 'Lead', actor_name: 'lead' })] }))
            .toEqual({ displayName: 'Lead', actorName: 'lead' });
    });

    it('offers PM only while the team has no PM and adds a catalog entry in a drawer', async () => {
        service.getAgentTeamStartingPoints.mockResolvedValue({ current: null, template: current });
        const view = renderWithProviders(<ConnectAgentSteps />);
        expect(await screen.findByRole('radio', { name: 'PM' })).toBeVisible();
        expect(screen.getByText('Plans the work, assigns it and keeps the team moving.')).toBeVisible();
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Add a model entry' }));
        const drawer = screen.getByRole('dialog', { name: 'Add a model entry' });
        fireEvent.change(within(drawer).getByLabelText(/Stable catalog key/), { target: { value: 'local-model' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured provider/), { target: { value: 'local' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured model alias/), { target: { value: 'Local model' } });
        service.createModelCatalogEntry.mockResolvedValue({ result: { ...model, key: 'local-model' } } as never);
        service.getModelCatalog.mockResolvedValue([model, { ...model, key: 'local-model' }]);
        await view.user.click(within(drawer).getByRole('button', { name: 'Save to workspace catalog' }));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expect(service.createModelCatalogEntry).toHaveBeenCalledWith(expect.objectContaining({ key: 'local-model', provider: 'local' }), expect.any(Object));
        expect(screen.getByRole('combobox', { name: 'Which model will it use?' })).toHaveValue('local-model');
    });

    it('states the workspace save scope before saving and confirms the saved entry after the drawer closes', async () => {
        service.getModelCatalog.mockResolvedValue([]);
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Add a model entry' }));
        const drawer = screen.getByRole('dialog', { name: 'Add a model entry' });
        expect(within(drawer).getByText(/shared catalog entry for this workspace right away/)).toBeVisible();
        expect(within(drawer).getByText(/stays in Team › Models even if you cancel this connection/)).toBeVisible();
        fireEvent.change(within(drawer).getByLabelText(/Stable catalog key/), { target: { value: 'local-model' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured provider/), { target: { value: 'local' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured model alias/), { target: { value: 'Local model' } });
        service.createModelCatalogEntry.mockResolvedValue({ result: { ...model, key: 'local-model' } } as never);
        service.getModelCatalog.mockResolvedValue([{ ...model, key: 'local-model' }]);
        await view.user.click(within(drawer).getByRole('button', { name: 'Save to workspace catalog' }));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expect(screen.getByRole('status')).toHaveTextContent('Saved “local-model” to the workspace catalog. It stays in Team › Models even if you cancel this connection.');
    });

    it('names the reasoning tiers and offers the same Effort choices as Models in the drawer', async () => {
        service.getModelCatalog.mockResolvedValue([]);
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Add a model entry' }));
        const drawer = screen.getByRole('dialog', { name: 'Add a model entry' });
        const tier = within(drawer).getByRole('combobox', { name: /Reasoning tier/ });
        expect(within(tier).getAllByRole('option').map(option => option.textContent)).toEqual(['Routine (1)', 'Standard (2)', 'Advanced (3)']);
        const effort = within(drawer).getByRole('combobox', { name: /Effort/ });
        expect(effort).toHaveValue('unknown');
        expect(within(effort).getAllByRole('option').map(option => option.getAttribute('value'))).toEqual(
            ['unknown', 'low', 'medium', 'high', 'xhigh', 'max'],
        );
        fireEvent.change(within(drawer).getByLabelText(/Stable catalog key/), { target: { value: 'local-model' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured provider/), { target: { value: 'local' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured model alias/), { target: { value: 'Local model' } });
        fireEvent.change(tier, { target: { value: '3' } });
        fireEvent.change(effort, { target: { value: 'high' } });
        service.createModelCatalogEntry.mockResolvedValue({ result: { ...model, key: 'local-model' } } as never);
        service.getModelCatalog.mockResolvedValue([{ ...model, key: 'local-model' }]);
        await view.user.click(within(drawer).getByRole('button', { name: 'Save to workspace catalog' }));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expect(service.createModelCatalogEntry).toHaveBeenCalledWith(expect.objectContaining({ reasoning_tier: 3, effort: 'high' }), expect.any(Object));
    });

    it('creates no catalog entry when the drawer is canceled', async () => {
        service.getModelCatalog.mockResolvedValue([]);
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Add a model entry' }));
        const drawer = screen.getByRole('dialog', { name: 'Add a model entry' });
        fireEvent.change(within(drawer).getByLabelText(/Stable catalog key/), { target: { value: 'local-model' } });
        await view.user.click(within(drawer).getByRole('button', { name: i18n.t('surfaces.slideOver.close') }));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expect(service.createModelCatalogEntry).not.toHaveBeenCalled();
        expect(screen.queryByRole('status')).not.toBeInTheDocument();
    });

    it.each([
        [401, 'The server refused this change for the current session, so the model was not added. Turn on the admin view, then add it again.'],
        [403, 'The server refused this change for the current session, so the model was not added. Turn on the admin view, then add it again.'],
        [409, 'Could not add this model. Use a unique lowercase catalog key and check the provider and model alias.'],
        [422, 'Could not add this model. Use a unique lowercase catalog key and check the provider and model alias.'],
        [503, 'The server could not add this model right now. Try again.'],
    ])('names why a model entry was not added after a %i answer', async (code, message) => {
        service.getModelCatalog.mockResolvedValue([]);
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Add a model entry' }));
        const drawer = screen.getByRole('dialog', { name: 'Add a model entry' });
        fireEvent.change(within(drawer).getByLabelText(/Stable catalog key/), { target: { value: 'local-model' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured provider/), { target: { value: 'local' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured model alias/), { target: { value: 'Local model' } });
        service.createModelCatalogEntry.mockRejectedValueOnce(new AxiosError('Refused', String(code), undefined, undefined, {
            status: code, data: { detail: 'Server detail' },
        } as never));
        await view.user.click(within(drawer).getByRole('button', { name: 'Save to workspace catalog' }));
        expect(await within(drawer).findByRole('alert')).toHaveTextContent(message);
    });

    it('accepts an admin-key receipt that names no agent actor', async () => {
        service.getModelCatalog.mockResolvedValue([]);
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Add a model entry' }));
        const drawer = screen.getByRole('dialog', { name: 'Add a model entry' });
        fireEvent.change(within(drawer).getByLabelText(/Stable catalog key/), { target: { value: 'local-model' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured provider/), { target: { value: 'local' } });
        fireEvent.change(within(drawer).getByLabelText(/Configured model alias/), { target: { value: 'Local model' } });
        const added = { ...model, key: 'local-model' };
        service.createModelCatalogEntry.mockResolvedValueOnce({
            operation: 'model_catalog.create', actor_id: null, target_type: 'model_catalog', target_id: added.id,
            idempotency_key: 'operator-create', rationale: 'Add model local-model to connect an agent.', correlation_id: 'operator-create',
            authoritative_revision: 1, invalidated_assignment_ids: [], audit_event_ids: [1], result: added,
        });
        service.getModelCatalog.mockResolvedValue([added]);
        await view.user.click(within(drawer).getByRole('button', { name: 'Save to workspace catalog' }));
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expect(screen.getByRole('combobox', { name: 'Which model will it use?' })).toHaveValue('local-model');
    });

    it('reviews the saved manifest, applies a change and shows the updated diagnostics', async () => {
        service.getAgentTeamStatus.mockResolvedValue({ ...status, steps: AGENT_TEAM_STEP_DEFINITIONS.map(({ id }) => ({ id, state: 'todo', blocker_codes: [], next_action: null })) });
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: 'Worker' });
        await view.user.click(screen.getByText(i18n.t('agentTeamSetup.connect.advanced')));
        expect(screen.queryByRole('list', { name: 'Connection steps' })).not.toBeInTheDocument();

        const diagnostics = await screen.findByText(i18n.t('agentTeamSetup.diagnostics'), { selector: 'summary' });
        expect(diagnostics.closest('details')).not.toHaveAttribute('open');
        await view.user.click(diagnostics);
        const rail = await screen.findByRole('region', { name: i18n.t('agentTeamSetup.readinessTitle') });
        const railSteps = () => within(rail).getAllByRole('list')
            .filter(list => list.hasAttribute('aria-labelledby'))
            .flatMap(list => within(list).getAllByRole('listitem'));
        await waitFor(() => expect(railSteps()).toHaveLength(7));
        AGENT_TEAM_STEP_DEFINITIONS.forEach((definition, index) => {
            expect(railSteps()[index]).toHaveTextContent(i18n.t(definition.titleKey));
            expect(railSteps()[index]).toHaveTextContent(i18n.t('agentTeamSetup.stepStates.todo'));
        });

        await view.user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        await waitFor(() => expect(service.validateAgentTeamMaster).toHaveBeenCalledWith(current));
        await waitFor(() => expect(service.planAgentTeamMaster).toHaveBeenCalledWith(current, 7, 'team'));
        const apply = await screen.findByRole('button', { name: i18n.t('agentTeamSetup.applyActionFor', {
            action: i18n.t('agentTeamSetup.operations.createMember'), actionId: 'create-new', actor: 'existing-worker',
        }) });
        expect(apply).toBeDisabled();
        await view.user.type(screen.getByRole('textbox', { name: i18n.t('agentTeamSetup.rationale') }), 'Connect the reviewed team members');
        service.getAgentTeamStatus.mockResolvedValue({
            ...status, runtime_ready: true, topology_state: 'runtime_ready', topology_revision: 8,
            steps: AGENT_TEAM_STEP_DEFINITIONS.map(({ id }) => ({ id, state: 'done', blocker_codes: [], next_action: null })),
        });
        expect(apply).toBeEnabled();
        await view.user.click(apply);
        await waitFor(() => expect(service.applyAgentTeamAction).toHaveBeenCalledWith(
            current, expect.objectContaining({ plan_digest: 'b'.repeat(64) }), 'create-new', false,
            expect.objectContaining({ rationale: 'Connect the reviewed team members' }),
        ));

        const progress = await within(rail).findByRole('progressbar');
        await waitFor(() => expect(progress).toHaveAttribute('aria-valuenow', '7'));
        expect(progress).toHaveAttribute('aria-valuemax', '7');
        expect(railSteps()).toHaveLength(7);
        for (const step of railSteps()) expect(step).toHaveTextContent(i18n.t('agentTeamSetup.stepStates.done'));
    });

    it('reads the sink file in the configuration for every runtime and never embeds a key', () => {
        for (const runtime of ['codex', 'claude-code', 'antigravity', 'pi', 'other'] as const) {
            const snippet = runtimeSnippet(runtime, current.server_url, 'member.json');
            expect(snippet).toContain(`jq -er '.api_key' "$WORKCHORD_CREDENTIAL_DIR/member.json"`);
            expect(snippet).toContain("WORKCHORD_BASE_URL='https://workchord.example'");
            expect(snippet).not.toMatch(/AGENT_API_KEY=['"]?[a-z]/i);
        }
    });

    it('points the Claude Code and Antigravity instructions at the generated adapter', () => {
        expect(runtimeSnippet('claude-code', current.server_url, 'member.json'))
            .toContain('--plugin-dir /path/to/WorkChord/adapters/claude-code/workchord-agent-roles');
        expect(runtimeSnippet('antigravity', current.server_url, 'member.json'))
            .toContain('adapters/antigravity/workchord-agent-roles/skills');
        expect(runtimeSnippet('antigravity', current.server_url, 'member.json')).toContain('<workspace>/.agents/skills');
    });
});

/** What a browser does with the focus of a control it disables: it goes to the page body. */
const dropFocus = () => {
    const spot = document.body.appendChild(document.createElement('button'));
    spot.focus();
    spot.remove();
};
/** The text a person reads without opening a disclosure. */
const primaryText = (element: HTMLElement) => {
    const copy = element.cloneNode(true) as HTMLElement;
    copy.querySelectorAll('details').forEach(details => details.remove());
    return copy.textContent ?? '';
};

describe('Connect agent steps, a refused request', () => {
    afterEach(async () => { await act(async () => { await i18n.changeLanguage('en'); }); });

    const text = (key: string, options?: Record<string, unknown>) => i18n.t(`agentTeamSetup.${key}`, options ?? {}) as string;
    const answered = (code: number, data: unknown) => new AxiosError('Refused', 'ERR_BAD_REQUEST', undefined, undefined, { status: code, data } as never);
    const coded = (code: string, extra: Record<string, unknown> = {}, statusCode = 409) => answered(statusCode, { detail: { code, message: 'Said in English', ...extra } });
    const proxyPage = () => answered(502, '<html><body>Bad Gateway</body></html>');
    const noAnswer = () => new AxiosError('Network Error', 'ERR_NETWORK', undefined, {});

    const inLanguage = async (language: 'en' | 'ru') => {
        await ensureLanguageResources('ru');
        await act(async () => { await i18n.changeLanguage(language); });
    };
    const fillAnswers = async () => {
        const view = renderWithProviders(<ConnectAgentSteps />);
        await screen.findByRole('radio', { name: text('connect.roles.worker.name') });
        await view.user.click(screen.getByRole('button', { name: text('connect.continue') }));
        await view.user.click(screen.getByRole('radio', { name: 'Codex' }));
        await view.user.click(screen.getByRole('button', { name: text('connect.continue') }));
        await view.user.selectOptions(screen.getByRole('combobox'), 'catalog-model');
        return view;
    };
    const review = () => screen.getByRole('button', { name: text('connect.review') });

    const refusals = [
        { name: 'a known code', error: () => coded('agent_team_member_has_live_work'), lines: ['refusals.agent_team_member_has_live_work.label', 'refusals.agent_team_member_has_live_work.recovery'], code: 'agent_team_member_has_live_work' },
        { name: 'a code the page does not know', error: () => coded('agent_team_newer_revision_conflict'), lines: ['requestFailure.unknownCode'], code: 'agent_team_newer_revision_conflict' },
        { name: 'a proxy error page', error: proxyPage, lines: ['requestFailure.unavailable'], code: null },
        { name: 'no answer', error: noAnswer, lines: ['requestFailure.noAnswer'], code: null },
        { name: 'a server without codes', error: () => answered(409, { detail: 'Said in English' }), lines: ['requestFailure.refused'], code: null },
    ] as const;

    it.each((['en', 'ru'] as const).flatMap(language => refusals.map(refusal => ({ language, ...refusal }))))(
        'says in $language what happened to a review refused with $name, and keeps the answers and focus',
        async ({ language, error, lines, code }) => {
            await inLanguage(language);
            service.planAgentTeamConnection.mockImplementation(async () => { dropFocus(); throw error(); });
            const view = await fillAnswers();

            await view.user.click(review());

            const alert = await screen.findByRole('alert');
            for (const line of lines) expect(within(alert).getByText(text(line))).toBeVisible();
            expect(primaryText(alert)).not.toContain('Said in English');
            if (code) {
                expect(primaryText(alert)).not.toContain(code);
                expect(within(alert).getByText(code)).not.toBeVisible();
            }
            // The refusal moved the page to Review; sent again from there, it leaves focus on the button that sent it.
            await view.user.click(review());
            await waitFor(() => expect(service.planAgentTeamConnection).toHaveBeenCalledTimes(2));
            await waitFor(() => expect(review()).toHaveFocus());
            await view.user.click(screen.getByRole('button', { name: text('connect.back') }));
            expect(screen.getByRole('combobox')).toHaveValue('catalog-model');
            await view.user.click(screen.getByRole('button', { name: text('connect.back') }));
            expect(screen.getByRole('radio', { name: 'Codex' })).toBeChecked();
        });

    it.each(['en', 'ru'] as const)('words each rule a refused connection names, in %s', async language => {
        await inLanguage(language);
        service.planAgentTeamConnection.mockRejectedValue(coded('agent_team_connect_manifest_conflict', {
            errors: [{ type: 'value_error', loc: ['manifest'], msg: 'Value error, English', code: 'too_many_members', params: { maximum: 100 } }],
        }));
        const view = await fillAnswers();

        await view.user.click(review());

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(text('refusals.agent_team_connect_manifest_conflict.label'))).toBeVisible();
        expect(within(alert).getByText(text('schemaErrors.rules.too_many_members', { maximum: 100 }))).toBeVisible();
        expect(primaryText(alert)).not.toMatch(/too_many_members|English/);
    });

    it.each([
        ['a 422', () => answered(422, { detail: [{ type: 'value_error', loc: ['body', 'team_display_name'], msg: 'Value error, English', code: 'team_name_invalid', params: { maximum: 255 } }] })],
        ['a 400', () => coded('agent_validation_error', { errors: [{ type: 'value_error', loc: [], msg: 'English', code: 'team_name_invalid', params: { maximum: 255 } }] }, 400)],
    ])('words a rule that %s names and keeps its code in a disclosure', async (_name, error) => {
        service.planAgentTeamConnection.mockRejectedValue(error());
        const view = await fillAnswers();

        await view.user.click(review());

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(text('schemaErrors.rules.team_name_invalid', { maximum: 255 }))).toBeVisible();
        expect(primaryText(alert)).not.toMatch(/team_name_invalid|agent_validation_error|English/);
        expect(within(alert).getByText('team_name_invalid')).not.toBeVisible();
    });

    it.each(['en', 'ru'] as const)('says what each blocker of a returned plan means, in %s', async language => {
        await inLanguage(language);
        service.planAgentTeamConnection.mockImplementation(async request => ({ ...planForConnection(request), blocker_codes: ['member_has_live_work'] }));
        const view = await fillAnswers();

        await view.user.click(review());

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(text('codes.member_has_live_work.label'))).toBeVisible();
        expect(within(alert).getByText('member_has_live_work')).not.toBeVisible();
    });

    it.each([
        ['create_action_unavailable', () => service.planAgentTeamConnection.mockImplementation(async request => ({ ...planForConnection(request), actions: [] })), 'connect.issues.other'],
        ['role_unavailable', () => service.getAgentTeamStartingPoints
            .mockResolvedValueOnce({ current: structuredClone(current), template: structuredClone(current) })
            .mockResolvedValue({ current: structuredClone(current), template: { ...structuredClone(current), workers: [] } }), 'connect.issues.role'],
    ])('keeps its own name %s out of the server codes', async (name, arrange, sentence) => {
        arrange();
        const view = await fillAnswers();

        await view.user.click(review());

        await waitFor(() => expect(screen.getAllByRole('alert').map(alert => alert.textContent).join(' ')).toContain(text(sentence)));
        expect(screen.queryByText(name)).not.toBeInTheDocument();
        expect(screen.queryByText(text('connect.serverCode'))).not.toBeInTheDocument();
    });

    it('words a refused connection and keeps the answers', async () => {
        service.applyAgentTeamConnection.mockRejectedValue(coded('agent_team_actor_revision_conflict'));
        const view = await toConnect();

        const step = await screen.findByRole('region', { name: '4. Review' });
        const alert = within(step).getByRole('alert');
        expect(within(alert).getByText(text('refusals.agent_team_actor_revision_conflict.label'))).toBeVisible();
        expect(primaryText(alert)).not.toContain('agent_team_actor_revision_conflict');
        await view.user.click(screen.getByRole('button', { name: text('connect.back') }));
        expect(screen.getByRole('combobox')).toHaveValue('catalog-model');
    });

    it.each([['no answer', noAnswer], ['a proxy error page', proxyPage]] as const)('says the outcome is unknown after %s and keeps focus on the retry', async (_name, error) => {
        service.applyAgentTeamConnection.mockImplementation(async () => { dropFocus(); throw error(); });

        await toConnect();

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(text('connect.issues.applyUnconfirmed'))).toBeVisible();
        await waitFor(() => expect(screen.getByRole('button', { name: text('connect.retry') })).toHaveFocus());
    });

    it.each([['no answer', noAnswer, 'requestFailure.noAnswer'], ['a proxy error page', proxyPage, 'requestFailure.unavailable']] as const)(
        'says that the team could not be read after %s', async (_name, error, line) => {
            service.getAgentTeamStatus.mockRejectedValue(error());

            renderWithProviders(<ConnectAgentSteps />);

            const alert = await screen.findByRole('alert');
            expect(within(alert).getByText(text(line))).toBeVisible();
        });
    const reasonItem = (type: string) => ({ type, loc: ['header', 'X-Agent-Rationale'], msg: 'Said in English' });
    const reasonRefusals = [
        { name: 'an empty reason', error: () => coded('agent_validation_error', { errors: [reasonItem('string_too_short')] }, 400), line: 'requestFailure.reasonNotReceived' },
        { name: 'a missing reason header', error: () => answered(422, { detail: [reasonItem('missing')] }), line: 'requestFailure.reasonNotReceived' },
        { name: 'a reason it cannot read', error: () => coded('agent_rationale_malformed', {}, 400), line: 'refusals.agent_rationale_malformed.label' },
        { name: 'an unusable character', error: () => coded('agent_rationale_unprintable', {}, 400), line: 'refusals.agent_rationale_unprintable.label' },
    ] as const;

    it.each((['en', 'ru'] as const).flatMap(language => reasonRefusals.map(refusal => ({ language, ...refusal }))))(
        'says in $language what $name means for a connection', async ({ language, error, line }) => {
            // The answer is chosen in English; the page words the refusal in the language in use.
            service.applyAgentTeamConnection.mockImplementation(async () => {
                await inLanguage(language);
                throw error();
            });
            await toConnect();

            const alert = await screen.findByRole('alert');
            expect(await within(alert).findByText(text(line))).toBeVisible();
            expect(primaryText(alert)).not.toMatch(/Said in English|Latin|латин|Add this field|Добавьте|X-Agent/);
        });

    it('sends a member name whole in the sentence it writes, without its bidirectional controls', async () => {
        // A registered agent keeps the name the directory holds.
        const name = 'Садовник \u202eАнна\u202c';
        service.getAgentTeamStartingPoints.mockResolvedValue({ template: current, current, existing_actors_only: true });
        service.getActorRoster.mockResolvedValue([{ id: 501, enabled: true, role: 'worker', name: 'registered-worker',
            display_name: name, profile_id: 17,
            eligible_model_bindings: [{ selectable: true, model_catalog_key: 'catalog-model' }] } as AgentActorRosterItem]);
        teams.getProfiles.mockResolvedValue([{ id: 17, seed_key: 'registered-profile', display_name: 'Engineer',
            automation_enabled: true, profile_kind: 'agent', assignment_modes: ['execution'] } as TeamMemberProfile]);
        service.planAgentTeamConnection.mockImplementation(async (request: AgentTeamConnectRequest) => {
            const plan = planForConnection(request);
            Object.assign(plan.actions[0], { operation: 'adopt_member', target_actor_id: 501, preconditions: { registered_actor_id: 501 } });
            return plan;
        });
        const view = renderWithProviders(<ConnectAgentSteps />);
        await view.user.selectOptions(await screen.findByRole('combobox', { name: 'Registered agent' }), '501');
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.click(screen.getByRole('button', { name: 'Continue' }));
        await view.user.selectOptions(screen.getByRole('combobox', { name: 'Which model will it use?' }), 'catalog-model');
        await view.user.click(screen.getByRole('button', { name: 'Review change' }));
        await view.user.click(await screen.findByRole('button', { name: 'Continue to connect' }));
        await view.user.click(screen.getByRole('button', { name: 'Connect agent' }));

        await waitFor(() => expect(service.applyAgentTeamConnection).toHaveBeenCalledTimes(1));
        const [connection, , , metadata] = service.applyAgentTeamConnection.mock.calls[0];
        expect(connection.member.display_name).toBe(name);
        expect(metadata.rationale).toBe(`Connect Садовник Анна with model ${connection.member.default_model_binding_key}.`);
    });
});

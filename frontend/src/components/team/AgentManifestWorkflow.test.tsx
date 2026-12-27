import { act, fireEvent, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AxiosError } from 'axios';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { adminAccess, keylessReader } from '../../test/adminAccessMock';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import { localIdentity } from '../../test/identityFixtures';
import {
    accessibleNameViolations,
    summaryNameViolations,
} from '../../test/accessibilityInvariants';
import type { AgentTeamStatus } from '../../types/agent';
import AgentManifestWorkflow from './AgentManifestWorkflow';

const agentServiceMock = vi.hoisted(() => ({
    getAgentTeamStatus: vi.fn(),
    getAgentTeamSetupTargets: vi.fn(),
    previewAgentTeamRemoval: vi.fn(),
    removeAgentTeam: vi.fn(),
    validateAgentTeamMaster: vi.fn(),
    planAgentTeamMaster: vi.fn(),
    applyAgentTeamAction: vi.fn(),
    applyAgentTeamActions: vi.fn(),
    getAgentTeamStartingPoints: vi.fn(),
}));
const useAdminAccessMock = vi.hoisted(() => vi.fn());

vi.mock('../../services/agentService', () => ({
    agentService: agentServiceMock,
}));
vi.mock('../../hooks/useAdminAccess', () => ({
    useAdminAccess: useAdminAccessMock,
    useKeylessReader: () => keylessReader({ settings: false, workViews: false }),
}));

const statusFixture: AgentTeamStatus = {
    schema_version: 'agent-team-status-v1',
    topology_key: 'delivery-team',
    topology_revision: 4,
    manifest_digest: 'a'.repeat(64),
    topology_state: 'blocked',
    runtime_ready: false,
    availability: 'availability_unknown',
    blocker_codes: ['minimum_workers_not_runtime_ready'],
    steps: [{
        id: 'authority',
        state: 'done',
        blocker_codes: [],
        next_action: null,
    }, {
        id: 'workers',
        state: 'blocked',
        blocker_codes: ['minimum_workers_not_runtime_ready'],
        next_action: 'Acknowledge the worker runtime',
    }],
    members: [],
    pending_action_ids: [],
    can_mutate: false,
    next_action: 'Acknowledge the worker runtime',
};

const saved = { schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' };
const savedTarget = { topology_key: 'delivery-team', topology_revision: 4 };
const refusal = (detail: Record<string, unknown>) => new AxiosError('Conflict', '409', undefined, undefined,
    { status: 409, data: { detail } } as never);

beforeEach(() => {
    vi.resetAllMocks();
    agentServiceMock.getAgentTeamSetupTargets.mockResolvedValue([savedTarget]);
    agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: saved, template: saved });
    agentServiceMock.getAgentTeamStatus.mockResolvedValue(statusFixture);
    agentServiceMock.validateAgentTeamMaster.mockResolvedValue({ valid: true, blocker_codes: [] });
    agentServiceMock.planAgentTeamMaster.mockResolvedValue({ actions: [], blocker_codes: [] });
});

const openDetails = async (label: string) => {
    const summary = await screen.findByText(i18n.t(label), { selector: 'summary' });
    if (!summary.closest('details')?.open) await userEvent.setup().click(summary);
    return summary.closest('details')!;
};

const openEditor = async () => {
    await openDetails('agentTeamSetup.editJson');
    return await screen.findByRole('textbox', { name: i18n.t('agentTeamSetup.secretFreeJson') });
};

const openDiagnostics = () => openDetails('agentTeamSetup.diagnostics');

const runtimeMemberFixture = (
    actorKey: string,
    actorId: number,
): AgentTeamStatus['members'][number] => ({
    actor_key: actorKey,
    actor_id: actorId,
    actor_name: actorKey,
    display_name: 'Shared Worker Name',
    role: 'worker',
    desired: true,
    configured: true,
    lifecycle_state: 'connected',
    enabled: true,
    profile_key: 'backend',
    profile_revision: 'profile-rev-4',
    binding_revisions: { balanced: 3 },
    skill_package: {
        name: 'workchord-worker',
        version: '1.2.0',
        sha256: 'b'.repeat(64),
    },
    package_acknowledged: true,
    credential_delivery_state: 'delivered',
    connection_state: 'stale',
    last_seen_at: '2026-08-04T09:30:00Z',
    queued_assignments: 2,
    accepted_assignments: 1,
    running_runs: 0,
    runtime_ready: false,
    availability: 'availability_unknown',
    blocker_codes: ['runtime_observation_stale'],
    handoff: {
        schema_version: 'agent-team-runtime-handoff-v1',
        topology_key: 'delivery-team',
        topology_revision: 4,
        actor_key: actorKey,
        actor_id: actorId,
        runtime_instance_id: 'rti-00000000000000000000000000000001',
        role: 'worker',
        server_url: `https://agents.example.test/${actorKey}`,
        network_access: {
            mode: 'loopback_only',
            public_origin: null,
            host: null,
            port: null,
            summary: 'Loopback only',
            certificate: null,
            name_resolution_steps: [],
            trust_steps: [],
            notes: [],
        },
        required_server_features: ['assignments'],
        skill_package: {
            name: 'workchord-worker',
            version: '1.2.0',
            sha256: 'b'.repeat(64),
        },
        profile_key: 'backend',
        profile_revision: 'profile-rev-4',
        model_binding_revisions: { balanced: 3 },
        supported_assignment_modes: ['execute'],
        startup_instructions: ['Start the worker'],
        credential_ref: `vault://workchord/${actorKey}`,
    },
});

describe('AgentManifestWorkflow authority and readiness', () => {
    beforeEach(() => {
        agentServiceMock.getAgentTeamStatus.mockReset();
        agentServiceMock.getAgentTeamStatus.mockResolvedValue(statusFixture);
        useAdminAccessMock.mockReset();
    });

    it('separates configured topology, read-only authority, and blocked runtime for a PM', async () => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: false }));

        renderWithProviders(<AgentManifestWorkflow />, { identity: localIdentity() });

        await openDiagnostics();
        expect(await screen.findByText(i18n.t('agentTeamSetup.statusScopes.topology.recordEvidence', { key: 'delivery-team', revision: 4 }))).toBeVisible();
        const scopes = screen.getByLabelText(
            i18n.t('agentTeamSetup.statusScopes.label'),
        );
        expect(scopes).toHaveTextContent(
            i18n.t('agentTeamSetup.statusScopes.topology.title'),
        );
        expect(scopes).toHaveTextContent(
            i18n.t('agentTeamSetup.statusScopes.topology.states.configured'),
        );
        expect(scopes).toHaveTextContent(
            i18n.t('agentTeamSetup.statusScopes.authority.title'),
        );
        expect(scopes).toHaveTextContent(
            i18n.t('agentTeamSetup.statusScopes.authority.states.readOnly'),
        );
        expect(scopes).toHaveTextContent(
            i18n.t('agentTeamSetup.statusScopes.runtime.title'),
        );
        expect(scopes).toHaveTextContent(
            i18n.t('agentTeamSetup.statusScopes.runtime.states.blocked'),
        );
        expect(screen.queryByRole('button', {
            name: i18n.t('agentTeamSetup.import'),
        })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', {
            name: i18n.t('agentTeamSetup.reviewChanges'),
        })).not.toBeInTheDocument();
        expect(screen.getByText(
            i18n.t('adminView.locked.title', { surface: i18n.t('adminView.surfaces.setup.name') }),
        )).toBeVisible();
        expect(screen.getByRole('heading', {
            level: 3,
            name: i18n.t('adminView.locked.title', { surface: i18n.t('adminView.surfaces.setup.name') }),
        })).toBeVisible();
        expect(screen.getByTestId('admin-locked-surface')).toHaveAttribute('data-surface', 'setup');
        expect(screen.getByRole('heading', {
            level: 3,
            name: i18n.t('adminView.access.title'),
        })).toBeVisible();
    });

    it('keeps last-confirmed evidence visible while status refreshes', async () => {
        const user = userEvent.setup();
        let resolveRefresh: ((value: AgentTeamStatus) => void) | undefined;
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: false }));

        renderWithProviders(<AgentManifestWorkflow />);

        await openDiagnostics();
        expect(await screen.findByText(i18n.t('agentTeamSetup.statusScopes.topology.recordEvidence', { key: 'delivery-team', revision: 4 }))).toBeVisible();
        agentServiceMock.getAgentTeamStatus.mockReturnValueOnce(new Promise(resolve => {
            resolveRefresh = resolve;
        }));
        await user.click(screen.getByRole('button', {
            name: i18n.t('actions.refresh'),
        }));

        expect(await screen.findByText(/^Refreshing · last confirmed/)).toBeVisible();
        expect(screen.getByRole('button', {
            name: i18n.t('actions.refresh'),
        })).toBeDisabled();

        resolveRefresh?.(statusFixture);
        await waitFor(() => expect(screen.getByRole('button', {
            name: i18n.t('actions.refresh'),
        })).toBeEnabled());
    });

    it('explains runtime blockers with localized recovery labels and keeps their codes in a disclosure', async () => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: false }));
        const codes = ['actor_not_active', 'role_package_not_acknowledged', 'runtime_unobserved', 'stored_contract_outdated'];
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, blocker_codes: codes });
        renderWithProviders(<AgentManifestWorkflow />);
        const diagnostics = await openDiagnostics();
        const context = await within(diagnostics).findByRole('list', { name: i18n.t('agentTeamSetup.blockersLabel') });
        for (const code of codes) {
            expect(within(context).getByText(i18n.t(`agentTeamSetup.codes.${code}.recovery`)))
                .toBeVisible();
            expect(within(context).queryByText(code)).not.toBeInTheDocument();
            expect(within(diagnostics).getByText(code)).not.toBeVisible();
        }
        await userEvent.setup().click(within(diagnostics).getByText(i18n.t('agentTeamSetup.serverCodes')));
        for (const code of codes) expect(within(diagnostics).getByText(code)).toBeVisible();
        expect(summaryNameViolations(diagnostics)).toEqual([]);
    });

    it('says in Russian that the runtime has not been seen, without its code in that text', async () => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: false }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, blocker_codes: ['runtime_stale', 'a_code_from_a_newer_server'] });
        await ensureLanguageResources('ru');
        await act(async () => { await i18n.changeLanguage('ru'); });
        try {
            renderWithProviders(<AgentManifestWorkflow />);
            const diagnostics = await openDiagnostics();
            const list = await within(diagnostics).findByRole('list', { name: i18n.t('agentTeamSetup.blockersLabel') });
            const [stale, newer] = within(list).getAllByRole('listitem');
            expect(stale.textContent).toBe('Рантайм давно не выходил на связьПереподключите рантайм, чтобы обновить его состояние.');
            expect(newer.textContent).toBe('Сервер сообщил код, который эта страница не может объяснить'
                + 'Повторите проверку. Если сообщение останется, передайте код сервера, указанный ниже, тому, кто обслуживает сервер.');
            // The diagnosis and the way back stay: the next step, the refresh and both codes to quote.
            expect(within(diagnostics).getByText(i18n.t('agentTeamSetup.statusScopes.runtime.actions.blocked'))).toBeVisible();
            expect(within(diagnostics).getByRole('button', { name: i18n.t('actions.refresh') })).toBeEnabled();
            await userEvent.setup().click(within(diagnostics).getByText('Коды сервера'));
            expect(within(diagnostics).getByText('runtime_stale')).toBeVisible();
            expect(within(diagnostics).getByText('a_code_from_a_newer_server')).toBeVisible();
        } finally {
            await act(async () => { await i18n.changeLanguage('en'); });
        }
    });

    it('offers no code disclosure when a blocked team comes without codes, and keeps the next step', async () => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: false }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, blocker_codes: [] });
        renderWithProviders(<AgentManifestWorkflow />);
        const diagnostics = await openDiagnostics();
        expect(await within(diagnostics).findByText(i18n.t('agentTeamSetup.statusScopes.runtime.actions.blocked'))).toBeVisible();
        expect(within(diagnostics).queryByText(/^Server codes?$/)).not.toBeInTheDocument();
    });

    it('shows validation codes as translated text with a recovery line, and keeps every code in a disclosure', async () => {
        const user = userEvent.setup();
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-validation-v1',
            valid: false,
            manifest_digest: 'b'.repeat(64),
            normalized_manifest: { schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' },
            blocker_codes: ['role_package_missing', 'a_code_from_a_newer_server'],
        });
        renderWithProviders(<AgentManifestWorkflow />);
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        const list = await screen.findByTestId('validation-codes');
        expect(within(list).getByText(i18n.t('agentTeamSetup.codes.role_package_missing.label'))).toBeVisible();
        expect(within(list).getByText(i18n.t('agentTeamSetup.codes.role_package_missing.recovery'))).toBeVisible();
        expect(within(list).getByText(i18n.t('agentTeamSetup.unknownCode.label'))).toBeVisible();
        expect(within(list).getByText(i18n.t('agentTeamSetup.unknownCode.recovery'))).toBeVisible();
        const alert = list.parentElement!;
        for (const code of ['role_package_missing', 'a_code_from_a_newer_server']) {
            expect(within(list).queryByText(code)).not.toBeInTheDocument();
            expect(within(alert).getByText(code)).not.toBeVisible();
        }
        await user.click(within(alert).getByText(i18n.t('agentTeamSetup.serverCodes')));
        expect(within(alert).getByText('role_package_missing')).toBeVisible();
        expect(within(alert).getByText('a_code_from_a_newer_server')).toBeVisible();
        expect(agentServiceMock.planAgentTeamMaster).not.toHaveBeenCalled();
    });

    it('shows the labeled secret-free editor and exact planning actions to an operator', async () => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture,
            can_mutate: true,
        });

        renderWithProviders(<AgentManifestWorkflow />);

        const editor = await openEditor();
        expect(screen.queryByTestId('admin-locked-surface')).not.toBeInTheDocument();
        expect(editor).toBeEnabled();
        expect(editor).toHaveClass('agent-team-master-editor');
        expect(editor).toHaveAttribute('rows', '18');
        expect(screen.getByRole('button', {
            name: i18n.t('agentTeamSetup.import'),
        })).toBeEnabled();
        expect(screen.getByRole('button', {
            name: i18n.t('agentTeamSetup.reviewChanges'),
        })).toBeEnabled();
        expect(editor).toHaveValue(JSON.stringify(saved, null, 2) + '\n');
        expect(screen.queryByRole('main')).not.toBeInTheDocument();
        expect(screen.getByRole('region', {
            name: i18n.t('agentTeamSetup.workflowTitle'),
        })).toBeVisible();
        expect(screen.queryByText(/api_key/i)).not.toBeInTheDocument();
    });

    it('keeps shell landmarks page-owned and every exposed role uniquely named', async () => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture,
            can_mutate: true,
        });

        const { container } = renderWithProviders(<AgentManifestWorkflow />);

        expect(await openEditor()).toBeVisible();
        expect(screen.queryByRole('main')).not.toBeInTheDocument();
        expect(screen.queryByRole('complementary')).not.toBeInTheDocument();
        const diagnostics = await openDiagnostics();
        expect(within(diagnostics).getByRole('region', { name: i18n.t('agentTeamSetup.statusScopes.label') })).toBeVisible();
        expect(within(diagnostics).getAllByRole('progressbar')).toHaveLength(1);
        expect(accessibleNameViolations(container)).toEqual([]);
        expect(summaryNameViolations(container)).toEqual([]);
    });

    it('freezes the validated snapshot while validation is pending', async () => {
        const user = userEvent.setup();
        let resolveValidation: ((value: unknown) => void) | undefined;
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture,
            can_mutate: true,
        });
        agentServiceMock.validateAgentTeamMaster.mockReturnValue(new Promise(resolve => {
            resolveValidation = resolve;
        }));

        renderWithProviders(<AgentManifestWorkflow />);

        const editor = await openEditor();
        fireEvent.change(editor, {
            target: {
                value: JSON.stringify({
                    schema_version: 'agent-team-master-v1',
                    topology_key: 'delivery-team',
                }),
            },
        });
        await user.click(screen.getByRole('button', {
            name: i18n.t('agentTeamSetup.reviewChanges'),
        }));

        expect(editor).toBeDisabled();
        expect(screen.getByRole('button', {
            name: i18n.t('agentTeamSetup.reviewingChanges'),
        })).toBeDisabled();

        resolveValidation?.({
            schema_version: 'agent-team-validation-v1',
            valid: true,
            manifest_digest: 'b'.repeat(64),
            normalized_manifest: {
                schema_version: 'agent-team-master-v1',
                topology_key: 'delivery-team',
            },
            blocker_codes: [],
        });

        expect(await screen.findByRole('heading', { name: i18n.t('agentTeamSetup.planTitle') })).toBeVisible();
        expect(agentServiceMock.planAgentTeamMaster).toHaveBeenCalledWith(saved, 4, 'delivery-team');
        expect(editor).toBeEnabled();
    });

    it('clears a corrected local editor error immediately', async () => {
        const user = userEvent.setup();
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture,
            can_mutate: true,
        });

        renderWithProviders(<AgentManifestWorkflow />);

        const editor = await openEditor();
        fireEvent.change(editor, { target: { value: '{' } });
        await user.click(screen.getByRole('button', {
            name: i18n.t('agentTeamSetup.reviewChanges'),
        }));
        // The problem is named with its line, and the line is one click away.
        expect(screen.getByRole('alert')).toHaveTextContent(
            i18n.t('agentTeamSetup.issueLine', { line: 1 }),
        );

        fireEvent.change(editor, {
            target: {
                value: JSON.stringify({
                    schema_version: 'agent-team-master-v1',
                    topology_key: 'delivery-team',
                }),
            },
        });
        expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    });

    it('keeps member configuration, lifecycle, observation, and runtime facts separate', async () => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: false }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture,
            members: [{
                actor_key: 'backend-worker',
                actor_id: 9,
                actor_name: 'backend-worker',
                display_name: 'Backend Worker',
                role: 'worker',
                desired: true,
                configured: true,
                lifecycle_state: 'connected',
                enabled: true,
                profile_key: 'backend',
                profile_revision: 'profile-rev-4',
                acknowledgement_state: 'stale',
                runtime_identity: {
                    state: 'changed',
                    expected_instance_id: 'rti-second',
                    acknowledged_instance_id: 'rti-first',
                    previous_instance_id: 'rti-zero',
                    changed_at: '2026-08-04T09:00:00Z',
                    refused_instance_id: null,
                    refused_at: null,
                },
                binding_revisions: { balanced: 3 },
                skill_package: {
                    name: 'workchord-worker',
                    version: '1.2.0',
                    sha256: 'b'.repeat(64),
                },
                package_acknowledged: true,
                credential_delivery_state: 'delivered',
                connection_state: 'stale',
                last_seen_at: '2026-08-04T09:30:00Z',
                queued_assignments: 2,
                accepted_assignments: 1,
                running_runs: 0,
                runtime_ready: false,
                availability: 'availability_unknown',
                blocker_codes: ['runtime_observation_stale'],
                handoff: {
                    schema_version: 'agent-team-runtime-handoff-v1',
                    topology_key: 'delivery-team',
                    topology_revision: 4,
                    actor_key: 'backend-worker',
                    actor_id: 9,
                    role: 'worker',
                    server_url: 'https://agents.example.test/backend-worker',
                    network_access: {
                        mode: 'lan',
                        public_origin: 'https://workchord.home.arpa:8443',
                        host: 'workchord.home.arpa',
                        port: 8443,
                        summary: 'Connect to https://workchord.home.arpa:8443.',
                        certificate: {
                            sha256_fingerprint: 'c'.repeat(64),
                            issuer: 'Example Home CA',
                            subject: null,
                            not_after: null,
                            self_signed: false,
                            source: 'certificate_file',
                        },
                        name_resolution_steps: [],
                        trust_steps: [],
                        notes: [],
                    },
                    required_server_features: ['assignments'],
                    skill_package: {
                        name: 'workchord-worker',
                        version: '1.2.0',
                        sha256: 'b'.repeat(64),
                    },
                    profile_key: 'backend',
                    profile_revision: 'profile-rev-4',
                    model_binding_revisions: { balanced: 3 },
                    supported_assignment_modes: ['execute'],
                    runtime_instance_id: 'rti-second',
                    startup_instructions: ['Start the worker'],
                    credential_ref: 'vault://workchord/backend-worker',
                },
            }],
        });

        renderWithProviders(<AgentManifestWorkflow />);

        await openDiagnostics();
        const member = (await screen.findByText('Backend Worker')).closest('section');
        expect(member).not.toBeNull();
        const memberView = within(member as HTMLElement);
        expect(memberView.getByText(
            i18n.t('agentTeamSetup.memberConfiguration'),
        )).toBeVisible();
        expect(memberView.getByText(
            i18n.t('agentTeamSetup.configured'),
        )).toBeVisible();
        expect(memberView.getByText(
            i18n.t('agentTeamSetup.statusScopes.runtime.states.blocked'),
        )).toBeVisible();
        expect(memberView.getByText(
            i18n.t('agentTeamSetup.connectionStates.stale'),
        )).toBeVisible();
        expect(memberView.getByText(
            i18n.t('agentTeamSetup.availabilityNotEvaluated'),
        )).toBeVisible();
        expect(memberView.getByText(
            i18n.t('agentTeamSetup.handoffFor', {
                actor: 'backend-worker',
                name: 'Backend Worker',
            }),
        ).closest('summary')).not.toBeNull();
        expect(memberView.getByText('https://workchord.home.arpa:8443')).toBeInTheDocument();
        expect(memberView.getByText(i18n.t('agentTeamSetup.networkCertificate', {
            issuer: 'Example Home CA',
            fingerprint: 'c'.repeat(64),
        }))).toBeInTheDocument();
        expect(memberView.getByText(i18n.t('agentTeamSetup.acknowledgementStates.stale'))).toBeVisible();
        expect(memberView.getByText(i18n.t('agentTeamSetup.runtimeIdentity.states.changed'))).toBeVisible();
        expect(memberView.getByText('rti-first')).toBeVisible();
        expect(memberView.getByText(/Changed from rti-zero at /)).toBeVisible();
        expect(memberView.getByText(i18n.t('agentTeamSetup.notIndependentlyAttested'))).toBeVisible();
        expect(member).not.toHaveTextContent('availability_unknown');
        expect(member).not.toHaveTextContent('runtime_ready');
    });

    it('keeps runtime disclosures unique when display names collide', async () => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: false }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture,
            members: [
                runtimeMemberFixture('backend-worker-a', 9),
                runtimeMemberFixture('backend-worker-b', 10),
            ],
        });

        const { container } = renderWithProviders(<AgentManifestWorkflow />);

        await openDiagnostics();
        expect(await screen.findAllByText('Shared Worker Name')).toHaveLength(2);
        expect(screen.getByText(i18n.t('agentTeamSetup.handoffFor', {
            actor: 'backend-worker-a',
            name: 'Shared Worker Name',
        }))).toBeVisible();
        expect(screen.getByText(i18n.t('agentTeamSetup.handoffFor', {
            actor: 'backend-worker-b',
            name: 'Shared Worker Name',
        }))).toBeVisible();
        expect(summaryNameViolations(container)).toEqual([]);
        expect(screen.getAllByText(i18n.t('agentTeamSetup.networkLoopbackOnly'))).toHaveLength(2);
    });

    it('names a member the plan leaves unchanged although its key delivery is unconfirmed', async () => {
        const user = userEvent.setup();
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'b'.repeat(64),
            normalized_manifest: { schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }, blocker_codes: [],
        });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'delivery-team', expected_topology_revision: 4,
            manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [],
            actions: [{
                action_id: 'no-change-backend-worker', action_digest: 'd'.repeat(64), reconciliation_class: 'no_change', operation: 'no_change',
                actor_key: 'backend-worker', target_actor_id: 9, expected_object_revision: 2, expected_actor_revision: null,
                before: null, after: null, preconditions: {}, blocker_code: null, requires_explicit_confirmation: false, authority_change: false,
            }],
            warnings: [{ code: 'credential_delivery_uncertain', actor_key: 'backend-worker', actor_name: 'workchord-backend-worker', display_name: 'Backend Worker' }],
        });
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await openEditor();
        fireEvent.change(editor, { target: { value: JSON.stringify({ schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }) } });
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        const warning = await screen.findByTestId('plan-delivery-warning');
        expect(warning).toHaveAttribute('role', 'status');
        expect(warning).toHaveTextContent('The key delivery for Backend Worker (workchord-backend-worker) is still unconfirmed.');
        expect(warning).toHaveTextContent('give it a new credential reference');
    });

    it('names a member whose agent is already linked to a person\'s profile, in English and Russian', async () => {
        const user = userEvent.setup();
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'b'.repeat(64),
            normalized_manifest: { schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }, blocker_codes: [],
        });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'delivery-team', expected_topology_revision: 4,
            manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [],
            actions: [{
                action_id: 'no-change-backend-worker', action_digest: 'd'.repeat(64), reconciliation_class: 'no_change', operation: 'no_change',
                actor_key: 'backend-worker', target_actor_id: 9, expected_object_revision: 2, expected_actor_revision: null,
                before: null, after: null, preconditions: {}, blocker_code: null, requires_explicit_confirmation: false, authority_change: false,
            }],
            warnings: [{ code: 'agent_profile_is_person', actor_key: 'backend-worker', actor_name: 'workchord-backend-worker', display_name: 'Backend Worker' }],
        });
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await openEditor();
        fireEvent.change(editor, { target: { value: JSON.stringify({ schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }) } });
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        const warning = await screen.findByTestId('plan-person-profile-warning');
        expect(warning).toHaveAttribute('role', 'status');
        expect(warning).toHaveTextContent('Backend Worker (workchord-backend-worker) is linked to a person’s profile');
        expect(warning).toHaveTextContent('Link it to an agent or hybrid profile.');
        // The other plan notes are not used for it.
        expect(screen.queryByTestId('plan-delivery-warning')).not.toBeInTheDocument();
        expect(screen.queryByTestId('plan-extra-scopes-warning')).not.toBeInTheDocument();
        await ensureLanguageResources('ru');
        await act(async () => { await i18n.changeLanguage('ru'); });
        try {
            expect(screen.getByTestId('plan-person-profile-warning')).toHaveTextContent(
                '«Backend Worker (workchord-backend-worker)» привязан к профилю человека',
            );
        } finally {
            await act(async () => { await i18n.changeLanguage('en'); });
        }
    });

    describe('schema errors in the manifest editor', () => {
        const rejected = (detail: unknown[]) => new AxiosError('Request failed', 'ERR_BAD_REQUEST', undefined, undefined,
            { status: 422, statusText: 'Unprocessable', data: { detail }, headers: {}, config: {} as never });

        const validateWith = async (detail: unknown[], language: 'en' | 'ru') => {
            const user = userEvent.setup();
            useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
            agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
            agentServiceMock.validateAgentTeamMaster.mockRejectedValue(rejected(detail));
            await ensureLanguageResources('ru');
            await act(async () => { await i18n.changeLanguage(language); });
            renderWithProviders(<AgentManifestWorkflow />);
            const editor = await openEditor();
            fireEvent.change(editor, { target: { value: JSON.stringify({ schema_version: 'agent-team-master-v1', topology_key: 'delivery-team', workers: [{ actor_key: 'a', credential_ref: 'x', surprise: 1 }] }) } });
            await user.click(screen.getByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
            return await screen.findByRole('alert');
        };

        it('words an extra field and a duplicate credential reference in Russian, not with the server sentences', async () => {
            try {
                const issues = await validateWith([
                    { type: 'extra_forbidden', loc: ['body', 'manifest', 'workers', 0, 'surprise'], msg: 'Extra inputs are not permitted' },
                    { type: 'value_error', loc: ['body', 'manifest'], msg: 'Value error, Agent-team credential_ref values must be unique',
                        code: 'team_values_not_unique', params: { field: 'credential_ref' } },
                ], 'ru');
                expect(issues).toHaveTextContent('Поля workers[0].surprise нет в манифесте. Удалите это поле.');
                expect(issues).toHaveTextContent('У двух участников совпадает значение поля credential_ref. У каждого участника оно должно быть своим.');
                expect(issues).not.toHaveTextContent('Extra inputs are not permitted');
                expect(issues).not.toHaveTextContent('Value error');
            } finally {
                await act(async () => { await i18n.changeLanguage('en'); });
            }
        });

        it('words the same errors in English', async () => {
            const issues = await validateWith([
                { type: 'extra_forbidden', loc: ['body', 'manifest', 'workers', 0, 'surprise'], msg: 'Extra inputs are not permitted' },
                { type: 'value_error', loc: ['body', 'manifest'], msg: 'Value error, Agent-team credential_ref values must be unique',
                    code: 'team_values_not_unique', params: { field: 'credential_ref' } },
            ], 'en');
            expect(issues).toHaveTextContent('workers[0].surprise is not part of the manifest. Remove this field.');
            expect(issues).toHaveTextContent('Two members share the same value of credential_ref. Each member needs its own.');
        });

        it('says in general words what it does not know, and keeps the code and the server text in a disclosure', async () => {
            try {
                const issues = await validateWith([
                    { type: 'brand_new_type', loc: ['body', 'manifest', 'topology_key'], msg: 'The server words this one' },
                    { type: 'value_error', loc: ['body', 'manifest'], msg: 'Value error, A rule from a newer server', code: 'rule_from_a_newer_server', params: {} },
                ], 'ru');
                expect(within(issues).getByText('Сервер отклонил значение topology_key. Проверьте его и повторите.')).toBeVisible();
                expect(within(issues).getByText('Сервер отклонил запрос из-за правила, которого эта страница не знает. Проверьте введённое и повторите.')).toBeVisible();
                expect(within(issues).getByText('rule_from_a_newer_server')).not.toBeVisible();
                expect(within(issues).getByText('The server words this one')).not.toBeVisible();
                expect(within(issues).getByText('Value error, A rule from a newer server')).not.toBeVisible();
            } finally {
                await act(async () => { await i18n.changeLanguage('en'); });
            }
        });
    });

    it('names the scopes a member keeps beyond its preset and offers keeping or revoking them', async () => {
        const user = userEvent.setup();
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'b'.repeat(64),
            normalized_manifest: { schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }, blocker_codes: [],
        });
        const scopeAction = (operation: string, before: string[], after: string[]) => ({
            action_id: `${operation.replace(/_/g, '-')}-backend-worker`, action_digest: 'e'.repeat(64), reconciliation_class: 'safe_update', operation,
            actor_key: 'backend-worker', target_actor_id: 9, expected_object_revision: null, expected_actor_revision: null,
            before: { scopes: before }, after: { scopes: after }, preconditions: {}, blocker_code: null,
            requires_explicit_confirmation: true, authority_change: true,
        });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'delivery-team', expected_topology_revision: 4,
            manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [],
            actions: [
                {
                    action_id: 'safe-update-backend-worker', action_digest: 'd'.repeat(64), reconciliation_class: 'safe_update', operation: 'update_member',
                    actor_key: 'backend-worker', target_actor_id: 9, expected_object_revision: 2, expected_actor_revision: 3,
                    before: null, after: null, preconditions: {}, blocker_code: null, requires_explicit_confirmation: false, authority_change: false,
                },
                scopeAction('keep_extra_scopes', ['tasks:write'], ['tasks:write']),
                scopeAction('revoke_extra_scopes', ['tasks:read', 'tasks:write'], []),
            ],
            warnings: [
                { code: 'keep_extra_scopes', actor_key: 'backend-worker', actor_name: 'workchord-backend-worker', display_name: 'Backend Worker', scopes: ['tasks:read'] },
                { code: 'privileged_extra_scopes', actor_key: 'backend-worker', actor_name: 'workchord-backend-worker', display_name: 'Backend Worker', scopes: ['tasks:write'] },
            ],
        });
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await openEditor();
        fireEvent.change(editor, { target: { value: JSON.stringify({ schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }) } });
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        const notes = await screen.findAllByTestId('plan-extra-scopes-warning');
        expect(notes.map(note => note.textContent)).toEqual([
            i18n.t('agentTeamSetup.planKeepExtraScopes', { name: 'Backend Worker (workchord-backend-worker)', scopes: 'tasks:read' }),
            i18n.t('agentTeamSetup.planPrivilegedExtraScopes', { name: 'Backend Worker (workchord-backend-worker)', scopes: 'tasks:write' }),
        ]);
        expect(notes[1]).toHaveTextContent('drops them; to keep them, confirm and apply its keep extra scopes action');
        // Both scope actions are explicit and each needs its own confirmation.
        for (const [operation, actionId] of [
            ['keepExtraScopes', 'keep-extra-scopes-backend-worker'],
            ['revokeExtraScopes', 'revoke-extra-scopes-backend-worker'],
        ]) {
            const action = i18n.t(`agentTeamSetup.operations.${operation}`);
            expect(screen.getByRole('checkbox', {
                name: i18n.t('agentTeamSetup.confirmActionFor', { action, actionId, actor: 'backend-worker' }),
            })).not.toBeChecked();
            expect(screen.getByRole('button', {
                name: i18n.t('agentTeamSetup.applyActionFor', { action, actionId, actor: 'backend-worker' }),
            })).toBeDisabled();
        }
    });

    it('shows a plan action blocker as translated text with a recovery line, and keeps its code in a disclosure', async () => {
        const user = userEvent.setup();
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'b'.repeat(64),
            normalized_manifest: { schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }, blocker_codes: [],
        });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'delivery-team', expected_topology_revision: 4,
            manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: ['stable_identity_drift'],
            actions: [{
                action_id: 'replace-member-backend-worker', action_digest: 'd'.repeat(64), reconciliation_class: 'replacement', operation: 'replace_member',
                actor_key: 'backend-worker', target_actor_id: 9, expected_object_revision: 2, expected_actor_revision: 3,
                before: null, after: null, preconditions: {}, blocker_code: 'stable_identity_drift',
                requires_explicit_confirmation: true, authority_change: false,
            }],
            warnings: [],
        });
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await openEditor();
        fireEvent.change(editor, { target: { value: JSON.stringify({ schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }) } });
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        const code = await screen.findByTestId('plan-action-code');
        expect(within(code).getByText(i18n.t('agentTeamSetup.codes.stable_identity_drift.label'))).toBeVisible();
        expect(within(code).getByText(i18n.t('agentTeamSetup.codes.stable_identity_drift.recovery'))).toBeVisible();
        expect(within(code).getByText('stable_identity_drift')).not.toBeVisible();
        // Each blocked action names its own disclosure, so that two on one plan can be told apart.
        expect(within(code).getByText(i18n.t('agentTeamSetup.connect.serverCode'))).toHaveAttribute('aria-label',
            `${i18n.t('agentTeamSetup.connect.serverCode')}: ${within(code.closest('section')!).getByRole('heading', { level: 4 }).textContent}`);
        await user.click(within(code).getByText(i18n.t('agentTeamSetup.connect.serverCode')));
        expect(within(code).getByText('stable_identity_drift')).toBeVisible();
    });

    it('says a PM member\'s work:execute is never kept and how to remove it', async () => {
        const user = userEvent.setup();
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'b'.repeat(64),
            normalized_manifest: { schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }, blocker_codes: [],
        });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'delivery-team', expected_topology_revision: 4,
            manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [],
            actions: [
                {
                    action_id: 'no-change-primary-pm', action_digest: 'd'.repeat(64), reconciliation_class: 'no_change', operation: 'no_change',
                    actor_key: 'primary-pm', target_actor_id: 7, expected_object_revision: 2, expected_actor_revision: null,
                    before: null, after: null, preconditions: {}, blocker_code: null, requires_explicit_confirmation: false, authority_change: false,
                },
                {
                    action_id: 'revoke-extra-scopes-primary-pm', action_digest: 'e'.repeat(64), reconciliation_class: 'safe_update',
                    operation: 'revoke_extra_scopes', actor_key: 'primary-pm', target_actor_id: 7, expected_object_revision: null,
                    expected_actor_revision: null, before: { scopes: ['work:execute'] }, after: { scopes: [] }, preconditions: {},
                    blocker_code: null, requires_explicit_confirmation: true, authority_change: true,
                },
            ],
            warnings: [{ code: 'pm_holds_work_execute', actor_key: 'primary-pm', actor_name: 'workchord-primary-pm', display_name: 'Primary PM', scopes: ['work:execute'] }],
        });
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await openEditor();
        fireEvent.change(editor, { target: { value: JSON.stringify({ schema_version: 'agent-team-master-v1', topology_key: 'delivery-team' }) } });
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        const note = await screen.findByTestId('plan-extra-scopes-warning');
        expect(note).toHaveTextContent('Primary PM (workchord-primary-pm) is a PM member and holds work:execute, which a PM agent may no longer hold, so no apply keeps it.');
        expect(note).toHaveTextContent('confirm its revoke extra scopes action.');
        await ensureLanguageResources('ru');
        await act(async () => { await i18n.changeLanguage('ru'); });
        try {
            expect(screen.getByTestId('plan-extra-scopes-warning')).toHaveTextContent(
                '«Primary PM (workchord-primary-pm)» — менеджер проекта и имеет work:execute',
            );
        } finally {
            await act(async () => { await i18n.changeLanguage('en'); });
        }
    });

    it('requires the current server action and explicit confirmation before apply', async () => {
        const user = userEvent.setup();
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture,
            can_mutate: true,
        });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-validation-v1',
            valid: true,
            manifest_digest: 'b'.repeat(64),
            normalized_manifest: {
                schema_version: 'agent-team-master-v1',
                topology_key: 'delivery-team',
            },
            blocker_codes: [],
        });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-reconciliation-plan-v1',
            topology_key: 'delivery-team',
            expected_topology_revision: 4,
            manifest_digest: 'b'.repeat(64),
            plan_digest: 'c'.repeat(64),
            blocker_codes: [],
            actions: [{
                action_id: 'safe-update-worker',
                action_digest: 'd'.repeat(64),
                reconciliation_class: 'safe_update',
                operation: 'update_member',
                actor_key: 'backend-worker',
                target_actor_id: 9,
                expected_object_revision: 2,
                expected_actor_revision: 4,
                before: null,
                after: null,
                preconditions: {},
                blocker_code: null,
                requires_explicit_confirmation: true,
                authority_change: true,
            }, {
                action_id: 'safe-update-worker-2',
                action_digest: 'e'.repeat(64),
                reconciliation_class: 'safe_update',
                operation: 'update_member',
                actor_key: 'frontend-worker',
                target_actor_id: 10,
                expected_object_revision: 2,
                expected_actor_revision: 4,
                before: null,
                after: null,
                preconditions: {},
                blocker_code: null,
                requires_explicit_confirmation: false,
                authority_change: false,
            }],
        });
        agentServiceMock.applyAgentTeamAction.mockResolvedValue({
            schema_version: 'agent-team-apply-receipt-v1',
            apply_id: 'e'.repeat(32),
            topology_key: 'delivery-team',
            manifest_digest: 'b'.repeat(64),
            plan_digest: 'c'.repeat(64),
            expected_topology_revision: 4,
            resulting_topology_revision: 5,
            status: 'completed',
            replayed: false,
            receipts: ['pending', 'applied', 'no_change', 'blocked'].map(
                (status, index) => ({
                    action_id: `receipt-${index}`,
                    action_digest: 'f'.repeat(64),
                    reconciliation_class: status === 'no_change'
                        ? 'no_change'
                        : 'safe_update',
                    operation: 'update_member',
                    actor_key: `worker-${index}`,
                    status,
                    target_actor_id: index + 1,
                    before_revision: 4,
                    after_revision: status === 'applied' ? 5 : null,
                    blocker_code: status === 'blocked' ? 'runtime_blocked' : null,
                    next_action: null,
                }),
            ),
            pending_action_ids: [],
            blocker_codes: [],
        });

        const { container } = renderWithProviders(<AgentManifestWorkflow />);

        const editor = await openEditor();
        fireEvent.change(editor, {
            target: {
                value: JSON.stringify({
                    schema_version: 'agent-team-master-v1',
                    topology_key: 'delivery-team',
                }),
            },
        });
        await user.click(await screen.findByRole('button', {
            name: i18n.t('agentTeamSetup.reviewChanges'),
        }));

        const actionName = i18n.t('agentTeamSetup.operations.updateMember');
        const apply = await screen.findByRole('button', {
            name: i18n.t('agentTeamSetup.applyActionFor', {
                action: actionName,
                actionId: 'safe-update-worker',
                actor: 'backend-worker',
            }),
        });
        const planHeading = screen.getByRole('heading', {
            level: 3,
            name: i18n.t('agentTeamSetup.planTitle'),
        });
        expect(planHeading).toHaveFocus();
        expect(planHeading).toHaveAttribute('tabindex', '-1');
        expect(planHeading).toHaveClass(
            'wc-master-section-title',
            'wc-master-focus-heading',
        );
        expect(screen.getByRole('region', {
            name: i18n.t('agentTeamSetup.actionHeadingFor', {
                action: actionName,
                actionId: 'safe-update-worker',
                actor: 'backend-worker',
            }),
        })).toBeVisible();
        expect(screen.getByRole('heading', {
            level: 4,
            name: i18n.t('agentTeamSetup.actionHeadingFor', {
                action: actionName,
                actionId: 'safe-update-worker',
                actor: 'backend-worker',
            }),
        })).toBeVisible();
        expect(screen.getByRole('region', {
            name: i18n.t('agentTeamSetup.actionHeadingFor', {
                action: actionName,
                actionId: 'safe-update-worker-2',
                actor: 'frontend-worker',
            }),
        })).toBeVisible();
        expect(accessibleNameViolations(container)).toEqual([]);
        expect(agentServiceMock.planAgentTeamMaster).toHaveBeenCalledTimes(1);
        expect(screen.getAllByText(
            i18n.t('agentTeamSetup.reconciliationClasses.safeUpdate'),
        )).toHaveLength(2);
        expect(screen.queryByText('safe_update')).not.toBeInTheDocument();
        expect(apply).toBeDisabled();
        // Nothing is prefilled: the operator states the reason before anything applies.
        expect(screen.getByRole('textbox', { name: i18n.t('agentTeamSetup.rationale') })).toHaveValue('');
        await user.type(screen.getByRole('textbox', { name: i18n.t('agentTeamSetup.rationale') }), 'Reconcile the reviewed worker update');
        await user.click(screen.getByRole('checkbox', {
            name: i18n.t('agentTeamSetup.confirmActionFor', {
                action: actionName,
                actionId: 'safe-update-worker',
                actor: 'backend-worker',
            }),
        }));
        expect(apply).toBeEnabled();
        await user.click(apply);

        expect(agentServiceMock.applyAgentTeamAction).toHaveBeenCalledWith(
            expect.objectContaining({ topology_key: 'delivery-team' }),
            expect.objectContaining({ plan_digest: 'c'.repeat(64) }),
            'safe-update-worker',
            true,
            expect.objectContaining({
                rationale: 'Reconcile the reviewed worker update',
            }),
        );
        const receiptHeading = await screen.findByRole('heading', {
            level: 3,
            name: i18n.t('agentTeamSetup.receiptTitle'),
        });
        expect(receiptHeading).toHaveFocus();
        expect(receiptHeading).toHaveAttribute('tabindex', '-1');
        expect(receiptHeading).toHaveClass(
            'wc-master-section-title',
            'wc-master-focus-heading',
        );
        const receipt = receiptHeading.closest('section');
        expect(receipt).toHaveTextContent('e'.repeat(32));
        expect(receipt).toHaveTextContent(
            i18n.t('agentTeamSetup.applyStatuses.completed'),
        );
        expect(receipt).toHaveTextContent(
            i18n.t('agentTeamSetup.topologyRevision', { revision: 5 }),
        );
        expect(receipt).not.toHaveTextContent('completed');
        for (const status of ['pending', 'applied', 'noChange', 'blocked']) {
            expect(receipt).toHaveTextContent(
                i18n.t(`agentTeamSetup.actionStatuses.${status}`),
            );
        }
        expect(receipt?.querySelector('.pill.warn')).toHaveTextContent(
            i18n.t('agentTeamSetup.actionStatuses.pending'),
        );
        expect(receipt?.querySelector('.pill.opt')).toHaveTextContent(
            i18n.t('agentTeamSetup.actionStatuses.noChange'),
        );
        expect(receipt?.querySelector('.pill.blocked')).toHaveTextContent(
            i18n.t('agentTeamSetup.actionStatuses.blocked'),
        );
    });

    it('renders a late plan without stealing focus from a newer operator action', async () => {
        const user = userEvent.setup();
        let resolvePlan: ((value: unknown) => void) | undefined;
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture,
            can_mutate: true,
        });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-validation-v1',
            valid: true,
            manifest_digest: 'b'.repeat(64),
            normalized_manifest: {
                schema_version: 'agent-team-master-v1',
                topology_key: 'delivery-team',
            },
            blocker_codes: [],
        });
        agentServiceMock.planAgentTeamMaster.mockReturnValue(new Promise(resolve => {
            resolvePlan = resolve;
        }));

        renderWithProviders(<AgentManifestWorkflow />);

        const editor = await openEditor();
        fireEvent.change(editor, {
            target: {
                value: JSON.stringify({
                    schema_version: 'agent-team-master-v1',
                    topology_key: 'delivery-team',
                }),
            },
        });
        await user.click(await screen.findByRole('button', {
            name: i18n.t('agentTeamSetup.reviewChanges'),
        }));

        await openDiagnostics();
        const refresh = screen.getByRole('button', {
            name: i18n.t('actions.refresh'),
        });
        refresh.focus();
        await act(async () => {
            resolvePlan?.({
                schema_version: 'agent-team-reconciliation-plan-v1',
                topology_key: 'delivery-team',
                expected_topology_revision: 4,
                manifest_digest: 'b'.repeat(64),
                plan_digest: 'c'.repeat(64),
                blocker_codes: [],
                actions: [],
            });
        });

        expect(await screen.findByRole('heading', {
            level: 3,
            name: i18n.t('agentTeamSetup.planTitle'),
        })).toBeVisible();
        expect(refresh).toHaveFocus();
    });

    it('keeps focus on the initiating control when plan creation fails', async () => {
        const user = userEvent.setup();
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture,
            can_mutate: true,
        });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-validation-v1',
            valid: true,
            manifest_digest: 'b'.repeat(64),
            normalized_manifest: {
                schema_version: 'agent-team-master-v1',
                topology_key: 'delivery-team',
            },
            blocker_codes: [],
        });
        let refusePlan: ((error: Error) => void) | undefined;
        agentServiceMock.planAgentTeamMaster.mockReturnValue(new Promise((_, reject) => {
            refusePlan = reject;
        }));

        renderWithProviders(<AgentManifestWorkflow />);

        const editor = await openEditor();
        fireEvent.change(editor, {
            target: {
                value: JSON.stringify({
                    schema_version: 'agent-team-master-v1',
                    topology_key: 'delivery-team',
                }),
            },
        });
        const dryRun = await screen.findByRole('button', {
            name: i18n.t('agentTeamSetup.reviewChanges'),
        });
        await user.click(dryRun);
        // A browser takes focus from a control that is disabled while its request is out. The answer
        // waits for that, so the page has to give the focus back, however fast the computer is.
        expect(dryRun).toBeDisabled();
        await waitFor(() => expect(document.body).toHaveFocus());
        await act(async () => {
            refusePlan?.(new Error('Plan could not be created'));
        });

        expect(await screen.findByRole('alert')).toHaveTextContent(
            'Plan could not be created',
        );
        expect(screen.getByRole('button', {
            name: i18n.t('agentTeamSetup.reviewChanges'),
        })).toBe(dryRun);
        await waitFor(() => expect(dryRun).toHaveFocus());
    });

    it('keeps status retry mounted and focuses the recovered workflow', async () => {
        const user = userEvent.setup();
        let resolveStatus: ((value: AgentTeamStatus) => void) | undefined;
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: false }));
        agentServiceMock.getAgentTeamStatus
            .mockRejectedValueOnce(new Error('status unavailable'))
            .mockReturnValueOnce(new Promise(resolve => {
                resolveStatus = resolve;
            }));

        renderWithProviders(<AgentManifestWorkflow />);

        await openDiagnostics();
        const retry = await screen.findByRole('button', {
            name: i18n.t('queryFeedback.retry'),
        });
        await user.click(retry);

        expect(screen.getByRole('button', {
            name: i18n.t('queryFeedback.retry'),
        })).toBe(retry);
        expect(retry).toHaveAttribute('aria-disabled', 'true');
        expect(retry).toHaveAttribute('aria-busy', 'true');
        expect(retry).toHaveFocus();
        await user.keyboard('{Enter}');
        await user.click(retry);
        expect(agentServiceMock.getAgentTeamStatus).toHaveBeenCalledTimes(2);
        expect(retry).toHaveFocus();

        await act(async () => {
            resolveStatus?.(statusFixture);
        });

        await waitFor(() => {
            expect(screen.getByRole('region', {
                name: i18n.t('agentTeamSetup.workflowTitle'),
            })).toHaveFocus();
        });
    });

    it('renders stale and blocked server failures as an accessible alert', async () => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockRejectedValue(
            new Error('agent_team_topology_revision_conflict'),
        );

        renderWithProviders(<AgentManifestWorkflow />);

        const diagnostics = await openDiagnostics();
        const alert = await within(diagnostics).findByRole('alert');
        expect(alert).toHaveTextContent(
            'agent_team_topology_revision_conflict',
        );
        expect(alert).toHaveTextContent(
            i18n.t('agentTeamSetup.statusUnavailableTitle'),
        );
        expect(within(diagnostics).queryByRole('progressbar')).not.toBeInTheDocument();
    });
});

describe('AgentManifestWorkflow applied team versus draft', () => {
    beforeEach(() => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
        agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: saved, template: saved });
    });
    const editorBox = () => openEditor();
    const shortcuts = () => screen.getAllByRole('button', { name: /^Open the .* section in the manifest$/ });

    it('offers undo after adding a section and explains when it cannot be added', async () => {
        const user = userEvent.setup();
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await editorBox() as HTMLTextAreaElement;
        const original = editor.value;
        await openDiagnostics();
        const workers = shortcuts().find(button => /Workers/i.test(button.getAttribute('aria-label') ?? ''))!;
        await user.click(workers);
        await user.click(screen.getByRole('button', { name: i18n.t('agentTeamSetup.addSection', { section: 'workers' }) }));
        await user.click(await screen.findByRole('button', { name: i18n.t('feedback.undo') }));
        expect(editor.value).toBe(original);

        fireEvent.change(editor, { target: { value: '{ "controller": null }' } });
        const bindings = shortcuts().find(button => /bind|model/i.test(button.getAttribute('aria-label') ?? ''))!;
        await user.click(bindings);
        await user.click(screen.getByRole('button', { name: i18n.t('agentTeamSetup.addSection', { section: 'model_binding_keys' }) }));
        expect(await screen.findByText(i18n.t('agentTeamSetup.sectionNotAddable', { section: 'model_binding_keys' }))).toBeInTheDocument();
        expect(screen.queryByRole('button', { name: i18n.t('agentTeamSetup.addSection', { section: 'model_binding_keys' }) })).toBeNull();
    });

    it('explains a missing section, adds it, and focuses it', async () => {
        const user = userEvent.setup();
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await editorBox() as HTMLTextAreaElement;
        await openDiagnostics();
        const shortcut = shortcuts().find(button => /Workers/i.test(button.getAttribute('aria-label') ?? ''))!;
        await user.click(shortcut);
        expect(await screen.findByText(i18n.t('agentTeamSetup.sectionMissing', { section: 'workers' }))).toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: i18n.t('agentTeamSetup.addSection', { section: 'workers' }) }));
        expect(JSON.parse(editor.value).workers).toEqual([]);
        await waitFor(() => expect(editor).toHaveFocus());
        expect(editor.value.slice(editor.selectionStart, editor.selectionEnd)).toContain('"workers"');
        expect(screen.queryByText(i18n.t('agentTeamSetup.sectionMissing', { section: 'workers' }))).not.toBeInTheDocument();
        await user.click(shortcut);
        await waitFor(() => expect(editor).toHaveFocus());
    });

    it('points at the syntax problem when the draft cannot be read', async () => {
        const user = userEvent.setup();
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await editorBox();
        fireEvent.change(editor, { target: { value: '{ "schema_version": ' } });
        await openDiagnostics();
        await user.click(shortcuts()[1]);
        expect(await screen.findByRole('alert')).toBeInTheDocument();
    });
});

describe('AgentManifestWorkflow guided start', () => {
    const template = { schema_version: 'agent-team-master-v1', topology_key: 'default-agent-team',
        controller: { actor_key: 'primary-pm', display_name: 'Primary Planning Controller', role: 'pm' },
        workers: [{ actor_key: 'backend-worker', display_name: 'Backend Implementation Runtime', role: 'worker' }], verifiers: [] };

    beforeEach(() => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
        agentServiceMock.getAgentTeamSetupTargets.mockResolvedValue([]);
        agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: null, template });
    });

    it('starts from a catalog template, previews it, and points server field errors at their line', async () => {
        const user = userEvent.setup();
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await openEditor();
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.start.template') }));
        expect((editor as HTMLTextAreaElement).value).toContain('"backend-worker"');
        expect(screen.getByText('Backend Implementation Runtime')).toBeInTheDocument();
        expect(screen.getByText('1 worker')).toBeInTheDocument();

        agentServiceMock.validateAgentTeamMaster.mockRejectedValue(new AxiosError('Unprocessable', '422', undefined, undefined,
            { status: 422, data: { detail: [{ loc: ['body', 'manifest', 'workers', 0, 'role'], msg: 'Input should be worker' }] } } as never));
        await user.click(screen.getByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        const alert = await screen.findByRole('alert');
        expect(alert).toHaveTextContent('workers[0].role');
        expect(alert).toHaveTextContent('Input should be worker');
        await user.click(within(alert).getByRole('button', { name: /^Line \d+$/ }));
        expect(editor).toHaveFocus();
    });

    it('applies every safe update in one confirmed step once a reason is given', async () => {
        const user = userEvent.setup();
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({ schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'b'.repeat(64),
            normalized_manifest: template, blocker_codes: [] });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({ schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'default-agent-team',
            expected_topology_revision: 4, manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [],
            actions: [{ action_id: 'update-a', action_digest: 'd'.repeat(64), reconciliation_class: 'safe_update', operation: 'update_member', actor_key: 'backend-worker',
                target_actor_id: 9, expected_object_revision: 2, expected_actor_revision: 4, before: null, after: null, preconditions: {}, blocker_code: null,
                requires_explicit_confirmation: false, authority_change: false }, { action_id: 'update-b', action_digest: 'd'.repeat(64), reconciliation_class: 'safe_update', operation: 'update_member', actor_key: 'frontend-worker',
                target_actor_id: 9, expected_object_revision: 2, expected_actor_revision: 4, before: null, after: null, preconditions: {}, blocker_code: null,
                requires_explicit_confirmation: false, authority_change: false }] });
        agentServiceMock.applyAgentTeamActions.mockResolvedValue({ schema_version: 'agent-team-apply-v1', topology_key: 'default-agent-team',
            topology_revision: 5, apply_run_id: 1, status: 'completed', receipts: [], manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64) });
        renderWithProviders(<AgentManifestWorkflow />);
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.start.template') }));
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        const batch = await screen.findByRole('button', { name: i18n.t('agentTeamSetup.applyChanges') });
        expect(batch).toBeDisabled();
        await user.type(screen.getByRole('textbox', { name: i18n.t('agentTeamSetup.rationale') }), 'Roll out the reviewed workers');
        await user.click(batch);
        await waitFor(() => expect(agentServiceMock.applyAgentTeamActions).toHaveBeenCalledWith(
            expect.objectContaining({ topology_key: 'default-agent-team' }), expect.objectContaining({ plan_digest: 'c'.repeat(64) }),
            ['update-a', 'update-b'], expect.objectContaining({ rationale: 'Roll out the reviewed workers' })));
    });

    it.each([
        ['a reason of 2001 characters', 'я'.repeat(2_001), 'tooLong'],
        ['a bidirectional control', 'Order \u202ereversed', 'bidiControl'],
    ] as const)('refuses %s before anything is applied', async (_name, text, problem) => {
        const user = userEvent.setup();
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({ schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'b'.repeat(64),
            normalized_manifest: template, blocker_codes: [] });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({ schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'default-agent-team',
            expected_topology_revision: 4, manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [],
            actions: [{ action_id: 'update-a', action_digest: 'd'.repeat(64), reconciliation_class: 'safe_update', operation: 'update_member', actor_key: 'backend-worker',
                target_actor_id: 9, expected_object_revision: 2, expected_actor_revision: 4, before: null, after: null, preconditions: {}, blocker_code: null,
                requires_explicit_confirmation: false, authority_change: false }] });
        renderWithProviders(<AgentManifestWorkflow />);
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.start.template') }));
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        const field = await screen.findByRole('textbox', { name: i18n.t('agentTeamSetup.rationale') });
        await user.click(field);
        await user.paste(text);

        const sentence = i18n.t(`agentTeamSetup.reasonRefused.${problem}`, { limit: 2000 });
        expect(screen.getByText(sentence)).toBeVisible();
        expect(field).toHaveAccessibleDescription(expect.stringContaining(sentence));
        expect(field).toHaveAttribute('aria-invalid', 'true');
        for (const button of screen.getAllByRole('button', { name: /^Apply/ })) expect(button).toBeDisabled();
        await user.type(field, '{Enter}');
        expect(agentServiceMock.applyAgentTeamActions).not.toHaveBeenCalled();
        expect(agentServiceMock.applyAgentTeamAction).not.toHaveBeenCalled();
    });

    const planWith = (operations: Array<[string, string, string]>) => ({
        schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'default-agent-team',
        expected_topology_revision: 4, manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [],
        actions: operations.map(([id, operation, actor]) => ({
            action_id: id, action_digest: 'd'.repeat(64), reconciliation_class: operation === 'no_change' ? 'no_change' : 'safe_update',
            operation, actor_key: actor, target_actor_id: 9, expected_object_revision: 2, expected_actor_revision: 4,
            before: null, after: null, preconditions: {}, blocker_code: null,
            requires_explicit_confirmation: false, authority_change: false,
        })),
    });
    const openPlan = async (plan: ReturnType<typeof planWith>) => {
        const user = userEvent.setup();
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({ schema_version: 'agent-team-validation-v1', valid: true,
            manifest_digest: 'b'.repeat(64), normalized_manifest: template, blocker_codes: [] });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue(plan);
        renderWithProviders(<AgentManifestWorkflow />);
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.start.template') }));
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        return user;
    };

    it('states that nothing needs applying and folds unchanged members into a disclosure', async () => {
        const user = await openPlan(planWith([['keep-a', 'no_change', 'backend-worker'], ['keep-b', 'no_change', 'frontend-worker']]));
        expect(await screen.findByText(/Nothing needs applying: all 2 members/)).toBeInTheDocument();
        // An all-unchanged plan shows no count badge that could read as two changes.
        expect(screen.queryByText('2', { selector: '.pill' })).not.toBeInTheDocument();
        expect(screen.queryByRole('textbox', { name: i18n.t('agentTeamSetup.rationale') })).not.toBeInTheDocument();
        expect(screen.queryByRole('button', { name: /Apply/ })).not.toBeInTheDocument();
        const summary = screen.getByText('Unchanged members: 2');
        const details = summary.closest('details');
        expect(summary.querySelector('svg')).not.toBeNull();
        expect(details).not.toHaveAttribute('open');
        await user.click(summary);
        expect(details).toHaveAttribute('open');
        expect(within(details as HTMLElement).getByRole('heading', { name: /backend-worker/ })).toBeInTheDocument();
        expect(within(details as HTMLElement).getByRole('heading', { name: /frontend-worker/ })).toBeInTheDocument();
    });

    it('says nothing can be applied when every action is blocked', async () => {
        await openPlan(planWith([['block-a', 'blocked', 'backend-worker']]));
        expect(await screen.findByText(i18n.t('agentTeamSetup.nothingApplicable'))).toBeInTheDocument();
        expect(screen.queryByRole('textbox', { name: i18n.t('agentTeamSetup.rationale') })).not.toBeInTheDocument();
    });

    it('lists the changed member first and keeps unchanged evidence on demand', async () => {
        await openPlan(planWith([['keep-a', 'no_change', 'backend-worker'], ['update-b', 'update_member', 'frontend-worker']]));
        const apply = await screen.findByRole('button', { name: i18n.t('agentTeamSetup.applyChanges') });
        expect(apply).toBeInTheDocument();
        expect(screen.getByRole('textbox', { name: i18n.t('agentTeamSetup.rationale') })).toBeInTheDocument();
        expect(screen.queryByText(/Nothing needs applying/)).not.toBeInTheDocument();
        const disclosure = screen.getByText('Unchanged members: 1').closest('details') as HTMLElement;
        expect(disclosure).not.toHaveAttribute('open');
        expect(within(disclosure).queryByRole('button')).not.toBeInTheDocument();
        expect(within(disclosure).getByText(/backend-worker/)).toBeInTheDocument();
        expect(apply.compareDocumentPosition(disclosure) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy();
    });

    const planFor = (topologyKey: string, revision: number) => ({ schema_version: 'agent-team-reconciliation-plan-v1', topology_key: topologyKey,
        expected_topology_revision: revision, manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [], actions: [] });

    it('reviews and removes only the selected team’s archived entries in one request', async () => {
        const retired = runtimeMemberFixture('retired-verifier', 22);
        const removedEarlier = runtimeMemberFixture('old-worker', 31);
        const current = { ...template, topology_key: 'delivery-team', verifiers: [{ actor_key: retired.actor_key }] };
        const draft = { ...current, verifiers: [] };
        agentServiceMock.getAgentTeamSetupTargets.mockResolvedValue([savedTarget, { topology_key: 'other-team', topology_revision: 6 }]);
        agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({
            current, template,
            archive_cleanup: { topology_revision: 4, actor_ids: [retired.actor_id], manifest: draft, needs_replacement: false },
        });
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({
            ...statusFixture, can_mutate: true, members: [{ ...retired, directory_archived: true }, removedEarlier],
        });
        const disable = (m: typeof retired) => ({
            ...planWith([['remove-' + m.actor_key, 'disable_member', m.actor_key]]).actions[0],
            reconciliation_class: 'propose_disable', target_actor_id: m.actor_id,
            preconditions: { directory_archived: m.actor_id === retired.actor_id },
            requires_explicit_confirmation: true, authority_change: true,
        });
        const action = disable(retired);
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({
            ...planFor('delivery-team', 4), actions: [action, disable(removedEarlier)],
        });
        agentServiceMock.applyAgentTeamActions.mockResolvedValue({
            status: 'completed', resulting_topology_revision: 5, receipts: [],
        });
        const { user } = renderWithProviders(<AgentManifestWorkflow />);
        await user.click(await screen.findByRole('button', { name: 'Review removal of archived agents' }));
        const apply = await screen.findByRole('button', { name: 'Remove reviewed archived agents' });
        expect(agentServiceMock.planAgentTeamMaster).toHaveBeenCalledWith(draft, 4, 'delivery-team');
        expect(screen.queryByRole('heading', { name: /old-worker/ })).not.toBeInTheDocument();
        await user.type(screen.getByRole('textbox', { name: i18n.t('agentTeamSetup.rationale') }), 'Remove retired team members');
        expect(apply).toBeDisabled();
        await user.click(screen.getByRole('checkbox', { name: /retired-verifier/ }));
        await user.click(apply);
        await waitFor(() => expect(agentServiceMock.applyAgentTeamActions).toHaveBeenCalledWith(
            draft, expect.objectContaining({ topology_key: 'delivery-team' }), [action.action_id],
            expect.objectContaining({ rationale: 'Remove retired team members' }), [action.action_id],
        ));
    });

    it('explains a template for another topology and adapts it to the configured team', async () => {
        const user = userEvent.setup();
        agentServiceMock.getAgentTeamSetupTargets.mockResolvedValue([savedTarget]);
        agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: saved, template });
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({ schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'b'.repeat(64),
            normalized_manifest: template, blocker_codes: [] });
        agentServiceMock.planAgentTeamMaster.mockRejectedValueOnce(refusal({ code: 'agent_team_topology_identity_mismatch',
            message: 'The draft names another topology', draft_topology_key: 'default-agent-team', configured_topology_keys: ['delivery-team'],
            expected_topology_key: 'delivery-team' }));
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await openEditor();
        fireEvent.change(editor, { target: { value: JSON.stringify(template) } });
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));

        // The dry run names the team it is meant for, at the revision just read.
        expect(agentServiceMock.planAgentTeamMaster).toHaveBeenCalledWith(
            expect.objectContaining({ topology_key: 'default-agent-team' }), 4, 'delivery-team');
        const alert = await screen.findByRole('alert');
        expect(alert).toHaveTextContent(i18n.t('agentTeamSetup.planConflict.identityTitle'));
        expect(alert).toHaveTextContent(i18n.t('agentTeamSetup.planConflict.identityBody', { draft: 'default-agent-team', team: 'delivery-team' }));
        expect(alert).not.toHaveTextContent(i18n.t('agentTeamSetup.planConflict.revisionTitle'));
        expect(within(alert).queryByRole('button', { name: i18n.t('agentTeamSetup.planConflict.retryPlan') })).not.toBeInTheDocument();

        await user.click(within(alert).getByRole('button', { name: i18n.t('agentTeamSetup.planConflict.useTeamKey', { team: 'delivery-team' }) }));
        expect(JSON.parse((editor as HTMLTextAreaElement).value)).toEqual({ ...template, topology_key: 'delivery-team' });
        expect(screen.queryByText(i18n.t('agentTeamSetup.planConflict.identityTitle'))).not.toBeInTheDocument();
        await waitFor(() => expect(editor).toHaveFocus());
        // The adapted draft is validated again before its scoped preview.
        agentServiceMock.planAgentTeamMaster.mockResolvedValueOnce(planFor('delivery-team', 4));
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        expect(await screen.findByRole('heading', { level: 3, name: i18n.t('agentTeamSetup.planTitle') })).toBeVisible();
        expect(agentServiceMock.planAgentTeamMaster).toHaveBeenLastCalledWith(
            expect.objectContaining({ topology_key: 'delivery-team' }), 4, 'delivery-team');
    });

    it('offers a fresh plan, not a key change, when the team revision really changed', async () => {
        const user = userEvent.setup();
        agentServiceMock.getAgentTeamSetupTargets.mockResolvedValue([savedTarget]);
        agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: saved, template });
        const draft = { ...template, topology_key: 'delivery-team' };
        agentServiceMock.validateAgentTeamMaster.mockResolvedValue({ schema_version: 'agent-team-validation-v1', valid: true, manifest_digest: 'b'.repeat(64),
            normalized_manifest: draft, blocker_codes: [] });
        agentServiceMock.planAgentTeamMaster.mockRejectedValueOnce(refusal({ code: 'agent_team_topology_revision_conflict',
            message: 'Topology revision changed; request a fresh setup plan', expected_topology_revision: 4, current_topology_revision: 5 }));
        renderWithProviders(<AgentManifestWorkflow />);
        const editor = await openEditor();
        fireEvent.change(editor, { target: { value: JSON.stringify(draft) } });
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));

        const alert = await screen.findByRole('alert');
        expect(alert).toHaveTextContent(i18n.t('agentTeamSetup.planConflict.revisionTitle'));
        expect(alert).toHaveTextContent(i18n.t('agentTeamSetup.planConflict.revisionBody', { expected: 4, current: 5 }));
        expect(alert).not.toHaveTextContent(i18n.t('agentTeamSetup.planConflict.identityTitle'));
        expect(within(alert).queryByRole('button', { name: /delivery-team/ })).not.toBeInTheDocument();

        // The team moved on: the retry reads it again and plans against the new revision.
        agentServiceMock.getAgentTeamSetupTargets.mockResolvedValue([{ ...savedTarget, topology_revision: 5 }]);
        agentServiceMock.planAgentTeamMaster.mockResolvedValueOnce(planFor('delivery-team', 5));
        await user.click(within(alert).getByRole('button', { name: i18n.t('agentTeamSetup.planConflict.retryPlan') }));
        const heading = await screen.findByRole('heading', { level: 3, name: i18n.t('agentTeamSetup.planTitle') });
        expect(heading).toHaveFocus();
        expect(agentServiceMock.planAgentTeamMaster).toHaveBeenLastCalledWith(
            expect.objectContaining({ topology_key: 'delivery-team' }), 5, 'delivery-team');
        expect(screen.queryByText(i18n.t('agentTeamSetup.planConflict.revisionTitle'))).not.toBeInTheDocument();
        expect(agentServiceMock.applyAgentTeamAction).not.toHaveBeenCalled();
        expect(agentServiceMock.applyAgentTeamActions).not.toHaveBeenCalled();
    });
});


describe('AgentManifestWorkflow key-delivery recovery for one member', () => {
    const member = (key: string, role: 'pm' | 'worker') => ({
        actor_key: key, actor_name: `workchord-${key}`, display_name: key, role,
        runtime_ref: `runtime://codex/${key}`, credential_ref: `credentials://sink/${key}`,
    });
    const stored = {
        schema_version: 'agent-team-master-v1', topology_key: 'delivery-team', credential_sink_ref: 'credentials://sink',
        controller: member('pm-1', 'pm'), workers: [member('codex-worker-1', 'worker'), member('codex-worker-2', 'worker')], verifiers: [],
    };

    beforeEach(() => {
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamStatus.mockResolvedValue({ ...statusFixture, can_mutate: true });
        agentServiceMock.planAgentTeamMaster.mockResolvedValue({
            schema_version: 'agent-team-reconciliation-plan-v1', topology_key: 'delivery-team', expected_topology_revision: 4,
            manifest_digest: 'b'.repeat(64), plan_digest: 'c'.repeat(64), blocker_codes: [], actions: [],
        });
    });

    it('opens plan review with only that member\'s credential reference changed', async () => {
        agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: structuredClone(stored), template: stored });
        renderWithProviders(<AgentManifestWorkflow embedded recoverMember="codex-worker-1" />);
        await waitFor(() => expect(agentServiceMock.planAgentTeamMaster).toHaveBeenCalledTimes(1));
        const sent = agentServiceMock.planAgentTeamMaster.mock.calls[0][0];
        expect(sent.workers[0].credential_ref).toBe('credentials://sink/codex-worker-1-2');
        expect({ ...sent, workers: [{ ...sent.workers[0], credential_ref: stored.workers[0].credential_ref }, sent.workers[1]] }).toEqual(stored);
        expect(await screen.findByRole('heading', { name: i18n.t('agentTeamSetup.planTitle') })).toBeInTheDocument();
        expect(screen.queryByTestId('recovery-unavailable')).not.toBeInTheDocument();
    });

    it('shows the message and the empty view when the stored team cannot be read', async () => {
        agentServiceMock.getAgentTeamStartingPoints.mockRejectedValue(new Error('down'));
        renderWithProviders(<AgentManifestWorkflow embedded recoverMember="codex-worker-1" />);
        expect(await screen.findByTestId('recovery-unavailable')).toHaveTextContent(i18n.t('agentTeamSetup.start.recoveryUnavailable'));
        expect((await openEditor() as HTMLTextAreaElement).value)
            .toBe('');
        expect(agentServiceMock.planAgentTeamMaster).not.toHaveBeenCalled();
    });

    it('shows the same message when the stored team does not list that member', async () => {
        agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: structuredClone(stored), template: stored });
        renderWithProviders(<AgentManifestWorkflow embedded recoverMember="missing-worker" />);
        expect(await screen.findByTestId('recovery-unavailable')).toBeInTheDocument();
        expect(agentServiceMock.planAgentTeamMaster).not.toHaveBeenCalled();
    });
});

describe('removing a team with an unreadable manifest', () => {
    it('reviews only the selected team, refreshes a stale preview, and keeps that key selected for rebuilding', async () => {
        const user = userEvent.setup();
        const other = { topology_key: 'another-team', topology_revision: 9 };
        useAdminAccessMock.mockReturnValue(adminAccess({ hasAdminAccess: true }));
        agentServiceMock.getAgentTeamSetupTargets.mockResolvedValue([savedTarget, other]);
        agentServiceMock.getAgentTeamStatus.mockRejectedValue(refusal({ code: 'agent_team_stored_manifest_invalid' }));
        agentServiceMock.getAgentTeamStartingPoints.mockResolvedValue({ current: null, template: saved });
        const preview = {
            ...savedTarget, revision: 'a'.repeat(64), assignments: 2, runs: 1, claims: 1,
            agents: [{ actor_id: 17, actor_name: 'team-worker', display_name: 'Assigned Worker' }],
        };
        agentServiceMock.previewAgentTeamRemoval.mockResolvedValueOnce(preview)
            .mockResolvedValue({ ...preview, revision: 'b'.repeat(64), assignments: 3 });
        agentServiceMock.removeAgentTeam.mockRejectedValueOnce(refusal({
            code: 'agent_team_removal_stale', message: 'The team changed.',
        })).mockResolvedValue(undefined);

        renderWithProviders(<AgentManifestWorkflow />);
        expect(await screen.findByText(i18n.t('agentTeamSetup.brokenConfig'))).toBeVisible();
        expect(screen.queryByTestId('admin-locked-surface')).not.toBeInTheDocument();
        await user.click(screen.getByRole('button', { name: i18n.t('agentTeamSetup.removal.action') }));
        const dialog = within(await screen.findByRole('dialog', { name: i18n.t('agentTeamSetup.removal.title', { team: savedTarget.topology_key }) }));
        expect(await dialog.findByText('Assigned Worker (team-worker)')).toBeVisible();
        expect(dialog.queryByText(other.topology_key)).not.toBeInTheDocument();
        expect(dialog.getByText('2', { selector: 'dd' })).toBeVisible();
        const confirm = dialog.getByRole('button', { name: i18n.t('agentTeamSetup.removal.confirm') });
        await user.click(confirm);
        expect(await dialog.findByText('The team or the work its agents hold changed')).toBeVisible();
        expect(dialog.getByText('agent_team_removal_stale')).not.toBeVisible();
        expect(confirm).toBeDisabled();
        await user.click(dialog.getByRole('button', { name: i18n.t('queryFeedback.retry') }));
        expect(await dialog.findByText('3', { selector: 'dd' })).toBeVisible();

        agentServiceMock.getAgentTeamSetupTargets.mockResolvedValue([other]);
        await user.click(confirm);
        expect(agentServiceMock.removeAgentTeam.mock.calls).toEqual([
            [savedTarget.topology_key, 'a'.repeat(64)],
            [savedTarget.topology_key, 'b'.repeat(64)],
        ]);
        expect(await screen.findByText(i18n.t('agentTeamSetup.rebuildTeam', { team: savedTarget.topology_key }))).toBeVisible();
        expect(agentServiceMock.previewAgentTeamRemoval).toHaveBeenCalledTimes(2);
        expect(screen.getByRole('combobox', { name: i18n.t('agentTeamSetup.savedTeam') })).toHaveValue(savedTarget.topology_key);
        expect(screen.queryByRole('button', { name: i18n.t('agentTeamSetup.removal.action') })).not.toBeInTheDocument();
        await user.click(await screen.findByRole('button', { name: i18n.t('agentTeamSetup.start.template') }));
        await user.click(screen.getByRole('button', { name: i18n.t('agentTeamSetup.reviewChanges') }));
        await waitFor(() => expect(agentServiceMock.planAgentTeamMaster).toHaveBeenCalledWith(saved, 0, savedTarget.topology_key));
    });
});

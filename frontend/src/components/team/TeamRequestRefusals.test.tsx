import { act, screen, waitFor, within } from '@testing-library/react';
import { AxiosError } from 'axios';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { adminAccess, keylessReader } from '../../test/adminAccessMock';
import { renderWithProviders } from '../../test/renderWithProviders';
import i18n, { ensureLanguageResources } from '../../i18n/i18n';
import type { AgentTeamStatus } from '../../types/agent';
import { AgentTeamRemovalDialog } from './AgentTeamRemovalDialog';
import { AgentTeams } from './AgentTeams';
import { AgentWaitingRemovalDialog } from './AgentWaitingRemovalDialog';
import { PMProjectOwnership } from './PMProjectOwnership';
import { TeamConnect } from './TeamConnect';

const service = vi.hoisted(() => ({
    getAgentTeamSetupTargets: vi.fn(), renameAgentTeam: vi.fn(), previewAgentTeamRemoval: vi.fn(), removeAgentTeam: vi.fn(),
    previewWaitingAgentRemoval: vi.fn(), removeWaitingAgent: vi.fn(), getPMProjectOwners: vi.fn(), setPMProjectOwner: vi.fn(), transferPrimaryPM: vi.fn(),
}));
const projects = vi.hoisted(() => ({ getAll: vi.fn() }));
vi.mock('../../services/agentService', () => ({ agentService: service }));
vi.mock('../../services/projectService', () => ({ projectService: projects }));
vi.mock('../../hooks/useAdminAccess', () => ({ useAdminAccess: () => adminAccess({ hasAdminAccess: true }), useKeylessReader: () => keylessReader({ settings: false }) }));
vi.mock('./AgentManifestWorkflow', () => ({ default: () => null }));

const t = (key: string, options?: Record<string, unknown>) => i18n.t(`agentTeamSetup.${key}`, options ?? {}) as string;
const refused = (code: string) => new AxiosError('Conflict', '409', undefined, undefined,
    { status: 409, data: { detail: { code, message: 'Said in English' } } } as never);
const proxyPage = () => new AxiosError('Bad Gateway', '502', undefined, undefined, { status: 502, data: '<html>Bad Gateway</html>' } as never);
const primaryText = (element: HTMLElement) => {
    const copy = element.cloneNode(true) as HTMLElement;
    copy.querySelectorAll('details').forEach(details => details.remove());
    return copy.textContent ?? '';
};
const dropFocus = () => {
    const spot = document.body.appendChild(document.createElement('button'));
    spot.focus();
    spot.remove();
};
const expectWords = (alert: HTMLElement, code: string) => {
    expect(within(alert).getByText(t(`refusals.${code}.label`))).toBeVisible();
    expect(within(alert).getByText(t(`refusals.${code}.recovery`))).toBeVisible();
    expect(primaryText(alert)).not.toContain(code);
    expect(primaryText(alert)).not.toContain('Said in English');
    expect(within(alert).getByText(code)).not.toBeVisible();
};

beforeEach(async () => {
    vi.resetAllMocks();
    service.getAgentTeamSetupTargets.mockResolvedValue([{ topology_key: 'team', topology_revision: 4, display_name: 'Delivery', name_revision: 1, members: [] }]);
    service.previewAgentTeamRemoval.mockResolvedValue({ revision: 'r', agents: [], assignments: 0, runs: 0, claims: 0 });
    service.previewWaitingAgentRemoval.mockResolvedValue({ revision: 'r', blocker: null });
    await ensureLanguageResources('ru');
});
afterEach(async () => { await act(async () => { await i18n.changeLanguage('en'); }); });

describe.each(['en', 'ru'] as const)('team requests refused outside setup in %s', language => {
    beforeEach(async () => { await act(async () => { await i18n.changeLanguage(language); }); });

    it('words a refused rename and keeps the typed name and focus', async () => {
        service.renameAgentTeam.mockImplementation(async () => { dropFocus(); throw refused('agent_team_name_revision_conflict'); });
        const view = renderWithProviders(<AgentTeams teamKey="team" onTeamRemoved={() => {}} />);
        await view.user.click(await screen.findByRole('button', { name: t('teamManagement.rename') }));
        const name = screen.getByRole('textbox', { name: t('teamManagement.name') });
        await view.user.clear(name);
        await view.user.type(name, 'My new name{Enter}');

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('teamManagement.renameFailed'))).toBeVisible();
        expectWords(alert, 'agent_team_name_revision_conflict');
        expect(name).toHaveValue('My new name');
        await waitFor(() => expect(name).toHaveFocus());
    });

    it('words a failed read of the teams', async () => {
        service.getAgentTeamSetupTargets.mockRejectedValue(proxyPage());
        renderWithProviders(<AgentTeams onTeamRemoved={() => {}} />);

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('loadTeamsFailed'))).toBeVisible();
        expect(within(alert).getByText(t('requestFailure.unavailable'))).toBeVisible();
    });

    it('words a failed read of the teams on Connect', async () => {
        service.getAgentTeamSetupTargets.mockRejectedValue(proxyPage());
        renderWithProviders(<TeamConnect />);

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('loadTeamsFailed'))).toBeVisible();
        expect(within(alert).getByText(t('requestFailure.unavailable'))).toBeVisible();
    });

    it('words a failed read of the project owners', async () => {
        projects.getAll.mockResolvedValue([{ id: 7, name: 'Harbor' }]);
        service.getPMProjectOwners.mockRejectedValue(refused('agent_resource_not_found'));
        const status = { topology_key: 'team', topology_revision: 4, members: [{ actor_key: 'second', role: 'pm', configured: true, primary_pm: false }] } as unknown as AgentTeamStatus;
        const view = renderWithProviders(<PMProjectOwnership status={status} />);
        await view.user.click(screen.getByText(t('pm.projects')));

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('pm.loadProjectsFailed'))).toBeVisible();
        expect(within(alert).getByText(t('refusals.agent_resource_not_found.label'))).toBeVisible();
    });

    it('words a refused removal of a team', async () => {
        service.removeAgentTeam.mockRejectedValue(refused('agent_team_removal_stale'));
        const view = renderWithProviders(<AgentTeamRemovalDialog teamKey="team" onClose={() => {}} onRemoved={() => {}} />);
        const confirm = await screen.findByRole('button', { name: t('removal.confirm') });
        await waitFor(() => expect(confirm).toBeEnabled());
        await view.user.click(confirm);

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('removal.failed'))).toBeVisible();
        expectWords(alert, 'agent_team_removal_stale');
    });

    it('words a refused removal of a waiting agent', async () => {
        service.removeWaitingAgent.mockRejectedValue(refused('agent_team_waiting_removal_stale'));
        const actor = { actor_key: 'worker', display_name: 'Worker' } as never;
        const view = renderWithProviders(<AgentWaitingRemovalDialog teamKey="team" teamName="Delivery" actor={actor} onClose={() => {}} onRemoved={() => {}} />);
        const confirm = await screen.findByRole('button', { name: t('teamManagement.removeAgent') });
        await waitFor(() => expect(confirm).toBeEnabled());
        await view.user.click(confirm);

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('teamManagement.removeFailed'))).toBeVisible();
        expectWords(alert, 'agent_team_waiting_removal_stale');
    });

    it('words a refused project owner and primary role, and keeps the choices', async () => {
        projects.getAll.mockResolvedValue([{ id: 7, name: 'Harbor' }]);
        service.getPMProjectOwners.mockResolvedValue([{ project_id: 7, actor_key: null, revision: 0 }]);
        service.setPMProjectOwner.mockImplementation(async () => { dropFocus(); throw refused('pm_project_access_required'); });
        service.transferPrimaryPM.mockRejectedValue(refused('pm_member_unavailable'));
        const manager = (actor_key: string, primary_pm: boolean) => ({
            actor_key, actor_name: actor_key, display_name: actor_key, role: 'pm', configured: true, primary_pm, enabled: true, lifecycle_state: 'runtime_ready',
        });
        const status = { topology_key: 'team', topology_revision: 4, members: [manager('first', true), manager('second', false)] } as unknown as AgentTeamStatus;
        const view = renderWithProviders(<PMProjectOwnership status={status} />);
        await view.user.click(screen.getByText(t('pm.projects')));
        const owner = await screen.findByRole('combobox', { name: t('pm.owner') });
        await view.user.selectOptions(owner, 'second');
        const save = screen.getByRole('button', { name: t('pm.saveOwner') });
        await view.user.click(save);

        const alert = await screen.findByRole('alert');
        expect(within(alert).getByText(t('pm.ownerFailed'))).toBeVisible();
        expectWords(alert, 'pm_project_access_required');
        expect(owner).toHaveValue('second');
        await waitFor(() => expect(save).toHaveFocus());

        await view.user.click(screen.getByText(t('pm.transfer'), { selector: 'summary' }));
        await view.user.selectOptions(screen.getByRole('combobox', { name: t('pm.newPrimary') }), 'second');
        await view.user.click(screen.getByRole('button', { name: t('pm.transfer') }));
        await waitFor(() => expect(screen.getAllByRole('alert')).toHaveLength(2));
        expectWords(screen.getAllByRole('alert')[1], 'pm_member_unavailable');
        expect(screen.getByRole('combobox', { name: t('pm.newPrimary') })).toHaveValue('second');
    });
});

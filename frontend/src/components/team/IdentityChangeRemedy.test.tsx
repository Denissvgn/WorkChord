import { screen, waitFor, within } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AxiosError } from 'axios';
import type { AxiosResponse, InternalAxiosRequestConfig } from 'axios';
import type { AgentTeamMemberStatus, AgentTeamStatus } from '../../types/agent';
import api, { setSessionIntegrity } from '../../services/api';
import { settleStepUp } from '../../services/stepUp';
import { StepUpPrompt } from '../../features/identity/StepUpPrompt';
import { adminIdentity, confirmedLocalIdentity } from '../../test/identityFixtures';
import i18n, { changeAppLanguage } from '../../i18n/i18n';
import { renderWithProviders } from '../../test/renderWithProviders';
import { IdentityChangeRemedy } from './IdentityChangeRemedy';

const PREVIOUS = 'rti-00000000000000000000000000000001';
const CURRENT = 'rti-00000000000000000000000000000002';
const SETTLE_URL = '/agent/team-setup/members/codex-worker-1/runtime-identity/acknowledge-change';

const originalAdapter = api.defaults.adapter;
const server = vi.fn();
const respond = (config: InternalAxiosRequestConfig, status = 200, data: unknown = {}) => {
    const response: AxiosResponse = { data, status, statusText: String(status), headers: {}, config };
    if (status >= 400) throw new AxiosError('Rejected', 'ERR_BAD_REQUEST', config, null, response);
    return response;
};
const inFuture = () => new Date(Date.now() + 15 * 60 * 1000).toISOString();
const stepUpRefusal = (extra: Record<string, string>) => ({ detail: { code: 'step_up_required', message: 'Sign in again to confirm this change.', ...extra } });

const teamStatus = (state: 'changed' | 'current'): AgentTeamStatus => ({
    schema_version: 'agent-team-status-v1', topology_key: 'team', topology_revision: 8, can_mutate: true,
    members: [{
        actor_key: 'codex-worker-1', actor_id: 9,
        runtime_identity: {
            state, expected_instance_id: CURRENT, acknowledged_instance_id: CURRENT,
            previous_instance_id: state === 'changed' ? PREVIOUS : null, changed_at: state === 'changed' ? '2026-12-01T10:00:00Z' : null,
            refused_instance_id: null, refused_at: null,
        },
    } as AgentTeamMemberStatus],
} as AgentTeamStatus);

/** The server: the team status, and an acknowledgement refused until the session confirmed admin access. */
const serve = ({ confirmed, local = false }: { confirmed: () => boolean; local?: boolean }) => {
    let settled = false;
    server.mockImplementation(async (config: InternalAxiosRequestConfig) => {
        if (config.url === '/agent/team-setup/status') return respond(config, 200, teamStatus(settled ? 'current' : 'changed'));
        if (config.url === SETTLE_URL) {
            if (!confirmed()) return respond(config, 403, stepUpRefusal(local
                ? { local_confirm_url: '/api/auth/local-admin/confirm' }
                : { elevate_url: '/api/auth/elevate?return_to=%2Fteam' }));
            settled = true;
            return respond(config, 200, { actor_key: 'codex-worker-1', previous_instance_id: PREVIOUS, acknowledged_instance_id: CURRENT });
        }
        return respond(config, 404, { detail: 'Not found' });
    });
};

const settleRequests = () => server.mock.calls.map(([config]) => config as InternalAxiosRequestConfig).filter(config => config.url === SETTLE_URL);

const remedy = async () => (await screen.findByRole('heading', { name: 'Runtime identity changed' })).closest('section') as HTMLElement;

describe('the identity change remedy asks for a fresh admin confirmation', () => {
    beforeEach(() => {
        server.mockReset();
        api.defaults.adapter = server;
    });
    afterEach(() => {
        api.defaults.adapter = originalAdapter;
        setSessionIntegrity(null, false);
        settleStepUp(false);
        vi.restoreAllMocks();
    });

    it('asks a signed-in admin to sign in again, then completes the same acknowledgement', async () => {
        const popup = { closed: false, close: vi.fn(() => { popup.closed = true; }) };
        const open = vi.spyOn(window, 'open').mockReturnValue(popup as unknown as Window);
        let elevated = false;
        serve({ confirmed: () => elevated });
        const meServer = server.getMockImplementation()!;
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => config.url === '/auth/me'
            ? respond(config, 200, adminIdentity({ elevated_until: elevated ? inFuture() : null }))
            : meServer(config));
        const { user } = renderWithProviders(<><IdentityChangeRemedy actorId={9} /><StepUpPrompt /></>, { identity: adminIdentity() });

        await user.click(within(await remedy()).getByRole('button', { name: 'Acknowledge the change' }));
        await screen.findByRole('dialog', { name: 'Confirm this change' });
        await user.click(screen.getByRole('button', { name: 'Sign in to confirm' }));
        expect(open).toHaveBeenCalledWith('/api/auth/elevate?return_to=%2Felevation-complete', 'workchord-elevation', expect.any(String));
        elevated = true;

        expect(await screen.findByText(/^Change acknowledged\./, { selector: '[role="status"]' }, { timeout: 5000 })).toBeVisible();
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        const [refused, sent] = settleRequests();
        expect(settleRequests()).toHaveLength(2);
        // The second send is the same command: the same identities and the same idempotency key.
        expect(JSON.parse(String(sent.data))).toEqual({ topology_key: 'team', previous_instance_id: PREVIOUS, acknowledged_instance_id: CURRENT });
        expect(sent.data).toBe(refused.data);
        expect(sent.headers.get('Idempotency-Key')).toBe(refused.headers.get('Idempotency-Key'));
    }, 10000);

    it('asks a trusted-local browser whose confirmation ended for a local admin code, then completes the acknowledgement', async () => {
        let codeAccepted = false;
        serve({ confirmed: () => codeAccepted, local: true });
        const settleServer = server.getMockImplementation()!;
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => {
            if (config.url !== '/auth/local-admin/confirm') return settleServer(config);
            codeAccepted = true;
            return respond(config, 200, { local_admin_confirmed: true, elevated_until: inFuture(), csrf_token: 'fresh-csrf' });
        });
        setSessionIntegrity('local-csrf', false);
        const { user } = renderWithProviders(<><IdentityChangeRemedy actorId={9} /><StepUpPrompt /></>, { identity: confirmedLocalIdentity() });

        await user.click(within(await remedy()).getByRole('button', { name: 'Acknowledge the change' }));
        const dialog = await screen.findByRole('dialog', { name: 'Confirm this change' });
        expect(dialog).toHaveTextContent('one-time code');
        await user.type(screen.getByLabelText('Admin code'), 'GOODCODE1');
        await user.click(screen.getByRole('button', { name: 'Confirm' }));

        expect(await screen.findByText(/^Change acknowledged\./, { selector: '[role="status"]' })).toBeVisible();
        const sent = settleRequests();
        expect(sent).toHaveLength(2);
        expect(sent[1].headers.get('X-CSRF-Token')).toBe('fresh-csrf');
        expect(sent[1].headers.get('Idempotency-Key')).toBe(sent[0].headers.get('Idempotency-Key'));
    });

    it('leaves the change unacknowledged and says why when the confirmation is set aside', async () => {
        serve({ confirmed: () => false });
        const { user } = renderWithProviders(<><IdentityChangeRemedy actorId={9} /><StepUpPrompt /></>, { identity: adminIdentity() });

        await user.click(within(await remedy()).getByRole('button', { name: 'Acknowledge the change' }));
        await screen.findByRole('dialog', { name: 'Confirm this change' });
        await user.click(screen.getByRole('button', { name: 'Cancel' }));

        const alert = await within(await remedy()).findByRole('alert');
        expect(alert).toHaveTextContent('not acknowledged because admin access was not confirmed');
        expect(alert).not.toHaveTextContent('check the identities');
        await waitFor(() => expect(screen.queryByRole('dialog')).not.toBeInTheDocument());
        expect(settleRequests()).toHaveLength(1);
        expect(within(await remedy()).getByRole('button', { name: 'Acknowledge the change' })).toBeEnabled();
    });

    it.each([
        ['en', 'Acknowledge the change', 'agent_team_runtime_identity_change_mismatch', 'The change was not acknowledged.', 'The identities you confirmed are not the ones on record'],
        ['ru', 'Подтвердить изменение', 'agent_team_runtime_identity_change_mismatch', 'Изменение не подтверждено.', 'Подтверждённые идентификаторы не совпадают с записанными'],
    ] as const)('words a refused acknowledgement in %s and keeps the server code in a disclosure', async (language, button, code, lead, what) => {
        await changeAppLanguage(language);
        try {
            server.mockImplementation(async (config: InternalAxiosRequestConfig) => config.url === '/agent/team-setup/status'
                ? respond(config, 200, teamStatus('changed'))
                : respond(config, 409, { detail: { code, message: 'The named identities are not the change on record' } }));
            const { user } = renderWithProviders(<IdentityChangeRemedy actorId={9} />, { identity: adminIdentity() });

            await user.click(await screen.findByRole('button', { name: button }));

            const alert = await screen.findByRole('alert');
            expect(within(alert).getByText(lead)).toBeVisible();
            expect(within(alert).getByText(what)).toBeVisible();
            expect(within(alert).getByText(code)).not.toBeVisible();
            expect(alert).not.toHaveTextContent('The named identities');
        } finally {
            await changeAppLanguage('en');
        }
    });

    it.each([
        ['ru', 'Подтвердить изменение'],
        ['en', 'Acknowledge the change'],
    ] as const)('sends the sentence of the %s interface as the reason, whole', async (language, button) => {
        await changeAppLanguage(language);
        try {
            serve({ confirmed: () => true });
            const { user } = renderWithProviders(<IdentityChangeRemedy actorId={9} />, { identity: adminIdentity() });
            await user.click(await screen.findByRole('button', { name: button }));
            await waitFor(() => expect(settleRequests()).toHaveLength(1));

            const sentence = i18n.t('agentTeamSetup.runtimeIdentity.remedy.rationale');
            const { headers } = settleRequests()[0];
            if (language === 'en') {
                expect(headers.get('X-Agent-Rationale')).toBe(sentence);
                expect(headers.has('X-Agent-Rationale-Base64')).toBe(false);
            } else {
                expect(sentence).toMatch(/[а-яё]/i);
                expect(headers.get('X-Agent-Rationale')).toBe('');
                const value = String(headers.get('X-Agent-Rationale-Base64')).replace(/-/g, '+').replace(/_/g, '/');
                expect(new TextDecoder().decode(Uint8Array.from(atob(value), c => c.charCodeAt(0)))).toBe(sentence);
            }
        } finally {
            await changeAppLanguage('en');
        }
    });

    const reasonItem = (type: string) => ({ type, loc: ['header', 'X-Agent-Rationale'], msg: 'Words of the server' });
    const answers: Array<[string, number, unknown, string]> = [
        ['an empty reason', 400, { detail: { code: 'agent_validation_error', message: 'Words of the server', errors: [reasonItem('string_too_short')] } }, 'requestFailure.reasonNotReceived'],
        ['a missing reason header', 422, { detail: [reasonItem('missing')] }, 'requestFailure.reasonNotReceived'],
        ['a reason it cannot read', 400, { detail: { code: 'agent_rationale_malformed', message: 'Words of the server' } }, 'refusals.agent_rationale_malformed.label'],
        ['an unusable character', 400, { detail: { code: 'agent_rationale_unprintable', message: 'Words of the server' } }, 'refusals.agent_rationale_unprintable.label'],
    ];

    it.each((['en', 'ru'] as const).flatMap(language => answers.map(answer => [language, ...answer] as const)))(
        'says in %s what %s means', async (language, _name, status, data, key) => {
            await changeAppLanguage(language);
            try {
                server.mockImplementation(async (config: InternalAxiosRequestConfig) => config.url === '/agent/team-setup/status'
                    ? respond(config, 200, teamStatus('changed'))
                    : respond(config, status, data));
                const { user } = renderWithProviders(<IdentityChangeRemedy actorId={9} />, { identity: adminIdentity() });
                await user.click(await screen.findByRole('button', { name: language === 'en' ? 'Acknowledge the change' : 'Подтвердить изменение' }));

                const alert = await screen.findByRole('alert');
                expect(within(alert).getByText(i18n.t(`agentTeamSetup.${key}`))).toBeVisible();
                expect(alert).not.toHaveTextContent(/Words of the server|Latin|латин|Add this field|Добавьте/);
            } finally {
                await changeAppLanguage('en');
            }
        });

    it('says in Russian that admin access was not confirmed', async () => {
        await changeAppLanguage('ru');
        try {
            serve({ confirmed: () => false });
            const { user } = renderWithProviders(<><IdentityChangeRemedy actorId={9} /><StepUpPrompt /></>, { identity: adminIdentity() });
            await user.click(await screen.findByRole('button', { name: 'Подтвердить изменение' }));
            await screen.findByRole('dialog', { name: 'Подтвердите это изменение' });
            await user.click(screen.getByRole('button', { name: 'Отмена' }));
            expect(await screen.findByRole('alert')).toHaveTextContent('права администратора не были подтверждены');
        } finally {
            await changeAppLanguage('en');
        }
    });
});

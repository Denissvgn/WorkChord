import { screen, waitFor } from '@testing-library/react';
import { useState } from 'react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AxiosError } from 'axios';
import type { AxiosResponse, InternalAxiosRequestConfig } from 'axios';
import { renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, localIdentity } from '../../test/identityFixtures';
import api, { setSessionIntegrity } from '../../services/api';
import { requestStepUp, settleStepUp } from '../../services/stepUp';
import { changeAppLanguage } from '../../i18n/i18n';
import { StepUpPrompt } from './StepUpPrompt';

const originalAdapter = api.defaults.adapter;
const server = vi.fn();
const respond = (config: InternalAxiosRequestConfig, status = 200, data: unknown = {}) => {
    const response: AxiosResponse = { data, status, statusText: String(status), headers: {}, config };
    if (status >= 400) throw new AxiosError('Rejected', 'ERR_BAD_REQUEST', config, null, response);
    return response;
};
const inFuture = () => new Date(Date.now() + 15 * 60 * 1000).toISOString();
const refusal = (extra: Record<string, string>) => ({ detail: { code: 'step_up_required', message: 'Confirm', ...extra } });

/** A form with unsaved text next to the prompt, so a test can see the prompt leave it alone. */
const FormWithPrompt = ({ save }: { save: (value: string) => Promise<unknown> }) => {
    const [value, setValue] = useState('');
    const [saved, setSaved] = useState(false);
    return <>
        <label>Mail host<input value={value} onChange={event => setValue(event.target.value)} /></label>
        <button type="button" onClick={() => { void save(value).then(() => setSaved(true)); }}>Save settings</button>
        {saved && <p role="status">Saved</p>}
        <StepUpPrompt />
    </>;
};

describe('the confirmation prompt', () => {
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

    it('asks a trusted-local browser for a code, then completes the write without losing the form', async () => {
        let writes = 0;
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => {
            if (config.url === '/auth/local-admin/confirm') return respond(config, 200, { local_admin_confirmed: true, elevated_until: inFuture(), csrf_token: 'fresh' });
            writes += 1;
            return writes === 1 ? respond(config, 403, refusal({ local_confirm_url: '/api/auth/local-admin/confirm' })) : respond(config);
        });
        const { user } = renderWithProviders(<FormWithPrompt save={value => api.put('/email-settings', { host: value })} />, { identity: localIdentity() });
        await user.type(screen.getByLabelText('Mail host'), 'mail.example.test');
        await user.click(screen.getByRole('button', { name: 'Save settings' }));
        const dialog = await screen.findByRole('dialog', { name: 'Confirm this change' });
        expect(dialog).toHaveTextContent('one-time code');
        await user.type(screen.getByLabelText('Admin code'), 'GOODCODE1');
        await user.click(screen.getByRole('button', { name: 'Confirm' }));
        expect(await screen.findByRole('status')).toHaveTextContent('Saved');
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(screen.getByLabelText('Mail host')).toHaveValue('mail.example.test');
        const sent = server.mock.calls.filter(([config]) => config.url === '/email-settings');
        expect(sent).toHaveLength(2);
        expect(sent[1][0].headers.get('X-CSRF-Token')).toBe('fresh');
        expect(JSON.parse(String(sent[1][0].data))).toEqual({ host: 'mail.example.test' });
    });

    it('keeps the prompt open on a wrong code, then cancelling leaves the change unmade and the form as it was', async () => {
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => config.url === '/auth/local-admin/confirm'
            ? respond(config, 403, { detail: { code: 'local_admin_code_invalid', message: 'wrong' } })
            : respond(config, 403, refusal({ local_confirm_url: '/api/auth/local-admin/confirm' })));
        const failed = vi.fn();
        const { user } = renderWithProviders(<FormWithPrompt save={value => api.put('/email-settings', { host: value }).catch(failed)} />, { identity: localIdentity() });
        await user.type(screen.getByLabelText('Mail host'), 'keep.me');
        await user.click(screen.getByRole('button', { name: 'Save settings' }));
        await screen.findByRole('dialog');
        await user.type(screen.getByLabelText('Admin code'), 'WRONG123');
        await user.click(screen.getByRole('button', { name: 'Confirm' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('The code was not accepted');
        await user.click(screen.getByRole('button', { name: 'Cancel' }));
        await waitFor(() => expect(failed).toHaveBeenCalledTimes(1));
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(screen.getByLabelText('Mail host')).toHaveValue('keep.me');
        expect(server.mock.calls.filter(([config]) => config.url === '/email-settings')).toHaveLength(1);
    });

    it('asks a signed-in admin to sign in again in a second window and sends the write once the server says it is elevated', async () => {
        const popup = { closed: false, close: vi.fn(() => { popup.closed = true; }) };
        const open = vi.spyOn(window, 'open').mockReturnValue(popup as unknown as Window);
        let elevated = false;
        let writes = 0;
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => {
            if (config.url === '/auth/me') return respond(config, 200, adminIdentity({ elevated_until: elevated ? inFuture() : null }));
            writes += 1;
            return writes === 1 ? respond(config, 403, refusal({ elevate_url: '/api/auth/elevate?return_to=%2Fsettings%3Ftab%3Dintegrations' })) : respond(config);
        });
        const { user } = renderWithProviders(<FormWithPrompt save={value => api.put('/email-settings', { host: value })} />, { identity: adminIdentity() });
        await user.type(screen.getByLabelText('Mail host'), 'mail.example.test');
        await user.click(screen.getByRole('button', { name: 'Save settings' }));
        await screen.findByRole('dialog', { name: 'Confirm this change' });
        await user.click(screen.getByRole('button', { name: 'Sign in to confirm' }));
        expect(open).toHaveBeenCalledWith('/api/auth/elevate?return_to=%2Felevation-complete', 'workchord-elevation', expect.any(String));
        expect(await screen.findByText('Waiting for you to finish signing in.')).toBeVisible();
        // This page was not navigated away from.
        expect(screen.getByLabelText('Mail host')).toHaveValue('mail.example.test');
        elevated = true;
        expect(await screen.findByText('Saved', {}, { timeout: 5000 })).toBeVisible();
        expect(popup.close).toHaveBeenCalled();
        expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
        expect(screen.getByLabelText('Mail host')).toHaveValue('mail.example.test');
    }, 10000);

    it('says so when the sign-in window is closed before the confirmation finished, and lets the person try again', async () => {
        const popup = { closed: false, close: vi.fn() };
        vi.spyOn(window, 'open').mockReturnValue(popup as unknown as Window);
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => respond(config, 200, adminIdentity({ elevated_until: null })));
        const { user } = renderWithProviders(<StepUpPrompt />, { identity: adminIdentity() });
        const asked = requestStepUp({ kind: 'sign_in', elevateUrl: '/api/auth/elevate' });
        await user.click(await screen.findByRole('button', { name: 'Sign in to confirm' }));
        popup.closed = true;
        expect(await screen.findByRole('alert', {}, { timeout: 5000 })).toHaveTextContent('closed before the confirmation finished');
        expect(screen.getByRole('button', { name: 'Try again' })).toBeEnabled();
        await user.click(screen.getByRole('button', { name: 'Cancel' }));
        await expect(asked).resolves.toBe(false);
    }, 10000);

    it('offers to continue in this tab when the browser blocks the second window', async () => {
        vi.spyOn(window, 'open').mockReturnValue(null);
        const { user } = renderWithProviders(<StepUpPrompt />, { identity: adminIdentity() });
        void requestStepUp({ kind: 'sign_in' });
        await user.click(await screen.findByRole('button', { name: 'Sign in to confirm' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('blocked the sign-in window');
        expect(screen.getByRole('button', { name: 'Continue in this tab' })).toBeVisible();
    });

    it('is worded in Russian', async () => {
        await changeAppLanguage('ru');
        renderWithProviders(<StepUpPrompt />, { identity: localIdentity() });
        void requestStepUp({ kind: 'local_code' });
        expect(await screen.findByRole('dialog', { name: 'Подтвердите это изменение' })).toBeVisible();
        expect(screen.getByLabelText('Код администратора')).toBeVisible();
        await changeAppLanguage('en');
    });
});

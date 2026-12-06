import { screen, waitFor } from '@testing-library/react';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AxiosError } from 'axios';
import type { AxiosResponse, InternalAxiosRequestConfig } from 'axios';
import { createTestQueryClient, renderWithProviders } from '../../test/renderWithProviders';
import { adminIdentity, confirmedLocalIdentity, localIdentity, memberIdentity } from '../../test/identityFixtures';
import { AdminAccessPanel } from './AdminAccessPanel';
import { protectedQueryKeys } from './protectedQueryKeys';
import api, { setSessionIntegrity } from '../../services/api';
import { currentStepUp, settleStepUp } from '../../services/stepUp';
import { changeAppLanguage } from '../../i18n/i18n';

const originalAdapter = api.defaults.adapter;
const server = vi.fn();
const respond = (config: InternalAxiosRequestConfig, status = 200, data: unknown = {}) => {
    const response: AxiosResponse = { data, status, statusText: String(status), headers: {}, config };
    if (status >= 400) throw new AxiosError('Rejected', 'ERR_BAD_REQUEST', config, null, response);
    return response;
};
const inFuture = () => new Date(Date.now() + 10 * 60 * 1000).toISOString();

describe('AdminAccessPanel', () => {
    beforeEach(() => {
        sessionStorage.clear();
        setSessionIntegrity(null, false);
        server.mockReset();
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => respond(config));
        api.defaults.adapter = server;
    });
    afterEach(() => {
        api.defaults.adapter = originalAdapter;
        setSessionIntegrity(null, false);
        settleStepUp(false);
    });

    it('has no key field for anyone', () => {
        for (const identity of [adminIdentity(), memberIdentity(), localIdentity()]) {
            const { unmount } = renderWithProviders(<AdminAccessPanel />, { identity });
            expect(screen.queryByLabelText(/admin key/i)).not.toBeInTheDocument();
            expect(document.querySelector('input[type="password"]')).toBeNull();
            unmount();
        }
    });

    it('shows an admin the admin state, the role and that a sensitive change asks for confirmation first', async () => {
        const { user } = renderWithProviders(<AdminAccessPanel />, { identity: adminIdentity() });
        expect(screen.getByRole('status')).toHaveTextContent('Admin view on');
        expect(screen.getByText('Workspace role: operator')).toBeVisible();
        expect(screen.getByTestId('elevation-state')).toHaveTextContent('ask you to confirm first');
        await user.click(screen.getByRole('button', { name: 'Confirm now' }));
        expect(currentStepUp()).toEqual({ kind: 'sign_in' });
    });

    it('shows how long an elevation lasts and offers no new confirmation while it lasts', () => {
        renderWithProviders(<AdminAccessPanel />, { identity: adminIdentity({ elevated_until: inFuture() }) });
        expect(screen.getByTestId('elevation-state')).toHaveTextContent(/Sensitive changes are confirmed until/);
        expect(screen.queryByRole('button', { name: 'Confirm now' })).not.toBeInTheDocument();
    });

    it('treats an elapsed elevation as none', () => {
        renderWithProviders(<AdminAccessPanel />, { identity: adminIdentity({ elevated_until: new Date(Date.now() - 60_000).toISOString() }) });
        expect(screen.getByTestId('elevation-state')).toHaveTextContent('ask you to confirm first');
        expect(screen.getByRole('button', { name: 'Confirm now' })).toBeVisible();
    });

    it('asks a confirmed trusted-local browser for a code again when its elevation has lapsed', async () => {
        const { user } = renderWithProviders(<AdminAccessPanel />, { identity: confirmedLocalIdentity() });
        expect(screen.getByText(/confirmed with a code from the server/)).toBeVisible();
        await user.click(screen.getByRole('button', { name: 'Confirm now' }));
        expect(currentStepUp()).toEqual({ kind: 'local_code' });
    });

    it('tells a person without the capability who can grant it, and offers nothing to press', () => {
        renderWithProviders(<AdminAccessPanel />, { identity: memberIdentity() });
        expect(screen.getByRole('status')).toHaveTextContent('Admin view off');
        expect(screen.getByText(/does not have admin access/)).toBeVisible();
        expect(screen.queryByRole('button')).not.toBeInTheDocument();
    });

    it('does not let a stored key switch the view on', () => {
        sessionStorage.setItem('workchord_admin_api_key', 'leftover-key');
        renderWithProviders(<AdminAccessPanel />, { identity: memberIdentity() });
        expect(screen.getByRole('status')).toHaveTextContent('Admin view off');
    });

    it('points an ended session to signing in again', () => {
        renderWithProviders(<AdminAccessPanel />, { identity: memberIdentity({ authenticated: false, authentication_error: 'session_expired' }) });
        expect(screen.getByRole('link', { name: 'Sign in' })).toHaveAttribute('href', expect.stringContaining('/api/auth/login?return_to='));
    });

    it('confirms a trusted-local browser with a code, keeps the form on a wrong code and refreshes what admin changes', async () => {
        const queryClient = createTestQueryClient();
        const invalidate = vi.spyOn(queryClient, 'invalidateQueries');
        const refresh = vi.fn();
        const accepted = vi.fn();
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => {
            if (config.url !== '/auth/local-admin/confirm') return respond(config);
            return JSON.parse(String(config.data)).code === 'GOODCODE1'
                ? respond(config, 200, { local_admin_confirmed: true, elevated_until: inFuture(), csrf_token: 'fresh-csrf' })
                : respond(config, 403, { detail: { code: 'local_admin_code_invalid', message: 'wrong' } });
        });
        const { user } = renderWithProviders(<AdminAccessPanel onAccepted={accepted} />, { identity: localIdentity(), queryClient, refreshIdentity: refresh });
        expect(screen.getByText(/trusted-local workspace/)).toBeVisible();
        await user.type(screen.getByLabelText('Admin code'), 'WRONG123');
        await user.click(screen.getByRole('button', { name: 'Confirm' }));
        expect(await screen.findByRole('alert')).toHaveTextContent('The code was not accepted');
        expect(screen.getByLabelText('Admin code')).toHaveValue('WRONG123');
        expect(accepted).not.toHaveBeenCalled();

        await user.clear(screen.getByLabelText('Admin code'));
        await user.type(screen.getByLabelText('Admin code'), 'GOODCODE1');
        await user.click(screen.getByRole('button', { name: 'Confirm' }));
        await waitFor(() => expect(accepted).toHaveBeenCalledTimes(1));
        expect(refresh).toHaveBeenCalled();
        protectedQueryKeys.forEach(queryKey => expect(invalidate).toHaveBeenCalledWith({ queryKey: [...queryKey] }));
        // The next write carries the token the server issued for the confirmed session.
        await api.put('/anything', {});
        expect(server.mock.calls.at(-1)?.[0].headers.get('X-CSRF-Token')).toBe('fresh-csrf');
    });

    it('is worded in Russian', async () => {
        await changeAppLanguage('ru');
        renderWithProviders(<AdminAccessPanel />, { identity: localIdentity() });
        expect(screen.getByRole('heading')).toHaveTextContent('Права администратора');
        expect(screen.getByLabelText('Код администратора')).toBeVisible();
        await changeAppLanguage('en');
    });
});

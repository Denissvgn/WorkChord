import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AxiosError } from 'axios';
import type { AxiosResponse, InternalAxiosRequestConfig } from 'axios';
import api, { setSessionIntegrity } from './api';
import { currentStepUp, elevationSignInUrl, settleStepUp, stepUpRequestFrom } from './stepUp';
import { removeLegacyAdminApiKey } from '../utils/adminAccess';

const originalAdapter = api.defaults.adapter;
const server = vi.fn();
const respond = (config: InternalAxiosRequestConfig, status = 200, data: unknown = {}) => {
    const response: AxiosResponse = { data, status, statusText: String(status), headers: {}, config };
    if (status >= 400) throw new AxiosError('Rejected', 'ERR_BAD_REQUEST', config, null, response);
    return response;
};
const stepUpBody = (extra: Record<string, string>) => ({ detail: { code: 'step_up_required', message: 'Confirm', ...extra } });

describe('the browser and the static admin key', () => {
    beforeEach(() => {
        sessionStorage.clear();
        localStorage.clear();
        server.mockReset();
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => respond(config));
        api.defaults.adapter = server;
    });
    afterEach(() => { api.defaults.adapter = originalAdapter; setSessionIntegrity(null, false); settleStepUp(false); });

    it('never sends the admin key header, even when a caller names one', async () => {
        await api.get('/projects', { headers: { 'X-Admin-API-Key': 'explicit-key' } });
        await api.put('/settings/x', {}, { headers: { 'X-Admin-API-Key': 'explicit-key' } });
        for (const [config] of server.mock.calls) expect(config.headers.has('X-Admin-API-Key')).toBe(false);
    });

    it('does not send a key left in session storage by an earlier version', async () => {
        sessionStorage.setItem('workchord_admin_api_key', 'leftover-key');
        await api.get('/scheduling-rules');
        expect(server.mock.calls[0][0].headers.has('X-Admin-API-Key')).toBe(false);
    });

    it('removes a stored key from session and local storage', () => {
        sessionStorage.setItem('workchord_admin_api_key', 'leftover-key');
        localStorage.setItem('workchord_admin_api_key', 'leftover-key');
        removeLegacyAdminApiKey();
        expect(sessionStorage.getItem('workchord_admin_api_key')).toBeNull();
        expect(localStorage.getItem('workchord_admin_api_key')).toBeNull();
    });

    it('removes a stored key on first load of the API client', async () => {
        sessionStorage.setItem('workchord_admin_api_key', 'leftover-key');
        vi.resetModules();
        await import('./api');
        expect(sessionStorage.getItem('workchord_admin_api_key')).toBeNull();
    });
});

describe('a sensitive write the server asks to confirm', () => {
    beforeEach(() => {
        server.mockReset();
        api.defaults.adapter = server;
    });
    afterEach(() => { api.defaults.adapter = originalAdapter; setSessionIntegrity(null, false); settleStepUp(false); });

    it('reads what the server asks for from the refusal', () => {
        const refusal = (body: unknown, status = 403) => ({ response: { status, data: body } });
        expect(stepUpRequestFrom(refusal(stepUpBody({ elevate_url: '/api/auth/elevate?return_to=%2Fteam' })))).toEqual({ kind: 'sign_in', elevateUrl: '/api/auth/elevate?return_to=%2Fteam' });
        expect(stepUpRequestFrom(refusal(stepUpBody({ local_confirm_url: '/api/auth/local-admin/confirm' })))).toEqual({ kind: 'local_code' });
        expect(stepUpRequestFrom(refusal({ detail: { code: 'operator_required', message: 'No' } }))).toBeNull();
        expect(stepUpRequestFrom(refusal(stepUpBody({}), 401))).toBeNull();
        expect(stepUpRequestFrom(new Error('network'))).toBeNull();
    });

    it('sends the signed-in confirmation back to the completion page, whatever page the server named', () => {
        expect(elevationSignInUrl('/api/auth/elevate?return_to=%2Fsettings%3Ftab%3Daccess')).toBe('/api/auth/elevate?return_to=%2Felevation-complete');
        expect(elevationSignInUrl()).toBe('/api/auth/elevate?return_to=%2Felevation-complete');
    });

    it('asks, then sends the same write again unchanged once the person confirmed', async () => {
        let attempts = 0;
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => {
            attempts += 1;
            return attempts === 1 ? respond(config, 403, stepUpBody({ elevate_url: '/api/auth/elevate?return_to=%2Fsettings' })) : respond(config, 200, { saved: true });
        });
        const write = api.put('/email-settings', { host: 'mail.example.test' });
        await vi.waitFor(() => expect(currentStepUp()).toEqual({ kind: 'sign_in', elevateUrl: '/api/auth/elevate?return_to=%2Fsettings' }));
        settleStepUp(true);
        await expect(write).resolves.toMatchObject({ data: { saved: true } });
        expect(server).toHaveBeenCalledTimes(2);
        expect(JSON.parse(String(server.mock.calls[1][0].data))).toEqual({ host: 'mail.example.test' });
        expect(server.mock.calls[1][0].url).toBe('/email-settings');
    });

    it('carries the new session token on the second send for a trusted-local code', async () => {
        let attempts = 0;
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => {
            attempts += 1;
            return attempts === 1 ? respond(config, 403, stepUpBody({ local_confirm_url: '/api/auth/local-admin/confirm' })) : respond(config);
        });
        const write = api.post('/agent/actors', { name: 'x' });
        await vi.waitFor(() => expect(currentStepUp()).toEqual({ kind: 'local_code' }));
        setSessionIntegrity('issued-by-confirmation', false);
        settleStepUp(true);
        await write;
        expect(server.mock.calls[1][0].headers.get('X-CSRF-Token')).toBe('issued-by-confirmation');
    });

    it('rejects with the original refusal when the person sets the prompt aside, and does not send it again', async () => {
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => respond(config, 403, stepUpBody({ elevate_url: '/api/auth/elevate' })));
        const write = api.put('/email-settings', {});
        const outcome = expect(write).rejects.toMatchObject({ response: { status: 403 } });
        await vi.waitFor(() => expect(currentStepUp()).not.toBeNull());
        settleStepUp(false);
        await outcome;
        expect(server).toHaveBeenCalledTimes(1);
    });

    it('asks once for writes that are refused together, and sends each of them again', async () => {
        const attempts = new Map<string, number>();
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => {
            const count = (attempts.get(config.url ?? '') ?? 0) + 1;
            attempts.set(config.url ?? '', count);
            return count === 1 ? respond(config, 403, stepUpBody({ elevate_url: '/api/auth/elevate' })) : respond(config);
        });
        const both = Promise.all([api.put('/email-settings', {}), api.put('/system-settings/llm', {})]);
        await vi.waitFor(() => expect(server).toHaveBeenCalledTimes(2));
        await vi.waitFor(() => expect(currentStepUp()).not.toBeNull());
        settleStepUp(true);
        await both;
        expect(server).toHaveBeenCalledTimes(4);
    });

    it('does not loop when the server still refuses after a confirmation', async () => {
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => respond(config, 403, stepUpBody({ elevate_url: '/api/auth/elevate' })));
        const write = api.put('/email-settings', {});
        const outcome = expect(write).rejects.toMatchObject({ response: { status: 403 } });
        await vi.waitFor(() => expect(currentStepUp()).not.toBeNull());
        settleStepUp(true);
        await outcome;
        expect(server).toHaveBeenCalledTimes(2);
        expect(currentStepUp()).toBeNull();
    });

    it('leaves other refusals alone', async () => {
        server.mockImplementation(async (config: InternalAxiosRequestConfig) => respond(config, 403, { detail: { code: 'operator_required', message: 'No' } }));
        await expect(api.put('/email-settings', {})).rejects.toMatchObject({ response: { status: 403 } });
        expect(currentStepUp()).toBeNull();
        expect(server).toHaveBeenCalledTimes(1);
    });
});

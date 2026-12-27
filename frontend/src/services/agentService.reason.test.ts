import type { AxiosResponse, InternalAxiosRequestConfig } from 'axios';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createAgentCommandMetadata } from '../utils/modelRouting';
import api from './api';
import { agentService } from './agentService';

/** Every method that sends a reason, with the arguments that only matter for the request's path and body. */
const METHODS: Array<[keyof typeof agentService, unknown[]]> = [
    ['applyAgentTeamAction', [{}, { plan_digest: 'd', expected_topology_revision: 1 }, 'action', false]],
    ['applyAgentTeamActions', [{}, { plan_digest: 'd', expected_topology_revision: 1 }, ['action']]],
    ['applyAgentTeamConnection', [{}, { plan_digest: 'd' }, 'action']],
    ['acknowledgeRuntimeIdentityChange', ['worker', { topologyKey: 'team', previousInstanceId: 'rti-1', acknowledgedInstanceId: null }]],
    ['createModelCatalogEntry', [{}]],
    ['updateModelCatalogEntry', [1, {}]],
    ['disableModelCatalogEntry', [1, {}]],
    ['createModelBinding', [{}]],
    ['updateModelBinding', [1, {}]],
    ['disableModelBinding', [1, {}]],
    ['declareQualificationKey', [{}]],
    ['reviseQualificationKey', ['key', {}]],
    ['retireQualificationKey', ['key', 1]],
    ['importModelCards', [{}]],
    ['retireModelCard', ['card', {}]],
    ['createTaskRoutingAssessment', [1, {}]],
    ['createAssignment', [{}]],
    ['updateAssignment', [1, {}]],
];
const TEXTS = [
    'Проверили вручную, можно применять',
    'Checked вручную: модель v2, ок',
    'Use the «small» model, “as agreed”, "now", ‘today’',
    'Approved 👍 for the run 🚀',
];
const decoded = (value: string) => new TextDecoder('utf-8', { fatal: true }).decode(
    Uint8Array.from(atob(value.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)));

const originalAdapter = api.defaults.adapter;
const sent = vi.fn(async (config: InternalAxiosRequestConfig): Promise<AxiosResponse> => (
    { data: {}, status: 200, statusText: 'OK', headers: {}, config }));

/** Call one method with the reason and return the headers of the request it made. */
const headersOf = async (method: keyof typeof agentService, args: unknown[], reason: string) => {
    sent.mockClear();
    const call = agentService[method] as (...values: unknown[]) => Promise<unknown>;
    // In each of these methods the metadata follows the arguments above; the optional ones after it are left out.
    const values = [...args, createAgentCommandMetadata(reason)];
    await call.apply(agentService, values);
    expect(sent).toHaveBeenCalledTimes(1);
    return sent.mock.calls[0][0].headers;
};

describe('the reason header of every command', () => {
    beforeEach(() => { api.defaults.adapter = sent; });
    afterEach(() => { api.defaults.adapter = originalAdapter; });

    it('lists each method of the service that sends a reason', () => {
        const sending = Object.entries(agentService)
            .filter(([, method]) => String(method).includes('commandHeaders'))
            .map(([name]) => name);
        expect(METHODS.map(([name]) => name).sort()).toEqual(sending.sort());
    });

    it.each(METHODS)('%s sends a reason of any letters whole, beside an empty plain header', async (method, args) => {
        for (const text of TEXTS) {
            const headers = await headersOf(method, args, text);
            expect(headers.get('X-Agent-Rationale')).toBe('');
            expect(decoded(String(headers.get('X-Agent-Rationale-Base64')))).toBe(text);
        }
    });

    it.each(METHODS)('%s sends a printable ASCII reason in the plain header alone', async (method, args) => {
        const headers = await headersOf(method, args, 'Checked by hand,\r\nbefore the change');
        expect(headers.get('X-Agent-Rationale')).toBe('Checked by hand, before the change');
        expect(headers.has('X-Agent-Rationale-Base64')).toBe(false);
    });
});

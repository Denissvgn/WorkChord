import { beforeEach, describe, expect, it, vi } from 'vitest';
import { callFromAxiosArgs, contractViolations, expectContractCall, loadContract, type ContractCall } from '../test/apiContract';
import { iterationService } from './iterationService';
import { supplierQuotaService } from './supplierQuotaService';

const api = vi.hoisted(() => ({ get: vi.fn(), post: vi.fn(), put: vi.fn(), patch: vi.fn(), delete: vi.fn() }));
vi.mock('./api', () => ({ default: api }));

const contract = loadContract('admin-client-contract-v1');
type Method = keyof typeof api;

beforeEach(() => {
    for (const mock of Object.values(api)) mock.mockReset().mockResolvedValue({ data: {} });
    api.get.mockResolvedValue({ data: [] });
});

/** The single request the service sent, in the shape the contract check reads. */
const sentCall = (): ContractCall => {
    const used = (Object.keys(api) as Method[]).filter((method) => api[method].mock.calls.length > 0);
    expect(used).toHaveLength(1);
    expect(api[used[0]].mock.calls).toHaveLength(1);
    return callFromAxiosArgs(used[0], api[used[0]].mock.calls[0]);
};

type Case = { name: string; send: () => Promise<unknown>; method: string; url: string };

const supplierCases: Record<keyof typeof supplierQuotaService, Case[]> = {
    coverage: [{ name: 'reads agent quota coverage', send: () => supplierQuotaService.coverage(), method: 'get', url: '/supplier-accounts/coverage' }],
    repairCoverage: [{
        name: 'repairs quota coverage at a reviewed revision',
        send: () => supplierQuotaService.repairCoverage(9, { account_id: 4, free_local: true, expected_revision: 'reviewed', reason: 'Approved sources' }),
        method: 'put', url: '/supplier-accounts/coverage/9',
    }],
    list: [{ name: 'lists accounts', send: () => supplierQuotaService.list(), method: 'get', url: '/supplier-accounts' }],
    resolveModel: [{ name: 'resolves accounts for a catalog model', send: () => supplierQuotaService.resolveModel('deep-reasoning'), method: 'get', url: '/supplier-accounts/resolve' }],
    create: [
        { name: 'creates with the required fields', send: () => supplierQuotaService.create({ name: 'Team plan', provider: 'anthropic', kind: 'subscription' }), method: 'post', url: '/supplier-accounts' },
        {
            name: 'creates a metered account with every optional field',
            send: () => supplierQuotaService.create({
                name: 'Metered', provider: 'openai', kind: 'api', harness: 'codex', currency: 'USD', month_limit: 200, billing_cycle_day: 5, reason: 'New contract',
            }),
            method: 'post', url: '/supplier-accounts',
        },
    ],
    rename: [{ name: 'renames at a revision', send: () => supplierQuotaService.rename(4, 3, 'Renamed'), method: 'patch', url: '/supplier-accounts/4' }],
    merge: [
        { name: 'merges without a reason', send: () => supplierQuotaService.merge(4, 5, 3), method: 'post', url: '/supplier-accounts/4/merge' },
        { name: 'merges with a reason', send: () => supplierQuotaService.merge(4, 5, 3, 'Duplicate'), method: 'post', url: '/supplier-accounts/4/merge' },
    ],
    setMonthLimit: [
        { name: 'sets a month limit', send: () => supplierQuotaService.setMonthLimit(4, 'month', 150, 2), method: 'patch', url: '/supplier-accounts/4/windows/month' },
        { name: 'sets a limit on a window key that needs encoding', send: () => supplierQuotaService.setMonthLimit(4, 'five hour', 150, 2, 'Raised'), method: 'patch', url: '/supplier-accounts/4/windows/five%20hour' },
    ],
    observe: [
        { name: 'records an observation', send: () => supplierQuotaService.observe(4, { window_key: 'week', used: 42 }), method: 'post', url: '/supplier-accounts/4/observations' },
        { name: 'records a remaining amount with a reason', send: () => supplierQuotaService.observe(4, { window_key: 'month', remaining: 10, reason: 'Read the dashboard' }), method: 'post', url: '/supplier-accounts/4/observations' },
    ],
    linkActor: [
        { name: 'links an unassigned agent', send: () => supplierQuotaService.linkActor(4, 9, null, 2), method: 'put', url: '/supplier-accounts/4/actors/9' },
        { name: 'moves an agent from a known account', send: () => supplierQuotaService.linkActor(4, 9, 3, 2), method: 'put', url: '/supplier-accounts/4/actors/9' },
    ],
    unlinkActor: [
        { name: 'unlinks an agent at the account revision', send: () => supplierQuotaService.unlinkActor(4, 9, 2), method: 'delete', url: '/supplier-accounts/4/actors/9' },
    ],
    setAllocation: [
        { name: 'sets a first allocation without a revision', send: () => supplierQuotaService.setAllocation(4, 9, 25), method: 'put', url: '/supplier-accounts/4/allocations/9' },
        { name: 'changes an allocation at a revision', send: () => supplierQuotaService.setAllocation(4, 9, 25, 2, 'Rebalanced'), method: 'put', url: '/supplier-accounts/4/allocations/9' },
    ],
    ledger: [
        { name: 'reads the first ledger page', send: () => supplierQuotaService.ledger(4), method: 'get', url: '/supplier-accounts/4/ledger' },
        { name: 'reads an older ledger page', send: () => supplierQuotaService.ledger(4, 120), method: 'get', url: '/supplier-accounts/4/ledger' },
    ],
    capacity: [{ name: 'reads capacity for an account', send: () => supplierQuotaService.capacity(4), method: 'get', url: '/supplier-capacity' }],
    setModelWeight: [
        { name: 'clears a weight without a revision', send: () => supplierQuotaService.setModelWeight(4, 'sonnet', null), method: 'put', url: '/supplier-accounts/4/models/sonnet' },
        { name: 'sets a weight at a revision', send: () => supplierQuotaService.setModelWeight(4, 'claude/opus', 1.5, 3), method: 'put', url: '/supplier-accounts/4/models/claude%2Fopus' },
    ],
};

const modelTargetCases: Case[] = [
    { name: 'sets an iteration target', send: () => iterationService.setModelTarget(11, 'sonnet', { target_utilization_percent: 80 }), method: 'put', url: '/iterations/11/model-targets/sonnet' },
    {
        name: 'clears an iteration target for an account at a revision',
        send: () => iterationService.setModelTarget(11, 'opus', { target_utilization_percent: null, account_id: 4, expected_revision: 2 }),
        method: 'put', url: '/iterations/11/model-targets/opus',
    },
];

describe('supplier quota calls match the admin client contract', () => {
    it.each(Object.values(supplierCases).flat().concat(modelTargetCases))('$name', async ({ send, method, url }) => {
        await send();
        const call = sentCall();
        expect({ method: call.method, url: call.url }).toEqual({ method, url });
        expectContractCall(contract, call);
    });
});

describe('the contract check', () => {
    const rename = (data: unknown): ContractCall => ({ method: 'patch', url: '/supplier-accounts/4', data });

    it('reports a body that misses a required field', () => {
        expect(contractViolations(contract, rename({ name: 'Renamed' }))).toEqual([
            'PATCH /api/supplier-accounts/4 body: required field `expected_revision` is missing',
        ]);
        expect(contractViolations(contract, { method: 'post', url: '/supplier-accounts', data: { name: 'Plan', provider: 'anthropic' } }))
            .toEqual(['POST /api/supplier-accounts body: required field `kind` is missing']);
        expect(() => expectContractCall(contract, { method: 'put', url: '/iterations/11/model-targets/sonnet', data: { account_id: 4 } }))
            .toThrow('required field `target_utilization_percent` is missing');
    });

    it('reports a revision under the wrong name', () => {
        expect(contractViolations(contract, rename({ revision: 3, name: 'Renamed' }))).toEqual([
            'PATCH /api/supplier-accounts/4 body: required field `expected_revision` is missing',
            'PATCH /api/supplier-accounts/4 body: revision field `revision` is not accepted; the route takes `expected_revision`',
        ]);
        expect(() => expectContractCall(contract, { method: 'put', url: '/supplier-accounts/4/allocations/9', data: { amount: 5, expected_version: 2 } }))
            .toThrow('revision field `expected_version` is not accepted; the route takes `expected_revision`');
    });

    it('reports an unknown route, a wrong method, a bad path value and undeclared or mistyped values', () => {
        expect(contractViolations(contract, { method: 'get', url: '/supplier-account' })).toEqual([
            'GET /api/supplier-account: no contract route matches this path',
        ]);
        expect(contractViolations(contract, { method: 'post', url: '/supplier-accounts/4', data: {} })).toEqual([
            'POST /api/supplier-accounts/4: /api/supplier-accounts/{account_id} does not accept POST (it accepts GET, PATCH)',
        ]);
        expect(contractViolations(contract, rename({ expected_revision: 3 })).length).toBe(0);
        expect(contractViolations(contract, { method: 'patch', url: '/supplier-accounts/abc', data: { expected_revision: 3 } })).toEqual([
            'PATCH /api/supplier-accounts/abc: path parameter `account_id` must be an integer, got "abc"',
        ]);
        expect(contractViolations(contract, { method: 'get', url: '/supplier-capacity', params: { account: 4 } })).toEqual([
            'GET /api/supplier-capacity: query parameter `account` is not declared (declared: account_id, catalog_key, actor_id)',
        ]);
        expect(contractViolations(contract, rename({ expected_revision: '3' }))).toEqual([
            'PATCH /api/supplier-accounts/4 body.expected_revision: expected integer, got "3"',
        ]);
        expect(contractViolations(contract, { method: 'post', url: '/supplier-accounts', data: { name: 'Plan', provider: 'anthropic', kind: 'monthly' } }))
            .toEqual(['POST /api/supplier-accounts body.kind: "monthly" is not one of ["subscription","api"]']);
    });

    it('prefers a literal route segment over a template', () => {
        expect(contractViolations(contract, { method: 'get', url: '/supplier-accounts/resolve', params: { actor_id: 2 } })).toEqual([]);
    });
});
